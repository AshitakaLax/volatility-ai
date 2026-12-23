"""
One backtest run: one strategy, one grid step and profit target, one dataset.

OptimizationController._simulate_single builds a Simulation and runs it; a
sweep is many of them. Every bar goes through the same phases, in the order
the live loop's tick takes them:

  1. the session boundary   settlement and cash interest
  2. the mark               equity, peak, drawdown; the cash sleeve rebalanced
  3. record_tick            every bar, unconditionally
  4. _harvest               retargets, signal exits, marketable lots
  5. _buy                   the grid trigger, sizing, the clamp, the fill

Steps 3 to 5 call engine/trading/decision_cycle.py, which the live loop calls
too, so the sequence exists once. Every sale passes no_loss_guard.

--------------------------------------------------------------------
FILL MODELS

"close" (default): a sell needs the bar's CLOSE at or above the lot's target,
a buy needs the close at or below the trigger level, and a buy fills at the
close. tests/fixtures/regression_baseline.py pins it.

"intrabar" models the resting LIMIT orders a grid works by: a level the bar
TOUCHED (high >= target, low <= trigger) fills. On ten years of TQQQ minutes
the close-only model sees roughly half those fills, because the median bar's
range (14.5 bps) is twice its close-to-close move (6.8 bps). intrabar_fill
says at what price (ExecutionConfig.intrabar_fill): "level" books the level;
"open_or_level" and "causal" book the open when the bar opened past it.

intrabar_priority decides which phase goes first on a bar that touched both a
target and the trigger, which OHLC alone cannot order: 14.5% of bars at
representative thresholds. "sell_first" is the canonical sequence. Under the
close model there is one price and nothing to order.
"""

from __future__ import annotations

import dataclasses
import logging

import pandas as pd

from engine.core.holdings import InstrumentHoldings
from engine.core.idempotency import ProcessedEventStore
from engine.core.ledger import SHARE_EPSILON, AssetLotLedger
from engine.core.market_context import MarketContext, SimulationResult
from engine.core.risk_overlay import SessionOverlay, session_step, session_target
from engine.execution.order_management_system import OrderManagementSystem, OrderStatus
from engine.trading import cash_instrument as cash_book
from engine.trading import decision_cycle
from engine.trading.no_loss_guard import (
    MONEY_EPSILON,
    NoLossViolation,
    SellReason,
    compute_sell_economics,
    validate_sell,
)
from research.analysis.performance_analyzer import (
    PerformanceAnalyzer,
    annual_returns,
    curve_metrics,
    trade_metrics,
)
from research.strategies.sizing_indicators import WilderRSI

logger = logging.getLogger("Optimizer")

_NO_SUPERSEDES: frozenset = frozenset()


class BacktestState:
    """Enforces isolated state management for simulation iterations."""

    def __init__(self, initial_cash: float, start_price: float):
        """Fresh mutable state for one combination.

        A new instance per combination is what keeps sweeps independent:
        cash, the grid reference price, and the running peak/drawdown all
        start clean, so one combination's trades cannot influence
        another's. start_price seeds last_buy_price so the first grid
        trigger is measured from the dataset's opening price.
        """
        self.cash = initial_cash
        self.last_buy_price = start_price
        self.peak_equity = initial_cash
        self.max_drawdown = 0.0

        # T+N SETTLEMENT. `cash` stays TOTAL cash so equity is unaffected
        # -- unsettled proceeds are really yours, they just cannot be
        # spent yet. `unsettled` is the part of it that has not settled,
        # and buying_power is the difference.
        #
        # This models the constraint a CASH ACCOUNT actually imposes, and
        # the target deployment is one: a Traditional IRA where proceeds
        # settle T+1 and buying with unsettled funds is a good-faith
        # violation. Every recorded result in this project was produced
        # with settlement_days=0, i.e. assuming proceeds redeploy
        # instantly -- across roughly 2,000 trades a year.
        self.unsettled = 0.0
        self._pending: list[tuple[int, float]] = []
        self.session = 0

    @property
    def buying_power(self) -> float:
        """Cash that can actually be spent right now.

        Floored at zero rather than allowed negative: a buy debits total
        cash while unsettled is unchanged, so cash can legitimately fall
        below unsettled. That means "nothing spendable", not "negative
        spendable", and letting it go negative would silently invert
        comparisons at the buy gate.
        """
        return max(0.0, self.cash - self.unsettled)

    def credit_sale(self, amount: float, settlement_days: int) -> None:
        """Book sale proceeds, settling `settlement_days` sessions later."""
        self.cash += amount
        if settlement_days <= 0:
            return
        self.unsettled += amount
        # session is a day ORDINAL, so maturity is an ordinal too. A
        # weekend or holiday between the trade and its settlement date
        # therefore settles it on the next day PRESENT IN THE DATA rather
        # than on a calendar day that never trades, because
        # advance_session only fires on days the loop actually sees.
        self._pending.append((self.session + settlement_days, amount))

    def advance_session(self, session: int) -> None:
        """Move to a new trading session and settle what has matured."""
        self.session = session
        if not self._pending:
            return
        still_pending = []
        for settles_on, amount in self._pending:
            if settles_on <= session:
                self.unsettled -= amount
            else:
                still_pending.append((settles_on, amount))
        self._pending = still_pending
        # Floating-point residue only; a real imbalance would be a bug.
        if not self._pending:
            self.unsettled = 0.0

    def accrue_daily_interest(self, daily_rate: float) -> None:
        """Credit one day of money-market yield on the FULL cash balance.

        Unsettled included, deliberately: a real cash-sweep account
        (Fidelity's SPAXX core position, which is what this models --
        see ExecutionConfig.cash_yield_pct) earns yield on money sitting
        there regardless of settlement status. T+N settlement restricts
        what can be SPENT, not what earns yield -- unlike buying_power,
        this reads plain `cash`, not the settled subset.

        Compounds `cash` in place rather than tracking accrued interest
        separately: nothing downstream (buying_power, equity) needs to
        distinguish principal from interest, and a strategy that then
        buys with it is just spending real, already-credited cash.
        """
        self.cash *= 1.0 + daily_rate


class _OverlayStats:
    """A run's account of the nightly risk report's overlay: how many
    sessions it set, how many it paused, the mean step multiplier over them,
    and the buys and dollars its sessions held back (every clamp on those
    sessions, the lot cap and drawdown ramp included). Metrics, not
    parameters (engine/warehouse/duckdb_sink.METRIC_KEYS)."""

    def __init__(self) -> None:
        self._sessions: dict = {}
        self.withheld_buys = 0
        self.withheld_dollars = 0.0

    def see(self, session, overlay: SessionOverlay | None) -> None:
        if overlay is not None and session not in self._sessions:
            self._sessions[session] = overlay

    def buy(self, proposed: float, approved: float) -> None:
        if approved < proposed:
            self.withheld_buys += 1
            self.withheld_dollars += float(proposed) - float(approved)

    def metrics(self) -> dict:
        overlays = list(self._sessions.values())
        return {
            "Overlay Sessions": len(overlays),
            "Overlay Paused Sessions": sum(1 for o in overlays if o.pause),
            "Overlay Mean Step Multiplier": (
                sum(o.step_multiplier for o in overlays) / len(overlays) if overlays else 1.0
            ),
            "Overlay Buys Withheld": self.withheld_buys,
            "Overlay Dollars Withheld": round(self.withheld_dollars, 2),
        }


class _CashSleeve:
    """The cash instrument (CashInstrumentConfig): a second instrument,
    usually a T-bill ETF, holding the cash the strategy is not using.

    The strategy never sees it: its value is added to the cash in the context
    the strategy sizes from, so `equity - cash` is still the traded fund's
    exposure. At each session's first bar the cash is brought back to the
    reserve. A due buy that cash cannot cover sells the oldest lots the
    no-loss guard permits and WAITS for the next bar, as the live loop must
    wait for the sale's fill (engine/trading/cash_instrument.py). Sale
    proceeds settle like any other, so under T+N only the session's rebalance
    can use them."""

    def __init__(self, config, closes, days, state: BacktestState, settlement_days: int) -> None:
        self.config = config
        self.holdings = InstrumentHoldings(config.symbol)
        self.costs = config.build_cost_model()
        self.closes = closes
        self.days = days
        self.state = state
        self.settlement_days = settlement_days
        self.value = 0.0
        self.price = 0.0
        self.funding_sales = self.unfunded_buys = 0
        self._weights = 0.0
        self._day = None
        # Cash a funding sale raised for a waiting buy, kept out of the
        # session's rebalance until that buy has been decided again (the bar
        # after the sale). Without it a sale on a session's last bar is swept
        # straight back at the next session's first bar, and the buy waits
        # forever.
        self._earmark, self._earmark_bar = 0.0, -1

    @property
    def fundable(self) -> float:
        """What the instrument can pay toward this bar's buy: all of it when
        sales settle at once, none under T+N."""
        return self.value if self.settlement_days <= 0 else 0.0

    def _sell(self, plan) -> None:
        """Each slice through the guard (PROFIT_TARGET: the reason that
        refuses any loss, which a cash-instrument sale must never realise)."""
        for sale in plan.sales:
            economics = validate_sell(
                sale.lot, sale.shares, self.price, self.costs, reason=SellReason.PROFIT_TARGET
            )
            self.holdings.sell(sale.lot, sale.shares, economics.net_sell_proceeds)
            self.state.credit_sale(economics.net_sell_proceeds, self.settlement_days)

    def mark(self, bar_index: int, open_assets: float) -> float:
        """Price the holding for this bar, rebalancing it first at the
        session's first one. 0 while the instrument has no price yet."""
        self.price, self.value = self.closes[bar_index], 0.0
        if not self.price > 0.0:  # False for NaN too
            return 0.0
        day = self.days[bar_index]
        if day != self._day:
            self._day = day
            move = cash_book.plan_session(
                max(0.0, self.state.buying_power - self._earmark),
                self.state.cash + open_assets + self.holdings.value(self.price),
                self.holdings,
                self.price,
                self.costs,
                self.config,
            )
            if isinstance(move, cash_book.InstrumentPurchase):
                self.holdings.buy(move.cost_per_share, move.shares)
                self.state.cash -= move.outlay
            elif move is not None:
                self._sell(move)
        self.value = self.holdings.value(self.price)
        return self.value

    def weigh(self, equity: float) -> None:
        if equity > 0:
            self._weights += self.value / equity

    def fund(self, trade_value: float, equity: float, bar_index: int) -> bool:
        """Raise what cash lacks for a due buy. True when it could: the buy
        then waits for the next bar."""
        plan = cash_book.plan_buy_funding(
            trade_value,
            self.state.buying_power,
            equity,
            self.holdings,
            self.price,
            self.costs,
            self.config,
        )
        if not plan.covered:
            self.unfunded_buys += 1
            return False
        self._sell(plan)
        self.funding_sales += 1
        self._earmark, self._earmark_bar = plan.raised, bar_index
        return True

    def end_bar(self, bar_index: int) -> None:
        # The waiting buy has been decided again: whatever it left is the
        # session rebalance's to invest.
        if self._earmark and bar_index > self._earmark_bar:
            self._earmark = 0.0

    @property
    def final_value(self) -> float:
        return self.holdings.value(float(self.closes[-1])) if self.holdings.shares > 0 else 0.0

    def metrics(self, bars: int) -> dict:
        return {
            "Cash Instrument Final Value": self.final_value,
            # Realised on sales plus what the open lots are up.
            "Cash Instrument PnL": self.holdings.realized_pnl
            + self.final_value
            - self.holdings.cost,
            "Cash Instrument Trades": self.holdings.buy_count + self.holdings.sell_count,
            "Cash Instrument Avg Weight %": 100.0 * self._weights / max(bars, 1),
            # Sales made for a due buy, which then waited a bar.
            "Cash Instrument Funding Sales": self.funding_sales,
            "Cash Instrument Unfunded Buys": self.unfunded_buys,
        }


class Simulation:
    """One combination, isolated: a fresh ledger, order system, event store
    and cash every time, so no run can influence another.

    `market` is the OptimizationController: the dataset and its per-bar
    calendars (event days, minutes since the open), computed once and shared
    by every combination. `strategy` is already constructed."""

    def __init__(
        self,
        market,
        strategy,
        *,
        step: float,
        target: float,
        symbol: str,
        initial_cash: float,
        cost_model,
        risk_manager,
        on_flat_reentry: str = "stale_reference",
        fill_model: str = "close",
        intrabar_priority: str = "sell_first",
        enforce_no_loss: bool = True,
        allow_signal_exit: bool = False,
        settlement_days: int = 0,
        cash_yield_pct: float | None = 0.0,
        intrabar_fill: str = "level",
        cash_instrument=None,
    ) -> None:
        self.market = market
        self.strategy = strategy
        self.step, self.target, self.symbol = step, target, symbol
        self.initial_cash = initial_cash
        self.cost_model, self.risk_manager = cost_model, risk_manager
        self.on_flat_reentry = on_flat_reentry
        self.fill_model, self.intrabar_fill = fill_model, intrabar_fill
        self.buy_first = fill_model == "intrabar" and intrabar_priority == "buy_first"
        self.enforce_no_loss = enforce_no_loss
        self.allow_signal_exit = allow_signal_exit
        self.settlement_days = settlement_days
        self.cash_yield_pct = cash_yield_pct
        # A resting limit fills at the OPEN when the bar opens past it: book
        # a price the bar actually traded. See ExecutionConfig.intrabar_fill.
        self._fills_at_open = fill_model == "intrabar" and intrabar_fill in (
            "open_or_level",
            "causal",
        )
        if fill_model == "intrabar" and intrabar_fill == "causal":
            # The level for bar t is compared with bar t's LOW, so it may
            # only use bars before t.
            strategy.use_prior_bar_trigger(True)

        self.ledger = AssetLotLedger()
        self.oms = OrderManagementSystem(mode="SIMULATION")
        # One store per run: an order id's effects land at most once. See
        # engine/core/idempotency.py for the ID-scheme contract.
        self.events = ProcessedEventStore()
        self.state = BacktestState(
            initial_cash=initial_cash, start_price=market.data["close"].iloc[0]
        )
        self.sleeve = (
            None
            if cash_instrument is None
            else _CashSleeve(
                cash_instrument,
                market._instrument_closes(cash_instrument.symbol),
                market._eastern_dates,
                self.state,
                settlement_days,
            )
        )
        # The nightly risk report (docs/daily_risk_report_plan.md): an
        # enforced overlay per session, from the RiskManager's schedule. No
        # schedule, or an advisory one, is None and changes nothing.
        self.overlay_of_bar = market._overlays_by_bar(getattr(risk_manager, "overlay", None))
        self.overlay_stats = _OverlayStats() if self.overlay_of_bar is not None else None

        self.blotter: list[dict] = []
        self.signal_exits = 0
        # A blotter column (`rsi`, which the UI filters executions by), never
        # on MarketContext: there it would be an input to every strategy.
        self._rsi: float | None = None
        # The previous bar's close, for the cost model's volatility-aware
        # slippage. None on the first bar.
        self._prev_close: float | None = None

    # ------------------------------------------------------------- the run

    def run(self) -> SimulationResult:
        market, state, ledger, sleeve = self.market, self.state, self.ledger, self.sleeve
        data, strategy = market.data, self.strategy
        fomc_flags, earnings_flags = market._fomc_flags, market._earnings_flags
        minute_flags = market._minutes_since_open
        event_intensity, minutes_to_event = market._event_intensity, market._minutes_to_event
        implied_vol_change = market._implied_vol_change
        overlay_of_bar, overlay_stats = self.overlay_of_bar, self.overlay_stats
        eastern_dates = market._eastern_dates if overlay_of_bar is not None else None
        rsi_tracker = WilderRSI(period=14)
        daily_rate = self._interest_rates()
        # Guarded so the default path pays one check per bar rather than a
        # date extraction.
        sessions_matter = self.settlement_days > 0 or daily_rate is not None
        times, values = [], []

        for bar_index, row in enumerate(data.itertuples()):
            timestamp, price = row.Index, row.close
            # At the top of the bar, so a fill reports the RSI of the bar it
            # executed on. None until the window seeds.
            self._rsi = rsi_tracker.update(price)

            # Calendar days present in the data, not exchange sessions: what
            # settles is what the next trading day can spend, and a day absent
            # from the data cannot host a trade.
            if sessions_matter:
                day = timestamp.toordinal()
                if day != state.session:
                    if daily_rate is not None:
                        state.accrue_daily_interest(daily_rate(bar_index))
                    state.advance_session(day)

            # Before the context, which carries this bar's equity and drawdown.
            open_assets = price * ledger.total_open_shares
            parked = 0.0 if sleeve is None else sleeve.mark(bar_index, open_assets)
            equity = state.cash + open_assets + parked
            if sleeve is not None:
                sleeve.weigh(equity)
            if equity > state.peak_equity:
                state.peak_equity = equity
            drawdown = (state.peak_equity - equity) / state.peak_equity
            if drawdown > state.max_drawdown:
                state.max_drawdown = drawdown

            overlay = overlay_of_bar[bar_index] if overlay_of_bar is not None else None
            if overlay_stats is not None:
                overlay_stats.see(eastern_dates[bar_index], overlay)
            context = MarketContext(
                timestamp=timestamp,
                open=row.open,
                high=row.high,
                low=row.low,
                close=price,
                # The cash instrument counts as cash to the strategy.
                cash=state.cash + parked,
                equity=equity,
                peak_equity=state.peak_equity,
                drawdown=drawdown,
                open_lot_count=len(ledger.open_lots),
                bar_index=bar_index,
                is_macro_event_day=fomc_flags[bar_index],
                is_earnings_reaction_day=earnings_flags[bar_index],
                time_of_day_flag=minute_flags[bar_index],
                volume=float(getattr(row, "volume", 0.0) or 0.0),
                event_intensity=float(event_intensity[bar_index]),
                minutes_to_event=float(minutes_to_event[bar_index]),
                implied_vol_change=float(implied_vol_change[bar_index]),
                report_supersedes=overlay.supersedes if overlay is not None else _NO_SUPERSEDES,
            )
            decision_cycle.record_tick(strategy, context)
            times.append(timestamp)
            values.append(equity)  # as the bar found it, like context.equity

            if self.buy_first:
                self._buy(context, row, overlay)
                self._harvest(context, row)
            else:
                self._harvest(context, row)
                self._buy(context, row, overlay)

            if sleeve is not None:
                sleeve.end_bar(bar_index)
            self._prev_close = price

        curve = pd.Series(data=values, index=pd.Index(times, name="timestamp"))
        return self._result(curve)

    def _interest_rates(self):
        """bar_index -> the daily rate cash earns at that session's start, or
        None when cash earns nothing. cash_yield_pct None is SMART: the
        historical rate per day (money_market_yield.py's EFFR proxy); a number
        is compounded into a daily rate once."""
        pct = self.cash_yield_pct
        if pct is None:
            by_bar = self.market._smart_cash_yield_pct
            return lambda i: (1.0 + by_bar[i] / 100.0) ** (1.0 / 365.0) - 1.0
        if pct == 0.0:
            return None
        rate = (1.0 + pct) ** (1.0 / 365.0) - 1.0
        return lambda i: rate

    # ------------------------------------------------------------- selling

    def _harvest(self, context: MarketContext, row) -> None:
        """Move targets, then sell what the strategy condemns and what the
        bar's price reached."""
        strategy, ledger = self.strategy, self.ledger
        decision_cycle.adjust_open_lot_targets(strategy, ledger, context)
        # A resting limit fills if the bar's HIGH touched the target.
        marketable = ledger.get_marketable_lots(
            context.price if self.fill_model == "close" else row.high
        )
        # Signal exits first, and out of the harvest: "close this now" means
        # now, at the bar's price, and letting the harvest win would turn it
        # into a price-contingent sale that might never fill. Empty unless
        # the strategy asks AND allow_signal_exit is set.
        liquidations = decision_cycle.collect_liquidations(
            strategy, ledger, context, allow_signal_exit=self.allow_signal_exit, as_orders=True
        )
        for order in liquidations:
            self._sell(order, context.price, SellReason.SIGNAL_EXIT, context)
        if liquidations:
            condemned = {order.lot.order_id for order in liquidations}
            marketable = [lot for lot in marketable if lot.order_id not in condemned]
        for order in decision_cycle.harvest_orders(strategy, marketable, context):
            price = order.lot.target_sell_price
            if self._fills_at_open:
                price = max(price, row.open)
            self._sell(order, price, SellReason.PROFIT_TARGET, context)

    def _sell(self, order, price: float, reason: SellReason, context: MarketContext) -> None:
        lot = order.lot
        filled = self.oms.execute_sell(lot.symbol, order.quantity, price)
        if filled.get("status") != OrderStatus.FILLED:
            logger.warning(f"Sell not filled for lot {lot.order_id}: status={filled.get('status')}")
            return
        qty, price = filled["filled_qty"], filled["filled_avg_price"]
        costed = {"context": context, "prev_close": self._prev_close}
        try:
            economics = validate_sell(lot, qty, price, self.cost_model, reason=reason, **costed)
        except NoLossViolation:
            if self.enforce_no_loss:
                return  # already logged by the guard
            # execution.enforce_no_loss=false: the same formula, unguarded.
            economics = compute_sell_economics(lot, qty, price, self.cost_model, **costed)

        def book() -> None:
            self.state.credit_sale(economics.net_sell_proceeds, self.settlement_days)
            if qty >= lot.shares - SHARE_EPSILON:
                self.ledger.close_lot(lot)
            else:  # the rest stays open at its cost basis
                self.ledger.close_lot(lot, sell_qty=qty, execution_price=price)
            if reason is SellReason.SIGNAL_EXIT:
                self.signal_exits += 1
            self._record(
                "sell",
                context,
                price,
                qty,
                lot.order_id,  # the id its BUY row carries, so the two join
                sell_reason=str(reason),
                # Not (target - basis) x qty: a signal exit may be a loss.
                profit_realized=economics.realized_pnl,
            )
            if not self.ledger.open_lots and self.on_flat_reentry == "reset_to_market":
                self.state.last_buy_price = context.price

        self.events.apply_once(filled["id"], book, event_kind="sell_fill")

    # -------------------------------------------------------------- buying

    def _buy(self, context: MarketContext, row, overlay) -> None:
        """The grid trigger, sizing, the clamp and, if it is due and paid
        for, the fill. state.cash, not context.cash: this bar's harvest has
        already landed."""
        state, strategy, sleeve = self.state, self.strategy, self.sleeve
        step = session_step(self.step, overlay) if overlay is not None else self.step
        fundable = 0.0 if sleeve is None else sleeve.fundable
        if self.fill_model == "close":
            fill_price = context.price
            decision = decision_cycle.evaluate_grid_decision(
                strategy,
                self.risk_manager,
                context,
                state.last_buy_price,
                step,
                state.buying_power + fundable,
            )
        else:
            # A TOUCH of the strategy's own level by the bar's low; sizing and
            # the fill both happen at the price the order would have got.
            level = strategy._grid_trigger_level(context, state.last_buy_price, step)
            fill_price = min(level, row.open) if self._fills_at_open else level
            decision = decision_cycle.evaluate_grid_decision(
                strategy,
                self.risk_manager,
                context,
                state.last_buy_price,
                step,
                state.cash + fundable,
                triggered=row.low <= level,
                sizing_context=dataclasses.replace(
                    context, close=fill_price, low=min(row.low, fill_price)
                ),
            )
        if not decision.triggered:
            return
        trade_value = decision.clamped_trade_value
        if overlay is not None:
            self.overlay_stats.buy(decision.proposed_trade_value, trade_value)
        if trade_value <= 0:
            return
        if (
            fundable > 0.0
            and state.buying_power + MONEY_EPSILON < trade_value
            and sleeve.fund(trade_value, context.equity, context.bar_index)
        ):
            return  # paid for now, decided again next bar
        if state.buying_power >= trade_value:
            self._fill_buy(trade_value, fill_price, context, overlay)

    def _fill_buy(self, trade_value: float, price: float, context: MarketContext, overlay) -> None:
        order = self.oms.execute_buy(self.symbol, trade_value, price)
        if order.get("status") != OrderStatus.FILLED:
            logger.warning(f"Buy not filled: status={order.get('status')}")
            return
        qty, filled_price = order["filled_qty"], order["filled_avg_price"]
        effective_price, cost = self.cost_model.apply_buy(
            filled_price, qty, context=context, prev_close=self._prev_close
        )
        outlay = (effective_price * qty) + cost
        # The combination's target, unless an enforced overlay opts the
        # session's lots into a wider one (spacing.target_follows) and the buy
        # is not one it exempts -- as the live loop does.
        target = self.target
        if overlay is not None and not decision_cycle.overlay_exempt(self.strategy, overlay):
            target = session_target(target, overlay)

        def book() -> None:
            self.ledger.register_buy(
                order["id"],
                self.symbol,
                outlay / qty,
                qty,
                target,
                entry_tag=decision_cycle.lot_tag(self.strategy),
            )
            self.state.cash -= outlay
            # Where this buy ACTUALLY filled: advancing to the close under
            # intrabar fills would ratchet the ladder from a price no order
            # transacted at.
            self.state.last_buy_price = price
            self._record("buy", context, filled_price, qty, order["id"])

        self.events.apply_once(order["id"], book, event_kind="buy_fill")

    def _record(self, side: str, context: MarketContext, price, qty, lot_id, **more) -> None:
        self.blotter.append(
            {
                "timestamp": context.timestamp,
                "side": side,
                "price": price,
                "qty": qty,
                "equity": context.equity,
                "lot_id": lot_id,
                "ticker": self.symbol,
                "bar_index": context.bar_index,
                "rsi": self._rsi,
                **more,
            }
        )

    # ---------------------------------------------------------- the result

    def _result(self, curve: pd.Series) -> SimulationResult:
        data = self.market.data
        final_price = data["close"].iloc[-1]
        final_value = self.state.cash + sum(
            lot.shares * final_price for lot in self.ledger.open_lots
        )
        if self.sleeve is not None:
            final_value += self.sleeve.final_value
        metrics = PerformanceAnalyzer.calculate_metrics(
            self.ledger, final_value, self.initial_cash, mark_price=final_price
        )
        metrics["Max Drawdown %"] = self.state.max_drawdown * 100.0
        # Always, zero included: these are the only sells that can realise a
        # loss, and an absent column reads as "none" to an analysis script.
        metrics["Signal Exit Count"] = self.signal_exits
        if self.overlay_stats is not None:
            metrics.update(self.overlay_stats.metrics())
        if self.sleeve is not None:
            metrics.update(self.sleeve.metrics(len(data)))
        blotter = pd.DataFrame(self.blotter)
        metrics.update(_return_metrics(metrics, data.index))
        metrics.update(self.market._buy_hold)  # buying at the first close and never selling
        metrics.update(_calendar_year_metrics(curve))
        metrics.update(trade_metrics(blotter))
        metrics.update(curve_metrics(curve))
        return SimulationResult(
            metrics=metrics, trade_blotter=blotter, equity_curve=curve, params=self._params()
        )

    def _params(self) -> dict:
        """What configured this run: its settings and the strategy's own
        public attributes. Underscored ones are its rolling state, which is
        neither configuration nor worth holding per result in a sweep."""
        return {
            "step": self.step,
            "target": self.target,
            "symbol": self.symbol,
            "initial_cash": self.initial_cash,
            "on_flat_reentry": self.on_flat_reentry,
            "fill_model": self.fill_model,
            "enforce_no_loss": self.enforce_no_loss,
            "allow_signal_exit": self.allow_signal_exit,
            "settlement_days": self.settlement_days,
            "cash_yield_pct": self.cash_yield_pct,
            "intrabar_fill": self.intrabar_fill,
            **{k: v for k, v in vars(self.strategy).items() if not k.startswith("_")},
        }


def _return_metrics(metrics: dict, index: pd.DatetimeIndex) -> dict:
    """Return/Drawdown and CAGR from the run's own totals.

    Return/Drawdown lets a search rank on something that PRICES drawdown:
    ranking by return alone walks into the corner where drawdown saturates
    near 80%. No drawdown is not a NaN, which would sink the best outcome to
    the bottom of a ranking: a gain is +inf and a flat run 0.0. CAGR ranks as
    Total Return % does and exists to be read against a benchmark; a total
    loss has no real rate, and -100% is its honest reading."""
    drawdown, total = metrics["Max Drawdown %"], metrics["Total Return %"]
    undrawn = float("inf") if total > 0.0 else 0.0
    ratio = total / drawdown if drawdown > 0.0 else undrawn
    days = (index[-1] - index[0]).days
    years = days / 365.25 if days > 0 else 0.0
    growth = 1.0 + total / 100.0
    if years > 0.0 and growth > 0.0:
        cagr = ((growth ** (1.0 / years)) - 1.0) * 100.0
    else:
        cagr = -100.0 if growth <= 0.0 else 0.0
    return {"Return/Drawdown": ratio, "CAGR %": cagr}


def _calendar_year_metrics(curve: pd.Series) -> dict:
    """The mean, best and worst calendar-year returns: what one smoothed CAGR
    hides. The mean is not a second annualisation and can differ from it."""
    years = annual_returns(curve)
    if not len(years):
        return {
            "Average Annual Return %": 0.0,
            "Best Year Return %": 0.0,
            "Worst Year Return %": 0.0,
        }
    return {
        "Average Annual Return %": float(years.mean()),
        "Best Year Return %": float(years.max()),
        "Worst Year Return %": float(years.min()),
    }
