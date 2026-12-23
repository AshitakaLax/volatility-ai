"""
Forecast Window: Daily Harvest (daily_harvest_dd_sizing.py) steered through a
dated forecast window by the forecast's own branch structure --
docs/research/forecast-window-2027.md.

The Dec 12, 2026 forecast ("Tech correction odds through April 2027") does not
call a direction. It splits the window into branches with stated ranges and
weights: a V-recovery to a new record (20%), a range between 24,500 and 29,000
on the Nasdaq-100 (35%), a shallow bear that closes below 24,980 but holds
above about -12% (30%), and a deep bear to -15..-25% (15%). Which branch is
live is mostly a matter of which levels the index has crossed: above the range
top only the recovery is left, below the bear line only the two bears, below
the shallow bear's floor only the deep one. This book reads that from the
fund's own price and sets how much of the account the grid may hold from it.
Everything that buys and sells is an existing book's:

  Daily Harvest       the calm grid, the capitulation reversal lots, the
                      day / swing split, the drawdown budget, the turbulent
                      grid, the seeds, the banking sale and the regime exit
                      -- every parameter of daily_harvest_dd is accepted and
                      means what it means there.

What this class adds, all of it off until window_from is set:

  THE INDEX LEVEL, FROM THE FUND (no second symbol: the engine sees one)
  window_from         the forecast's first session. The anchor is the fund's
                      close before it (the forecast's Dec 11 close), or the
                      session's first open for a run that starts on it.
  window_until        the forecast's last session (optional). After it the
                      book is Daily Harvest as configured, without the cap or
                      the turbulent grid -- which buy only inside the window.
  index_leverage      the fund's daily leverage (3 for TQQQ). The level is
                      x = exp((ln(P / anchor) + D) / L) - 1, where D adds back
                      what a daily-reset fund loses to its own variance
                      (sum of r^2 x (L - 1) / (2L) over the window's completed
                      sessions, r the fund's daily return) and to its yearly
                      costs (index_cost_pct / 252 a session): the index's own
                      move, read from the fund causally.
  index_cost_pct      the fund's yearly cost: expense ratio + (L - 1) x the
                      bill rate + its swap spread (TQQQ at a 4.2% bill:
                      0.84 + 8.4 + STQQQ's calibrated ~1% = about 10%).

  THE BRANCH (a state, updated at each session's open from the last close)
  range_top           above this level only the recovery branch is left
                      (the forecast's range tops at 29,000: +10.2%).
  bear_line           below it only the two bears (24,980: -5.07%).
  crash_line          below it only the deep bear (the shallow bear's floor,
                      -12%).
  The state moves RANGE -> BULL above range_top, RANGE -> BEAR below
  bear_line, BEAR -> CRASH below crash_line; BULL falls back to RANGE below
  the anchor (the recovery is off), BEAR and CRASH back to RANGE above
  recover_line (+4%: no bear ends that high).

  THE CAP (the share of equity the book may hold, by state and level)
  cap_range, cap_bull, cap_bear, cap_crash
                      each a piecewise-linear schedule "level:cap,level:cap"
                      in the index level (flat beyond its end knots), e.g.
                      "-0.05:0.6,0.0:0.4,0.06:0.05" holds 60% at the bear
                      line, 40% at the anchor and 5% near the range top. A buy
                      (grid, reversal or core) that would take the book above
                      the cap is cut to fit, in whole shares, or not made;
                      seeds are the owner's deliberate bet and are not capped.
                      The cap counts what the open lots COST, not what they
                      are worth: a cap on market value refills as lots fall,
                      and averaging down a 3x fund through a bust that way
                      lost 80% in 2000 and 2008 (the doc's history table).
                      Committed cost stops buying once spent, whatever the
                      price does, until lots sell.
  turbulent_grid_states  the branches in which Daily Harvest's turbulent grid
                      may buy ("RANGE,BEAR,CRASH" by default): a recovery
                      bought on a turbulent grid has no regime exit to leave
                      by if it fails, so it is bought on the calm grid only.
  window_regime_exit  Daily Harvest's regime_exit while the window is open
                      ("profitable" by default: the forecast expects most of
                      its swings to come back, and selling calm lots at a loss
                      at every flip cost the range branch 15-20 points);
                      outside the window regime_exit applies as configured.
  band_trim_minutes   at these session minutes a book above its cap by more
                      than band_trim_slack of equity sells calm-kind lots up
                      at least bank_min_gain, at the market, until it is
                      within it: a profit-target sale, so the cap trims only
                      winners and never sells below cost.

THE REPORT'S SIGMA (the forecast's volatility as the session's report)
  report_sigma_pct    the index's one-day sigma the forecast prices (VXN 31
                      -> 1.95%). Inside the window every session without a
                      report of its own gets normal quantiles at
                      index_leverage x this (x report_event_scale on the
                      catalyst dates in report_events), median 0 -- Forecast
                      Harvest's day level and Daily Harvest's tail multiplier
                      then read the forecast's volatility instead of the
                      fund's trailing one.

NOTHING NEW CAN SELL BELOW COST

The cap only cuts or skips buys, and the trim sells only lots up at least
bank_min_gain, through engine/trading/no_loss_guard.py like any target sale.
The one loss path is still the regime exit of the parent, behind
execution.allow_signal_exit, and regime_exit "profitable" or "none" removes it.

LIVE

The index level, the branch and the cap are rebuilt from the window's
sessions, so a cold-started trader replays from window_from as Forecast
Harvest replays its history (live_history_sessions covers the window).
"""

from __future__ import annotations

import inspect
import math
from datetime import date
from itertools import pairwise
from typing import Any

from engine.core.exceptions import ConfigurationError
from engine.core.market_context import MarketContext
from research.strategies.daily_harvest_dd_sizing import REGIME_EXITS, DailyHarvestDrawdownSizing
from research.strategies.forecast_harvest_sizing import NORMAL_Z, _date

STATES: tuple[str, ...] = ("RANGE", "BULL", "BEAR", "CRASH")

# The Dec 12, 2026 forecast's dated catalysts inside its window (its calendar:
# CPI, jobs, PCE / GDP, FOMC decisions, quarterly expiries, and the megacap
# results it names -- those without a confirmed date on their likely day).
REPORT_EVENTS_2027 = (
    "2026-12-15,2026-12-18,2026-12-23,2027-01-08,2027-01-13,2027-01-27,2027-01-28,"
    "2027-02-04,2027-02-05,2027-02-11,2027-02-25,2027-03-05,2027-03-10,2027-03-17,"
    "2027-03-19,2027-03-31,2027-04-02,2027-04-13,2027-04-28,2027-04-29"
)


def parse_schedule(value: Any, name: str) -> tuple[tuple[float, float], ...]:
    """'level:cap,level:cap' -> sorted knots; caps in [0, 1]."""
    if value is None or value == "":
        return ()
    items = value if isinstance(value, (list, tuple)) else str(value).split(",")
    knots = []
    for item in items:
        if isinstance(item, (list, tuple)):
            level, cap = item
        else:
            level, _, cap = str(item).partition(":")
        try:
            knot = (float(level), float(cap))
        except ValueError:
            raise ConfigurationError(f"{name}: '{item}' is not level:cap") from None
        if not 0.0 <= knot[1] <= 1.0:
            raise ConfigurationError(f"{name}: cap {knot[1]} is outside [0, 1]")
        knots.append(knot)
    return tuple(sorted(knots))


def schedule_at(knots: tuple[tuple[float, float], ...], x: float) -> float:
    """The schedule's cap at level x: linear between knots, flat beyond."""
    if not knots:
        return 1.0
    if x <= knots[0][0]:
        return knots[0][1]
    for (x0, c0), (x1, c1) in pairwise(knots):
        if x <= x1:
            return c0 + (c1 - c0) * (x - x0) / (x1 - x0) if x1 > x0 else c1
    return knots[-1][1]


def _dates(value: Any) -> frozenset[date]:
    if value is None or value == "":
        return frozenset()
    items = value if isinstance(value, (list, tuple)) else str(value).split(",")
    return frozenset(_date(str(v).strip()) for v in items if str(v).strip())


class ForecastWindowSizing(DailyHarvestDrawdownSizing):
    """See module docstring. strategy_id: forecast_window."""

    def __init__(
        self,
        *,
        window_from: str | date | None = None,
        window_until: str | date | None = None,
        index_leverage: float = 3.0,
        index_cost_pct: float = 10.0,
        range_top: float = 0.102,
        bear_line: float = -0.0507,
        crash_line: float = -0.12,
        recover_line: float = 0.04,
        cap_range: str | None = None,
        cap_bull: str | None = None,
        cap_bear: str | None = None,
        cap_crash: str | None = None,
        turbulent_grid_states: str = "RANGE,BEAR,CRASH",
        window_regime_exit: str = "profitable",
        band_trim_minutes: str | None = "30,375",
        band_trim_slack: float = 0.02,
        report_sigma_pct: float | None = None,
        report_events: str | None = None,
        report_event_scale: float = 1.5,
        **harvest: Any,
    ) -> None:
        super().__init__(**harvest)
        if not float(index_leverage) >= 1.0:
            raise ConfigurationError(f"index_leverage must be at least 1, got {index_leverage}")
        if not crash_line < bear_line < 0.0 < recover_line < range_top:
            raise ConfigurationError(
                "need crash_line < bear_line < 0 < recover_line < range_top, got "
                f"{crash_line}, {bear_line}, {recover_line}, {range_top}"
            )
        if not 0.0 <= float(band_trim_slack) < 1.0:
            raise ConfigurationError(f"band_trim_slack must be in [0, 1), got {band_trim_slack}")
        if report_sigma_pct is not None and not float(report_sigma_pct) > 0:
            raise ConfigurationError("report_sigma_pct must be positive")
        if not float(report_event_scale) > 0:
            raise ConfigurationError("report_event_scale must be positive")
        self.window_from = _date(window_from)
        self.window_until = _date(window_until)
        if self.window_from and self.window_until and self.window_until < self.window_from:
            raise ConfigurationError("window_until is before window_from")
        self.index_leverage = float(index_leverage)
        self.index_cost_pct = float(index_cost_pct)
        self.range_top = float(range_top)
        self.bear_line = float(bear_line)
        self.crash_line = float(crash_line)
        self.recover_line = float(recover_line)
        self.caps = {
            "RANGE": parse_schedule(cap_range, "cap_range"),
            "BULL": parse_schedule(cap_bull, "cap_bull"),
            "BEAR": parse_schedule(cap_bear, "cap_bear"),
            "CRASH": parse_schedule(cap_crash, "cap_crash"),
        }
        states = {
            s.strip().upper() for s in str(turbulent_grid_states or "").split(",") if s.strip()
        }
        if states - set(STATES):
            raise ConfigurationError(
                f"turbulent_grid_states must name branches from {STATES}, got {turbulent_grid_states!r}"
            )
        self.turbulent_grid_states = frozenset(states)
        if window_regime_exit not in REGIME_EXITS:
            raise ConfigurationError(
                f"window_regime_exit must be one of {REGIME_EXITS}, got {window_regime_exit!r}"
            )
        self.window_regime_exit = window_regime_exit
        minutes = [] if not band_trim_minutes else str(band_trim_minutes).split(",")
        self.band_trim_minutes = frozenset(int(m) for m in minutes if str(m).strip())
        if any(not 0 <= m < 390 for m in self.band_trim_minutes):
            raise ConfigurationError("band_trim_minutes must be session minutes in [0, 390)")
        self.band_trim_slack = float(band_trim_slack)
        self.report_sigma_pct = None if report_sigma_pct is None else float(report_sigma_pct)
        self.report_events = _dates(report_events)
        self.report_event_scale = float(report_event_scale)
        # The window's state.
        self._window_open = False
        self._window_done = False
        self._index_anchor: float | None = None  # the fund's close before window_from
        self._drag = 0.0  # what the fund lost to variance and costs, in log terms
        self._prev_ref: float | None = None
        self.index_level: float | None = None  # at the last close
        self.index_low = 0.0
        self.index_high = 0.0
        self.branch = "RANGE"
        self.branch_changes = 0
        # What the open lots cost (seeds aside), from the walks that see them,
        # and a buy sized but not yet seen as a lot.
        self._lot_cost: dict[str, float] = {}
        self._cost_inflight = 0.0
        self._cost_inflight_bars = 0
        self._fw_lots_prev = 0
        self._count_walk = False
        # The band trim, from the bar it is decided on to the walk.
        self._band_trim_now = False
        self._band_excess = 0.0
        self._band_ids: set[str] = set()
        self.band_trims = 0
        self.band_cuts = 0
        self.band_refusals = 0
        self.cap_now: float | None = None

    # ------------------------------------------------------------ the report

    def _forecast_for(self, session: date):
        own = super()._forecast_for(session)
        if own is not None or self.report_sigma_pct is None:
            return own
        if self.window_from is None or session < self.window_from:
            return None
        sigma = self.index_leverage * self.report_sigma_pct
        if session in self.report_events:
            sigma *= self.report_event_scale
        return {q: z * sigma for q, z in NORMAL_Z.items()}

    # ------------------------------------------------------------ the level

    def level_at(self, price: float) -> float | None:
        """The index's move since the anchor, read from the fund at `price`."""
        if not self._index_anchor or price <= 0:
            return None
        return math.expm1((math.log(price / self._index_anchor) + self._drag) / self.index_leverage)

    def _new_session(self, context: MarketContext) -> None:
        super()._new_session(context)
        session = context.timestamp.date()
        if self.window_from is None or session < self.window_from:
            return
        if self.window_until is not None and session > self.window_until:
            # The forecast has expired: Daily Harvest as it is, no cap, no
            # turbulent grid (lots bought under the cap keep their targets).
            self._window_open = False
            self._window_done = True
            return
        if self._window_done:
            return
        if not self._window_open:
            # The anchor is the close before the window -- or, for a run that
            # starts on window_from with no earlier close, its first open.
            anchor = float(self._ref_close) if self._ref_close else float(context.open)
            self._window_open = True
            self._index_anchor = anchor
            self._prev_ref = anchor
            self.index_level = 0.0
            return
        if self._ref_close is None:
            return
        ref = float(self._ref_close)
        # The completed session's variance and a session of costs, then the level.
        if self._prev_ref and self._prev_ref > 0:
            r = ref / self._prev_ref - 1.0
            lev = self.index_leverage
            self._drag += r * r * (lev - 1.0) / (2.0 * lev) + self.index_cost_pct / 100.0 / 252.0
        self._prev_ref = ref
        x = self.level_at(ref)
        if x is None:
            return
        self.index_level = x
        self.index_low = min(self.index_low, x)
        self.index_high = max(self.index_high, x)
        before = self.branch
        if self.branch == "RANGE":
            if x > self.range_top:
                self.branch = "BULL"
            elif x < self.bear_line:
                self.branch = "BEAR"
        elif (self.branch == "BULL" and x < 0.0) or (
            self.branch in ("BEAR", "CRASH") and x > self.recover_line
        ):
            self.branch = "RANGE"
        if self.branch == "BEAR" and x < self.crash_line:
            self.branch = "CRASH"
        self.branch_changes += self.branch != before

    def cap_at(self, price: float) -> float | None:
        """The share of equity the book may hold at `price` (None outside the
        window, or with no schedule for the branch)."""
        if not self._window_open:
            return None
        knots = self.caps.get(self.branch) or ()
        if not knots:
            return None
        x = self.level_at(price)
        return None if x is None else schedule_at(knots, x)

    # ------------------------------------------------------------ per bar

    def record_tick(self, context: MarketContext) -> None:
        super().record_tick(context)
        self._band_trim_now = False
        # A lot closed since the last bar: walk the lots so its cost leaves
        # the committed total (retain_lots prunes it).
        lots = int(context.open_lot_count)
        self._count_walk = lots < self._fw_lots_prev and bool(self._lot_cost)
        self._fw_lots_prev = lots
        if self._cost_inflight > 0:
            self._cost_inflight_bars += 1
            if self._cost_inflight_bars > 5:
                self._cost_inflight = 0.0  # never filled
        minute = context.time_of_day_flag
        if not self._window_open or minute < 0 or minute not in self.band_trim_minutes:
            return
        cap = self.cap_at(float(context.price))
        self.cap_now = cap
        if cap is None:
            return
        equity = float(context.equity)
        exposure = max(0.0, equity - float(context.cash))
        excess = exposure - cap * equity
        if equity > 0 and excess > self.band_trim_slack * equity:
            self._band_trim_now = True
            self._band_excess = excess

    # ------------------------------------------------------------ buying

    def committed(self) -> float:
        """What the open lots (seeds aside) cost, plus a buy not yet seen."""
        return sum(self._lot_cost.values()) + self._cost_inflight

    def _budget_room(self, context: MarketContext) -> float:
        room = super()._budget_room(context)
        cap = self.cap_at(float(context.price))
        if cap is None:
            return room
        band_room = cap * float(context.equity) - self.committed()
        if band_room < room:
            if band_room <= 0:
                self.band_refusals += 1
            else:
                self.band_cuts += 1
            return band_room
        return room

    def _grid_trigger_level(
        self, context: MarketContext, last_buy_price: float, step: float
    ) -> float:
        if self.turbulent_grid_scale > 0 and (
            not self._window_open or self.branch not in self.turbulent_grid_states
        ):
            # The turbulent grid is the forecast's: it buys only inside the
            # window, under the cap, in the branches that allow it.
            saved = self.turbulent_grid_scale
            self.turbulent_grid_scale = 0.0
            try:
                return super()._grid_trigger_level(context, last_buy_price, step)
            finally:
                self.turbulent_grid_scale = saved
        return super()._grid_trigger_level(context, last_buy_price, step)

    def calculate_trade_value(self, context: MarketContext) -> float:
        value = super().calculate_trade_value(context)
        if value > 0 and not self._buying_seed:
            self._cost_inflight += value
            self._cost_inflight_bars = 0
        return value

    # ------------------------------------------------------------ selling

    def wants_lot_retargeting(self) -> bool:
        # A new lot is walked too, so its cost is counted on the bar after its
        # fill (the in-flight amount stands for it until then).
        return (
            self._band_trim_now
            or self._count_walk
            or (self._window_open and bool(self._new_lot))
            or super().wants_lot_retargeting()
        )

    def _count_cost(self, lot) -> None:
        oid = lot.order_id
        if oid in self._seed_ids or getattr(lot, "entry_tag", None) == "seed":
            self._lot_cost.pop(oid, None)
            return
        cost = float(lot.shares) * float(lot.buy_price)
        if oid not in self._lot_cost:
            self._cost_inflight = max(0.0, self._cost_inflight - cost)
        self._lot_cost[oid] = cost

    def adjust_profit_target(self, lot, context: MarketContext) -> float | None:
        result = self._adjust(lot, context)
        self._count_cost(lot)
        return result

    def lots_to_retarget(self, open_lots, context: MarketContext):
        """Daily Harvest's lots and any whose cost is not counted yet; every
        lot on a bar that trims a band. (A part-sold lot, whose cost changed,
        is already among Forecast Harvest's.)"""
        if self._band_trim_now:
            return open_lots
        asked = super().lots_to_retarget(open_lots, context)
        if asked is open_lots:
            return open_lots
        ids = {lot.order_id for lot in asked}
        counted, seeds = self._lot_cost, self._seed_ids
        return [
            lot
            for lot in open_lots
            if lot.order_id in ids or (lot.order_id not in counted and lot.order_id not in seeds)
        ]

    def _adjust(self, lot, context: MarketContext) -> float | None:
        oid = lot.order_id
        if (
            self._band_trim_now
            and self._band_excess > 0
            and oid in self._known_ids
            and oid not in self._seed_ids
            and oid not in self._reversal_ids
        ):
            price = float(context.price)
            gain = price * (1 - 1e-9) / float(lot.buy_price) - 1.0
            if self.bank_min_gain <= gain < float(lot.profit_target):
                self._band_excess -= float(lot.shares) * price
                self._band_ids.add(oid)
                self.band_trims += 1
                return gain
        return super().adjust_profit_target(lot, context)

    def harvest_quantity(self, lot, context: MarketContext) -> float:
        oid = lot.order_id
        if oid in self._band_ids:
            # Trimmed whole, as the banking sale sells a lot (its day part too).
            self._band_ids.discard(oid)
            self._day_parts.pop(oid, None)
            self._split_pending.discard(oid)
            self._core_ids.discard(oid)
            self._core_shares.pop(oid, None)
            return float(lot.shares)
        return super().harvest_quantity(lot, context)

    def lots_to_liquidate(self, open_lots, context: MarketContext) -> list:
        """Inside the window the regime exit is window_regime_exit; outside
        it, Daily Harvest's own regime_exit."""
        if not self._window_open or self.window_regime_exit == self.regime_exit:
            return super().lots_to_liquidate(open_lots, context)
        saved = self.regime_exit
        self.regime_exit = self.window_regime_exit
        try:
            return super().lots_to_liquidate(open_lots, context)
        finally:
            self.regime_exit = saved

    def retain_lots(self, open_order_ids) -> None:
        super().retain_lots(open_order_ids)
        keep = set(open_order_ids)
        self._band_ids &= keep
        for oid in [k for k in self._lot_cost if k not in keep]:
            self._lot_cost.pop(oid, None)

    def resume(self, open_lots) -> None:
        """A restarted trader's open lots count toward the cap at once.

        The committed total is otherwise built from lot walks, and a live
        trader starts every session cold: until the first walk the cap would
        read nothing committed and let the session's first buys past it.
        What a lot cost is what _count_cost would book on its next walk."""
        lots = list(open_lots)
        super().resume(lots)
        self._lot_cost.clear()
        self._cost_inflight = 0.0
        self._cost_inflight_bars = 0
        for lot in lots:
            self._count_cost(lot)
        self._fw_lots_prev = len(lots)

    def live_history_sessions(self) -> int:
        """Enough sessions to rebuild the window's level and branch too."""
        base = int(super().live_history_sessions() or 0)
        if self.window_from is None:
            return base
        return max(base, 120)

    def diagnostics(self) -> dict:
        out = super().diagnostics()
        out.update(
            window_open=self._window_open,
            index_anchor=self._index_anchor,
            index_level=self.index_level,
            index_low=self.index_low,
            index_high=self.index_high,
            branch=self.branch,
            branch_changes=self.branch_changes,
            cap_now=self.cap_now,
            band_trims=self.band_trims,
            band_cuts=self.band_cuts,
            band_refusals=self.band_refusals,
        )
        return out


def _signature() -> inspect.Signature:
    """The run form reads parameters through inspect.signature and skips a
    **kwargs catch-all: Daily Harvest's parameters plus this class's own."""
    own = [
        p
        for p in inspect.signature(ForecastWindowSizing.__init__).parameters.values()
        if p.kind is inspect.Parameter.KEYWORD_ONLY
    ]
    parent = list(inspect.signature(DailyHarvestDrawdownSizing.__init__).parameters.values())
    names = {p.name for p in own}
    kept = [p for p in parent if p.name not in names]
    return inspect.Signature(
        [kept[0]] + [p.replace(kind=inspect.Parameter.KEYWORD_ONLY) for p in kept[1:]] + own
    )


ForecastWindowSizing.__init__.__signature__ = _signature()  # type: ignore[attr-defined]
ForecastWindowSizing.__init__.__annotations__ = {
    **{
        k: v
        for k, v in DailyHarvestDrawdownSizing.__init__.__annotations__.items()
        if k != "return"
    },
    **ForecastWindowSizing.__init__.__annotations__,
}

__all__ = [
    "REPORT_EVENTS_2027",
    "STATES",
    "ForecastWindowSizing",
    "parse_schedule",
    "schedule_at",
]
