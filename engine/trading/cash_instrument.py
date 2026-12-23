"""How a book's idle cash moves into and out of its cash instrument.

The cash instrument (engine/core/config.py CashInstrumentConfig) is a T-bill
ETF that holds what the strategy is not using. The decisions are made here,
all pure, so the backtest and the live loop make them identically:

- the session's rebalance (`plan_session`), at a session's first bar: cash
  above the reserve is invested, or, when cash has fallen under the reserve,
  the instrument is sold to fill it again;
- funding (`plan_funding`), when a buy is due that cash cannot cover: the
  instrument is sold, and the buy waits for the proceeds.

THE BUY WAITS. The live loop learns of a fill when it polls the broker on a
later tick, so the proceeds of a sale placed this minute cannot pay for a buy
this minute. The backtest keeps the same timing: the sale on one bar, the buy
decided again on the next, when its trigger may or may not still hold. The
reserve is what keeps that rare: it pays for a session's ordinary buys, and
a funding sale raises the reserve again along with the buy it was for.

OLDEST LOTS FIRST. A T-bill fund's price only climbs between distributions,
so the oldest lot is the one most likely to be above its cost. A lot bought
just before a distribution, or the same day with the spread paid, can sit a
little under cost for days; the guard refuses its sale and the plan moves on
to the next lot. When the permitted sales cannot raise what a buy needs,
nothing is sold: the buy could not be made anyway, and the sale would only
cost the spread.

The guard is asked, never re-implemented: `compute_sell_economics(...)
.permitted` is the guard's own decision, read without raising so a refused
lot can be skipped. Whoever executes a planned sale still passes it through
`validate_sell` first, as every exit path does.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from engine.core.holdings import HoldingLot, InstrumentHoldings
from engine.trading.no_loss_guard import MONEY_EPSILON, SellEconomics, compute_sell_economics


@dataclass(frozen=True)
class InstrumentPurchase:
    """A sized purchase of the instrument."""

    shares: float
    # Total cash it takes, costs included.
    outlay: float
    # outlay / shares: the lot's cost basis per share.
    cost_per_share: float


@dataclass(frozen=True)
class InstrumentSale:
    """One planned sale: shares from one lot, with the guard's economics."""

    lot: HoldingLot
    shares: float
    economics: SellEconomics


@dataclass(frozen=True)
class FundingPlan:
    """The sales that raise what is needed, or none when they cannot."""

    sales: tuple[InstrumentSale, ...]
    raised: float
    covered: bool

    @property
    def shares(self) -> float:
        return sum(sale.shares for sale in self.sales)


NO_FUNDING = FundingPlan(sales=(), raised=0.0, covered=False)

# Dollars raised beyond what a sale is for (see plan_funding).
FUNDING_CUSHION = 0.01


def reserve_value(equity: float, config) -> float:
    """The cash the book keeps uninvested: `reserve_pct` of equity."""
    return config.reserve_pct * max(equity, 0.0)


def sweep_value(spendable: float, equity: float, config) -> float:
    """Dollars to invest now: spendable cash above the reserve, or 0 when that
    is less than `min_trade_value`."""
    excess = spendable - reserve_value(equity, config)
    if excess <= MONEY_EPSILON or excess < config.min_trade_value:
        return 0.0
    return excess


def plan_purchase(value: float, price: float, cost_model, config) -> InstrumentPurchase | None:
    """The purchase that spends at most `value`, costs included, or None when
    it would be smaller than `min_trade_value` (or no whole share fits)."""
    if value <= MONEY_EPSILON or not _usable(price):
        return None
    effective, cost = cost_model.apply_buy(price, 1.0)
    shares = value / (effective + cost)
    if config.whole_shares:
        shares = math.floor(shares + 1e-9)
    if shares <= 0:
        return None
    effective, cost = cost_model.apply_buy(price, shares)
    outlay = effective * shares + cost
    if outlay > value + MONEY_EPSILON and not config.whole_shares:
        # A fixed per-order cost the one-share estimate under-counted:
        # shrink to fit rather than overspend.
        shares *= value / outlay
        effective, cost = cost_model.apply_buy(price, shares)
        outlay = effective * shares + cost
    if outlay > value + MONEY_EPSILON or outlay < config.min_trade_value:
        return None
    return InstrumentPurchase(shares=shares, outlay=outlay, cost_per_share=outlay / shares)


def plan_funding(
    needed: float,
    holdings: InstrumentHoldings,
    price: float,
    cost_model,
    config,
    *,
    wanted: float | None = None,
) -> FundingPlan:
    """Sales of the oldest lots the guard permits.

    They aim to raise `wanted` (default: `needed`) in net proceeds, and at
    least `min_trade_value`, so no order is trivially small, plus a cent so
    float rounding can never leave a buy a fraction of a cent short. They
    must raise at least `needed`: when the permitted sales cannot, the plan
    sells nothing (NO_FUNDING-shaped, with what they could have raised).
    `needed` of 0 accepts whatever the permitted sales raise."""
    wanted = needed if wanted is None else max(wanted, needed)
    if wanted <= MONEY_EPSILON or not _usable(price):
        return NO_FUNDING
    target = max(wanted + FUNDING_CUSHION, config.min_trade_value)
    sales: list[InstrumentSale] = []
    raised = 0.0
    for lot in holdings.lots:
        if raised >= target - MONEY_EPSILON:
            break
        whole = compute_sell_economics(lot, lot.shares, price, cost_model)
        if not whole.permitted:
            continue
        net_per_share = whole.net_sell_proceeds / lot.shares
        if net_per_share <= 0:
            continue
        shares = min(lot.shares, (target - raised) / net_per_share)
        if config.whole_shares:
            shares = min(lot.shares, math.ceil(shares - 1e-9))
        if shares <= 0:
            continue
        economics = (
            whole
            if shares == lot.shares
            else compute_sell_economics(lot, shares, price, cost_model)
        )
        if not economics.permitted:
            # A per-order cost can refuse a small slice of a lot whose
            # whole sale passes; selling the whole lot raises more than
            # needed but is a sale the guard allows.
            economics, shares = whole, lot.shares
        sales.append(InstrumentSale(lot=lot, shares=shares, economics=economics))
        raised += economics.net_sell_proceeds
    # The comparison is on cash raised against cash needed, not on cost.
    if not sales or raised + MONEY_EPSILON < needed:
        return FundingPlan(sales=(), raised=raised, covered=False)
    return FundingPlan(sales=tuple(sales), raised=raised, covered=True)


def plan_session(
    spendable: float,
    equity: float,
    holdings: InstrumentHoldings,
    price: float,
    cost_model,
    config,
) -> InstrumentPurchase | FundingPlan | None:
    """The session's rebalance toward the reserve: a purchase of what is
    spare, a sale that fills the reserve again (as much of it as the guard
    permits), or None when cash is within `min_trade_value` of the reserve."""
    if not _usable(price):
        return None
    purchase = plan_purchase(sweep_value(spendable, equity, config), price, cost_model, config)
    if purchase is not None:
        return purchase
    short = reserve_value(equity, config) - spendable
    if short < max(config.min_trade_value, MONEY_EPSILON) or holdings.shares <= 0:
        return None
    plan = plan_funding(0.0, holdings, price, cost_model, config, wanted=short)
    return plan if plan.covered else None


def plan_buy_funding(
    trade_value: float,
    spendable: float,
    equity: float,
    holdings: InstrumentHoldings,
    price: float,
    cost_model,
    config,
) -> FundingPlan:
    """The sale a due buy needs: what cash lacks, and the reserve again on
    top (best effort). NO_FUNDING when cash already covers the buy."""
    needed = trade_value - spendable
    if needed <= MONEY_EPSILON:
        return NO_FUNDING
    return plan_funding(
        needed, holdings, price, cost_model, config, wanted=needed + reserve_value(equity, config)
    )


def _usable(price) -> bool:
    return price is not None and math.isfinite(price) and price > 0
