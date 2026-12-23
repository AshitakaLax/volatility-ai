"""
The live loop's cash instrument (CashInstrumentConfig).

A second instrument, a T-bill ETF, holding the cash the strategy is not
using. The decisions are engine/trading/cash_instrument.py's, the same
functions the backtest calls: at the session's first tick the cash is
rebalanced to the reserve, and a due buy that cash cannot cover sells
the instrument and waits for the sale's fill (a later tick), as the
backtest's waits a bar. Its lots live in the store's instrument_lots,
never in the grid's ledger. Alpaca, paper, regular session only
(BacktestConfig.validate).

A part of LiveTradingLoop, which inherits it: it trades through the loop's own
order table, cash and store (_place, state, store), and answers what the rest
of the loop asks of it. Everything here is inert when no instrument is set.
"""

from __future__ import annotations

import json
import logging
import math
from datetime import UTC, timedelta

from engine.core.ledger import SHARE_EPSILON
from engine.core.market_context import MarketContext
from engine.execution.cost_models import ZeroCostModel
from engine.execution.fill_accounting import FillTracker
from engine.trading import cash_instrument as cash_book
from engine.trading.live_history import EASTERN
from engine.trading.no_loss_guard import NoLossViolation, SellReason, validate_sell
from engine.trading.tracked_orders import INSTRUMENT_BUY, INSTRUMENT_SELL, TrackedOrder

logger = logging.getLogger("Optimizer")

# The cash instrument's latest bar older than this is not traded on: a
# T-bill ETF's price moves a basis point a day, but an old bar may be from a
# session the venue has since moved on from.
INSTRUMENT_BAR_MAX_AGE = timedelta(hours=2)

# The cash instrument's last price and the session it was last rebalanced in.
META_INSTRUMENT = "live.cash_instrument"


class CashInstrumentTrading:
    """The cash instrument's share of LiveTradingLoop: see the module docstring."""

    def _init_cash_instrument(self, config, store) -> None:
        self.cash_instrument = getattr(config, "cash_instrument", None)
        self.holdings = None
        self.instrument_costs = None
        self.instrument_price: float | None = None
        self._instrument_fresh = False
        self._instrument_session = None
        self._instrument_note: str | None = None
        self._earmark = 0.0
        self._earmark_order: str | None = None
        if self.cash_instrument is None:
            return
        self.holdings = store.load_holdings(self.cash_instrument.symbol)
        self.instrument_costs = self.cash_instrument.build_cost_model()
        raw = store.get_meta(META_INSTRUMENT)
        if raw:
            try:
                saved = json.loads(raw)
                if saved.get("symbol") == self.cash_instrument.symbol:
                    self.instrument_price = saved.get("price")
                    self._instrument_session = saved.get("session")
                    self._earmark = float(saved.get("earmark") or 0.0)
                    self._earmark_order = saved.get("earmark_order")
            except (TypeError, ValueError):
                logger.warning("Unreadable cash-instrument state; it is rebuilt this session.")

    def instrument_value(self) -> float:
        """The cash instrument's lots marked at its last price (at their cost
        before the first price of a run is known)."""
        if self.holdings is None or self.holdings.shares <= 0:
            return 0.0
        if self.instrument_price:
            return self.holdings.value(float(self.instrument_price))
        return self.holdings.cost

    def _instrument_fundable(self) -> float:
        """What the cash instrument can pay toward a buy this tick: its value
        on a fresh price when sales settle at once, else nothing."""
        if self.holdings is None or not self._instrument_fresh or self.settlement_days > 0:
            return 0.0
        return self.instrument_value()

    def _instrument_reserved(self) -> float:
        """Cash held by cash-instrument purchases that have not filled."""
        return sum(
            max(0.0, tracked.reserve - tracked.tracker.cumulative_notional)
            for tracked in self.state.open_orders.values()
            if tracked.kind == INSTRUMENT_BUY
        )

    def _instrument_orders(self) -> list:
        return [
            tracked
            for tracked in self.state.open_orders.values()
            if tracked.kind in (INSTRUMENT_BUY, INSTRUMENT_SELL)
        ]

    def _read_instrument(self, bar) -> None:
        """This tick's price of the cash instrument. A missing, bad or stale
        bar leaves the last price for valuing the lots and places no order in
        the instrument this tick."""
        if self.cash_instrument is None:
            return
        self._instrument_fresh = False
        symbol = self.cash_instrument.symbol
        try:
            latest = self.market_data.latest_bar(symbol)
            price = float(latest.close)
            at = latest.timestamp
        except Exception as exc:
            self._instrument_note = f"no {symbol} price this tick ({type(exc).__name__})"
            return
        if not (math.isfinite(price) and price > 0):
            self._instrument_note = f"{symbol}'s latest bar has no usable price ({price!r})"
            return
        if at.tzinfo is None:
            at = at.replace(tzinfo=UTC)
        tick_at = bar.timestamp if bar.timestamp.tzinfo else bar.timestamp.replace(tzinfo=UTC)
        if tick_at - at > INSTRUMENT_BAR_MAX_AGE:
            self._instrument_note = (
                f"{symbol}'s latest bar is from {at.isoformat()}: too old to trade on"
            )
            return
        self.instrument_price = price
        self._instrument_fresh = True
        self._instrument_note = None

    def _rebalance_instrument(self, context: MarketContext) -> int:
        """At the session's first tick with a fresh price and no instrument
        order open: invest the cash above the reserve, or sell to fill the
        reserve again (cash_instrument.plan_session). Returns orders placed."""
        if self.cash_instrument is None or not self._instrument_fresh:
            return 0
        session = context.timestamp.astimezone(EASTERN).date().isoformat()
        if session == self._instrument_session or self._instrument_orders():
            return 0
        self._instrument_session = session
        move = cash_book.plan_session(
            max(0.0, self._spendable() - self._earmark),
            context.equity,
            self.holdings,
            float(self.instrument_price),
            self.instrument_costs,
            self.cash_instrument,
        )
        if isinstance(move, cash_book.InstrumentPurchase):
            return self._submit_instrument_buy(move, context)
        if move is not None:
            return self._submit_instrument_sale(move, context, purpose="reserve")
        return 0

    def _fund_buy(self, trade_value: float, context: MarketContext) -> None:
        """A due buy that cash cannot cover: sell the cash instrument's oldest
        lots the guard permits (cash_instrument.plan_buy_funding). The buy is
        decided again once the sale has filled."""
        symbol = self.cash_instrument.symbol
        if any(t.kind == INSTRUMENT_SELL for t in self.state.open_orders.values()):
            self._buy_note = f"waiting for the {symbol} sale that pays for the next buy to fill"
            return
        if self._instrument_orders():
            self._buy_note = f"waiting for the {symbol} purchase to fill"
            return
        plan = cash_book.plan_buy_funding(
            trade_value,
            self._spendable(),
            context.equity,
            self.holdings,
            float(self.instrument_price),
            self.instrument_costs,
            self.cash_instrument,
        )
        if not plan.covered:
            self._buy_note = (
                f"{symbol} cannot pay for this buy: the lots the no-loss guard lets it sell "
                f"raise ${plan.raised:,.2f} of the ${trade_value - self._spendable():,.2f} needed"
            )
            return
        if self._submit_instrument_sale(plan, context, purpose="buy"):
            self._buy_note = (
                f"selling {symbol} to pay for this buy; it is decided again after the fill"
            )

    def _submit_instrument_buy(self, purchase, context: MarketContext) -> int:
        symbol = self.cash_instrument.symbol
        decision_id = self._decision_id("CASH_BUY", context.timestamp)
        tracked = TrackedOrder(
            client_order_id=decision_id,
            kind=INSTRUMENT_BUY,
            tracker=FillTracker(decision_id),
            trigger_price=float(self.instrument_price),
            reserve=float(purchase.outlay),
            symbol=symbol,
            purpose="reserve",
        )
        placed = self._place(
            tracked,
            lambda cid: self.broker.submit_buy(symbol, purchase.outlay, client_order_id=cid),
            what=f"{symbol} purchase",
        )
        if placed:
            logger.info(f"{symbol}: investing ${purchase.outlay:,.2f} of idle cash")
        return placed

    def _submit_instrument_sale(self, plan, context: MarketContext, *, purpose: str) -> int:
        """Sell what `plan` names as one limit order at the price the plan
        was guarded at, less the instrument's slippage: a limit fills at or
        above it, so every slice clears the guard again at its fill."""
        symbol = self.cash_instrument.symbol
        qty = plan.shares
        limit, _ = self.instrument_costs.apply_sell(float(self.instrument_price), qty)
        try:
            for sale in plan.sales:
                # Every planned slice through the guard at the order's own price.
                validate_sell(
                    sale.lot, sale.shares, limit, ZeroCostModel(), reason=SellReason.PROFIT_TARGET
                )
        except NoLossViolation as exc:
            # The plan was guarded at this same price, so this means an
            # assumption broke: no order, and an incident to say so.
            self._report_incident("no_loss_violations", str(exc), symbol=symbol)
            self._instrument_note = f"{symbol} sale not placed: {exc}"
            return 0
        decision_id = self._decision_id("CASH_SELL", context.timestamp)
        tracked = TrackedOrder(
            client_order_id=decision_id,
            kind=INSTRUMENT_SELL,
            tracker=FillTracker(decision_id),
            trigger_price=float(self.instrument_price),
            limit_price=float(limit),
            qty=float(qty),
            symbol=symbol,
            instrument_lots=[[sale.lot.lot_id, float(sale.shares)] for sale in plan.sales],
            purpose=purpose,
        )
        placed = self._place(
            tracked,
            lambda cid: self.broker.submit_sell(symbol, qty, limit, client_order_id=cid),
            what=f"{symbol} sale",
        )
        if placed:
            if purpose == "buy":
                self._earmark, self._earmark_order = float(plan.raised), decision_id
            logger.info(f"{symbol}: selling {qty:g} shares at {limit:.4f} ({purpose})")
        return placed

    def _apply_instrument_buy_fill(self, tracked: TrackedOrder, delta) -> None:
        """A cash-instrument purchase's fill opens a lot at the fill's own
        price (an increment of a partial fill opens its own, as a grid buy's
        does)."""
        lot_id = self._new_lot_id(tracked.client_order_id, self.store.has_instrument_lot)
        cost_per_share = delta.notional / delta.qty
        lot = self.holdings.buy(cost_per_share, delta.qty, lot_id=lot_id)
        self.state.cash -= delta.notional
        self.store.record_instrument_lot(lot)
        logger.info(
            f"{lot.symbol} BUY filled: {delta.qty} @ {delta.avg_price} (${delta.notional:.2f}); "
            f"cash={self.state.cash:.2f}"
        )
        self._report_fill(
            side="buy",
            symbol=lot.symbol,
            lot=lot_id,
            qty=float(delta.qty),
            price=float(delta.avg_price),
            value=float(delta.notional),
            purpose="cash_instrument",
        )

    def _apply_instrument_sell_fill(self, tracked: TrackedOrder, delta) -> None:
        """A cash-instrument sale's fill, allocated across the lots it sells
        oldest first, each slice through the guard at the fill's own price. A
        slice the guard refuses is not booked: the broker then holds fewer
        shares than the lots say, and the next reconciliation stops on it."""
        remaining = float(delta.qty)
        for entry in tracked.instrument_lots:
            if remaining <= SHARE_EPSILON:
                break
            lot_id, still = entry[0], float(entry[1])
            if still <= SHARE_EPSILON:
                continue
            lot = next((held for held in self.holdings.lots if held.lot_id == lot_id), None)
            if lot is None:
                detail = (
                    f"{tracked.symbol} sale {tracked.client_order_id!r} names lot {lot_id!r}, "
                    "which is not open. Not applying -- reconcile."
                )
                logger.error(detail)
                self._report_incident(
                    "accounting_discrepancies", detail, order=tracked.client_order_id
                )
                return
            take = min(still, lot.shares, remaining)
            try:
                economics = validate_sell(
                    lot, take, delta.avg_price, ZeroCostModel(), reason=SellReason.PROFIT_TARGET
                )
            except NoLossViolation as exc:
                self._report_incident(
                    "no_loss_violations", str(exc), order=tracked.client_order_id, lot=lot_id
                )
                return
            cost = lot.buy_price * take
            self.holdings.sell(lot, take, economics.net_sell_proceeds)
            self.store.record_instrument_shares(lot, self.holdings.is_open(lot))
            self.state.credit_sale(economics.net_sell_proceeds, self.settlement_days)
            entry[1] = still - take
            remaining -= take
            self._report_fill(
                side="sell",
                symbol=lot.symbol,
                reason=tracked.purpose or "reserve",
                lot=lot_id,
                qty=float(take),
                price=float(delta.avg_price),
                proceeds=float(economics.net_sell_proceeds),
                cost=float(cost),
                pnl=float(economics.net_sell_proceeds) - float(cost),
                purpose="cash_instrument",
            )
        logger.info(
            f"{tracked.symbol} SELL filled: {delta.qty} @ {delta.avg_price}; "
            f"cash={self.state.cash:.2f}"
        )

    def _instrument_report(self) -> dict | None:
        """The cash instrument's part of the tick's decision report."""
        if self.cash_instrument is None:
            return None
        return {
            "symbol": self.cash_instrument.symbol,
            "shares": round(self.holdings.shares, 6),
            "price": self.instrument_price,
            "value": round(self.instrument_value(), 2),
            "cost": round(self.holdings.cost, 2),
            "lots": len(self.holdings.lots),
            "reserve_pct": self.cash_instrument.reserve_pct,
            "rebalanced": self._instrument_session,
            "orders": [
                {"kind": t.kind, "purpose": t.purpose, "id": t.client_order_id}
                for t in self._instrument_orders()
            ],
            "note": self._instrument_note,
        }
