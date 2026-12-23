"""
Daily Harvest, drawdown-budgeted: Forecast Harvest (forecast_harvest_sizing.py)
given a DRAWDOWN BUDGET to spend, more ways to spend it, and more of its
buying and selling set by the session's forecast -- docs/research/daily-harvest.md,
whose four profiles (daily-harvest-{40,50,60,70}-dd-forecast) are this
strategy at four budgets.

Forecast Harvest holds its drawdown near 25% by buying only in calm markets
and selling its calm lots at the first turbulent session. A book allowed to
fall 40-70% could hold more, buy in turbulence or ride through it. The sweep
(tools/probe_daily_harvest.py) found every way of doing that adds drawdown
and next to no return in a cash account: bigger or compounding lots, a
turbulent grid and keeping lots through the flip add none, and a CORE held
only while calm adds ~0.005% a session, because the calm grid already holds
most of the cash. What a budget does buy is a floor that holds on bears
deeper than 2022, and a bigger capitulation bet inside it. Every addition
below is off at its default, so daily_harvest_dd with all of them off is
forecast_harvest exactly (research/tests/test_daily_harvest_dd.py):

  THE DRAWDOWN BUDGET (Grossman & Zhou 1993, "Optimal investment strategies
  for controlling drawdowns": the drawdown-constrained optimum holds risk in
  proportion to the surplus over a floor that rises with the peak)
  dd_budget           the drawdown the book is allowed, a fraction of its
                      peak equity. The floor is (1 - dd_budget) x the peak
                      (MarketContext.peak_equity), the cushion equity minus
                      the floor. None (default): no budget.
  dd_multiplier       no buy may take the book's exposure (its lots at
                      market: equity - cash) above dd_multiplier x the
                      cushion; a buy that would is cut to fit, in whole
                      shares, or not made. At the peak a 50% budget at
                      multiplier 2 allows the whole book; 20 points down it
                      allows 2 x (0.8 - 0.5) / 0.8 = 75%.
  dd_tail_k           the multiplier from the session's forecast instead:
                      dd_tail_k / |its 5% quantile| (a fraction), clamped to
                      [dd_multiplier_min, dd_multiplier_max]. CPPI's
                      multiplier is the inverse of the worst move the cushion
                      must absorb; a session forecast to have a deeper bad
                      day buys less. Without a report the quantile is the
                      fund's own volatility's (forecast_harvest's EWMA).
  The budget only stops buying: nothing is sold for it, so a book already
  holding more than its budget allows rides its lots down (the regime exit,
  below, is still the one sale that may realise a loss). Seed lots are the
  owner's deliberate opening bet and are not budgeted.

  THE CALM CORE (the fund held only in calm spells earns what the grid does
  on a different path; beside the grid it measured +0.005% a session for
  5-13 points more drawdown and fewer sessions banked, the grid already
  holding most of the cash while calm -- docs/research/daily-harvest.md)
  calm_core           the fraction of equity held as a CORE while the
                      regime is calm (0, default: none). From core_minute of
                      every calm session the core is topped up, one core lot
                      a bar, until it is within core_band of its weight; the
                      grid trades the cash the core leaves. A core lot sells
                      whole at core_target (a profit-target sale) and is
                      bought back while the spell lasts; the regime exit
                      sells the core with the calm lots at the first
                      turbulent session, the one sale that may realise a
                      loss. Nothing is bought for the core in turbulence.
  core_lot            a core lot's size, a fraction of equity: the core is
                      bought, and trimmed, in pieces this big.
  core_target         the core lot's profit target.
  core_minute         the session minute the core is first topped up (and
                      trimmed) each session.
  core_band           the core is topped up only when it is short of its
                      weight by more than this fraction of equity, and
                      trimmed only when over it by more.
  core_vol_target     the weight x (core_vol_target / the session's one-day
                      sigma), clamped to [core_vol_min, core_vol_max], at most
                      the whole book: the core held in proportion to the
                      forecast's calm (Moreira & Muir 2017's volatility-
                      managed portfolio, on the morning report's sigma, else
                      the fund's own).
  core_trim           at core_minute, core lots up at least harvest_min_gain
                      are sold at the market while the core is over its
                      weight by more than core_band: the forecast setting how
                      much is sold as well as bought. A core lot at a loss is
                      kept.

  MORE WAYS TO SPEND IT
  turbulent_grid_scale  in TURBULENT mode the calm grid keeps buying, its lots
                      x this scale (0, default: Ultimate's reversal lots only).
                      The capitulation reversal lot still fires on its own
                      signal, and a grid lot is not counted against its one
                      a session. A turbulent grid lot is a calm-kind lot: it
                      is split into day and swing parts, and the regime exit
                      (at the next calm-to-turbulent flip) may sell it.
  turbulent_step_scale  the turbulent grid's pullback is the step x this:
                      fewer, deeper buys while the fund is violent.
  regime_exit         what a turbulent spell does with calm lots:
                        "all"         Ultimate's exit: every calm lot is sold
                                      at liquidate_minute of the spell's
                                      first session, at a loss if need be
                                      (allow_signal_exit) -- the default;
                        "profitable"  only calm lots up at least
                                      harvest_min_gain, at that minute or on
                                      any later bar of the spell once they
                                      are: winners banked, nothing sold at a
                                      loss;
                        "none"        none: they ride to their targets.

  THE FORECAST SETS WHERE BUYING STOPS
  buy_floor_k         no grid buy (calm or turbulent grid; not a reversal
                      lot, a seed or the core) fills below the previous close
                      x (1 + buy_floor_k x the session's 5% quantile), the
                      report's or the fund's own: on a day falling further
                      than the forecast's tail the grid stops catching the
                      knife. The regime reads at the close, so a crash inside
                      a calm session is the one fall it cannot see; a fresh
                      account's grid otherwise buys the whole of it
                      (docs/research/daily-harvest.md). It only skips buys.

  THE FORECAST SETS HOW MUCH IS BOUGHT
  forecast_vol_target  each grid lot (calm or turbulent; not a capitulation
                      reversal lot) x (forecast_vol_target / the session's
                      one-day sigma), clamped to [forecast_vol_min, forecast_vol_max]:
                      volatility targeting (Moreira & Muir 2017) on the
                      forecast's sigma (its 5-95 spread), else the fund's own.
                      A fixed target, unlike forecast_size_exponent's ratio to
                      the fund's recent volatility, which forecast-harvest.md
                      found added drawdown.

  THE FORECAST SETS HOW MUCH IS SOLD
  day_fraction_tilt   the day fraction of a lot bought this session is
                      day_fraction - tilt x z, z = the report's median / its
                      sigma, clamped to [0, 1]: a report leaning down banks
                      more of each new lot day by day. A lot's split is fixed
                      when it is bought; a restarted trader re-reads open day
                      parts at day_fraction (resume, below).
  bank_sigma_ratio    when the session's forecast sigma is at least this
                      multiple of the fund's own (the report expects a much
                      wider day than the fund has been having) ...
  bank_z              ... or its median / sigma is at most -bank_z ...
  bank_minute         ... then at this session minute every calm-kind lot up
                      at least bank_min_gain is sold whole at the market (a
                      profit-target sale): winners banked ahead of a day the
                      forecast fears, nothing sold below cost.

The day part's level (day_k x the report's day_quantile) and the lot tilt
(forecast_tilt) are Forecast Harvest's own and remain.

--------------------------------------------------------------------
NOTHING NEW CAN SELL BELOW COST

The budget and the forecast sizing only make buys smaller or skip them. The
banking sale, the core's trim and the day parts are profit-target sales
through engine/trading/no_loss_guard.py. A core lot is a calm lot to the
regime exit, so the core adds no new loss path. regime_exit "profitable"
and "none" take losses AWAY from the one loss path; "all" is Ultimate's exit
unchanged.

--------------------------------------------------------------------
LIVE

Everything here is read from the session's bars, its report and the ledger's
equity, cash and peak (MarketContext), so a cold-started trader rebuilds it
by replaying history as Forecast Harvest does. A turbulent grid lot carries a
calm lot's targets, so resume() reads it as one. The day fraction a resumed
day part is re-read at is day_fraction, not the tilted fraction of the
session it was bought in. A core lot is persisted through Lot.entry_tag
("core"), so resume() knows it whatever its target; a core book must name
its swing_target, so a resumed day part never takes a core lot's target for
its own.
"""

from __future__ import annotations

import inspect
import math
from typing import Any

from engine.core.exceptions import ConfigurationError
from engine.core.market_context import MarketContext
from research.strategies.forecast_harvest_sizing import (
    NORMAL_Z,
    SHARE_SLACK,
    ForecastHarvestSizing,
    forecast_sigma,
)
from research.strategies.gated_local_reference_sizing import (
    NO_BUY_LEVEL,
    GatedLocalReferenceSizing,
)
from research.strategies.ultimate_sizing import CALM, TURBULENT

REGIME_EXITS: tuple[str, ...] = ("all", "profitable", "none")
CORE = "core"
# Bars a sized core buy counts toward the core before its lot is seen: a live
# fill can land a few ticks later, and the core must not be bought twice.
CORE_INFLIGHT_BARS = 5


class DailyHarvestDrawdownSizing(ForecastHarvestSizing):
    """See module docstring. strategy_id: daily_harvest_dd."""

    def __init__(
        self,
        *,
        dd_budget: float | None = None,
        dd_multiplier: float = 2.0,
        dd_tail_k: float | None = None,
        dd_multiplier_min: float = 0.5,
        dd_multiplier_max: float = 10.0,
        turbulent_grid_scale: float = 0.0,
        turbulent_step_scale: float = 1.0,
        regime_exit: str = "all",
        forecast_vol_target: float | None = None,
        forecast_vol_min: float = 0.25,
        forecast_vol_max: float = 2.0,
        day_fraction_tilt: float = 0.0,
        bank_sigma_ratio: float | None = None,
        bank_z: float | None = None,
        bank_minute: int = 30,
        bank_min_gain: float = 0.01,
        buy_floor_k: float | None = None,
        calm_core: float = 0.0,
        core_lot: float = 0.1,
        core_target: float = 0.2,
        core_minute: int = 1,
        core_band: float = 0.05,
        core_vol_target: float | None = None,
        core_vol_min: float = 0.25,
        core_vol_max: float = 2.0,
        core_trim: bool = False,
        **harvest: Any,
    ) -> None:
        super().__init__(**harvest)
        if not 0.0 <= float(calm_core) <= 1.0:
            raise ConfigurationError(f"calm_core must be in [0, 1], got {calm_core}")
        if not 0.0 < float(core_lot) <= 1.0:
            raise ConfigurationError(f"core_lot must be in (0, 1], got {core_lot}")
        if not float(core_target) > 0:
            raise ConfigurationError("core_target must be positive: a core lot sells at a profit")
        if not 0 <= int(core_minute) < 389:
            raise ConfigurationError(f"core_minute must be in [0, 389), got {core_minute}")
        if not 0.0 <= float(core_band) < 1.0:
            raise ConfigurationError(f"core_band must be in [0, 1), got {core_band}")
        if core_vol_target is not None and not float(core_vol_target) > 0:
            raise ConfigurationError("core_vol_target must be positive")
        if not 0.0 < float(core_vol_min) <= float(core_vol_max):
            raise ConfigurationError("need 0 < core_vol_min <= core_vol_max")
        if float(calm_core) > 0 and self.day_fraction > 0 and self.swing_target is None:
            raise ConfigurationError(
                "a calm core needs swing_target: a resumed day part must not take a core "
                "lot's target for its swing target"
            )
        if dd_budget is not None and not 0.0 < float(dd_budget) < 1.0:
            raise ConfigurationError(f"dd_budget must be in (0, 1), got {dd_budget}")
        if not float(dd_multiplier) > 0:
            raise ConfigurationError(f"dd_multiplier must be positive, got {dd_multiplier}")
        if dd_tail_k is not None and not float(dd_tail_k) > 0:
            raise ConfigurationError(f"dd_tail_k must be positive, got {dd_tail_k}")
        if not 0.0 < float(dd_multiplier_min) <= float(dd_multiplier_max):
            raise ConfigurationError("need 0 < dd_multiplier_min <= dd_multiplier_max")
        if not float(turbulent_grid_scale) >= 0:
            raise ConfigurationError("turbulent_grid_scale must be at least 0")
        if not float(turbulent_step_scale) > 0:
            raise ConfigurationError("turbulent_step_scale must be positive")
        if regime_exit not in REGIME_EXITS:
            raise ConfigurationError(
                f"regime_exit must be one of {REGIME_EXITS}, got {regime_exit!r}"
            )
        if forecast_vol_target is not None and not float(forecast_vol_target) > 0:
            raise ConfigurationError("forecast_vol_target must be positive")
        if not 0.0 < float(forecast_vol_min) <= float(forecast_vol_max):
            raise ConfigurationError("need 0 < forecast_vol_min <= forecast_vol_max")
        if bank_sigma_ratio is not None and not float(bank_sigma_ratio) > 0:
            raise ConfigurationError("bank_sigma_ratio must be positive")
        if bank_z is not None and not float(bank_z) >= 0:
            raise ConfigurationError("bank_z must be at least 0")
        if not 0 <= int(bank_minute) < 390:
            raise ConfigurationError(f"bank_minute must be in [0, 390), got {bank_minute}")
        if buy_floor_k is not None and not float(buy_floor_k) > 0:
            raise ConfigurationError(f"buy_floor_k must be positive, got {buy_floor_k}")
        if not float(bank_min_gain) > 0:
            raise ConfigurationError("bank_min_gain must be positive: nothing is banked at a loss")
        self.dd_budget = None if dd_budget is None else float(dd_budget)
        self.dd_multiplier = float(dd_multiplier)
        self.dd_tail_k = None if dd_tail_k is None else float(dd_tail_k)
        self.dd_multiplier_min = float(dd_multiplier_min)
        self.dd_multiplier_max = float(dd_multiplier_max)
        self.turbulent_grid_scale = float(turbulent_grid_scale)
        self.turbulent_step_scale = float(turbulent_step_scale)
        self.regime_exit = regime_exit
        self.forecast_vol_target = (
            None if forecast_vol_target is None else float(forecast_vol_target)
        )
        self.forecast_vol_min = float(forecast_vol_min)
        self.forecast_vol_max = float(forecast_vol_max)
        self.day_fraction_tilt = float(day_fraction_tilt)
        self.bank_sigma_ratio = None if bank_sigma_ratio is None else float(bank_sigma_ratio)
        self.bank_z = None if bank_z is None else float(bank_z)
        self.bank_minute = int(bank_minute)
        self.bank_min_gain = float(bank_min_gain)
        self.buy_floor_k = None if buy_floor_k is None else float(buy_floor_k)
        self._buy_floor: float | None = None  # the session's lowest grid fill
        self.buy_floor_refusals = 0
        self.calm_core = float(calm_core)
        self.core_lot = float(core_lot)
        self.core_target = float(core_target)
        self.core_minute = int(core_minute)
        self.core_band = float(core_band)
        self.core_vol_target = None if core_vol_target is None else float(core_vol_target)
        self.core_vol_min = float(core_vol_min)
        self.core_vol_max = float(core_vol_max)
        self.core_trim = bool(core_trim)
        # The core: its lots and their shares, the session's weight, a buy
        # decided on the previous bar (_core_due) and one sized but not seen.
        self._core_ids: set[str] = set()
        self._core_shares: dict[str, float] = {}
        self._core_weight = 0.0
        self._core_due = False
        self._core_due_next = False
        self._buying_core = False
        self._core_inflight = 0.0
        self._core_inflight_bars = 0
        self._trim_now = False
        self._trim_left = 0.0
        self._lot_count_prev = 0
        self._core_sold = False  # a lot closed last bar: the core may be short
        self.core_buys = 0
        self.core_trims = 0
        # Session state.
        self._session_sigma: float | None = None  # the session's one-day sigma
        self._session_z = 0.0
        self._session_fraction = self.day_fraction
        self._session_multiplier = self.dd_multiplier
        self._vol_mult = 1.0
        self._bank_session = False
        self._bank_now = False
        self._bank_ids: set[str] = set()
        # The turbulent grid's buy, from the bar it is sized to the walk after.
        self._turb_grid = False
        self._turb_sized = False
        self._turb_walk = False
        # Counters.
        self.turbulent_grid_buys = 0
        self.budget_cuts = 0
        self.budget_refusals = 0
        self.banked_lots = 0
        self.bank_sessions = 0
        self.cushion: float | None = None

    # ------------------------------------------------------------ the session

    def _new_session(self, context: MarketContext) -> None:
        super()._new_session(context)
        own = self._own_sigma()
        sigma = forecast_sigma(self.forecast) if self.forecast is not None else None
        self._session_sigma = sigma or own
        z = 0.0
        if sigma and self.forecast is not None:
            z = float(self.forecast.get("p50", 0.0)) / 100.0 / sigma
        self._session_z = z
        # How much of each new lot is sold day by day.
        self._session_fraction = min(1.0, max(0.0, self.day_fraction - self.day_fraction_tilt * z))
        # How much the budget lets the book hold.
        if self.dd_tail_k is not None:
            if self.forecast is not None and "p05" in self.forecast:
                tail = abs(float(self.forecast["p05"]) / 100.0)
            elif own:
                tail = abs(NORMAL_Z["p05"] * own)
            else:
                tail = 0.0
            mult = self.dd_tail_k / tail if tail > 0 else self.dd_multiplier_max
            self._session_multiplier = min(
                self.dd_multiplier_max, max(self.dd_multiplier_min, mult)
            )
        else:
            self._session_multiplier = self.dd_multiplier
        # Volatility targeting on the forecast's sigma.
        self._vol_mult = 1.0
        if self.forecast_vol_target is not None and self._session_sigma:
            self._vol_mult = min(
                self.forecast_vol_max,
                max(self.forecast_vol_min, self.forecast_vol_target / self._session_sigma),
            )
        # The core's weight this session, volatility-managed on the forecast.
        weight = self.calm_core
        if weight > 0 and self.core_vol_target is not None and self._session_sigma:
            weight *= min(
                self.core_vol_max,
                max(self.core_vol_min, self.core_vol_target / self._session_sigma),
            )
        self._core_weight = min(1.0, weight)
        self._core_due_next = False  # yesterday's last bar decides nothing today
        # Where the grid stops buying this session.
        self._buy_floor = None
        if self.buy_floor_k is not None and self._ref_close:
            if self.forecast is not None and "p05" in self.forecast:
                q05 = float(self.forecast["p05"]) / 100.0
            elif own:
                q05 = NORMAL_Z["p05"] * own
            else:
                q05 = 0.0
            if q05 < 0:
                self._buy_floor = float(self._ref_close) * (1.0 + self.buy_floor_k * q05)
        # Whether to bank winners at bank_minute.
        bank = False
        if self.bank_sigma_ratio is not None and sigma and own:
            bank = sigma >= self.bank_sigma_ratio * own
        if self.bank_z is not None and sigma:
            bank = bank or z <= -self.bank_z
        self._bank_session = bank
        self.bank_sessions += bank

    def record_tick(self, context: MarketContext) -> None:
        # A turbulent grid buy sized on the previous bar is classified on this one.
        self._turb_walk, self._turb_sized = self._turb_sized, False
        super().record_tick(context)
        if self._turb_walk and self._new_lot and self.mode == TURBULENT:
            # Ultimate's capitulation signal charged this lot to the
            # session's reversal allowance; it is a grid lot, so give it back.
            self._reversal._buys = max(0, self._reversal._buys - 1)
        minute = context.time_of_day_flag
        self._bank_now = self._bank_session and minute == self.bank_minute and self._open
        if self.dd_budget is not None and context.peak_equity > 0:
            self.cushion = context.equity - (1.0 - self.dd_budget) * context.peak_equity
        if self.calm_core > 0:
            lots = int(context.open_lot_count)
            self._core_sold = lots < self._lot_count_prev and bool(self._core_ids)
            self._lot_count_prev = lots
            self._core_tick(context, minute)

    def _core_value(self, price: float) -> float:
        return sum(self._core_shares.values()) * price + self._core_inflight

    def _core_tick(self, context: MarketContext, minute: int) -> None:
        """The core's bookkeeping, every bar: a buy is decided here from this
        bar's close and made on the NEXT bar (at its open, by the trigger
        level), so the decision never sees the bar it fills in."""
        if self._core_inflight > 0:
            self._core_inflight_bars += 1
            if self._core_inflight_bars > CORE_INFLIGHT_BARS:
                self._core_inflight = 0.0  # never filled: the shortfall is real again
        calm = self.mode == CALM and self._open and minute >= 0
        # The buy decided on the previous bar of this session.
        self._core_due = self._core_due_next and calm and minute >= self.core_minute
        self._core_due_next = False
        self._trim_now = False
        if not calm or minute >= 388:
            return
        price = float(context.price)
        equity = float(context.equity)
        if price <= 0 or equity <= 0:
            return
        weight_value = self._core_weight * equity
        held = self._core_value(price)
        band = self.core_band * equity
        if minute + 1 >= self.core_minute and self._core_inflight <= 0:
            self._core_due_next = weight_value - held > max(band, price)
        if self.core_trim and minute == self.core_minute and held - weight_value > band:
            self._trim_now = True
            self._trim_left = held - weight_value

    # ------------------------------------------------------------ buying

    def _grid_trigger_level(
        self, context: MarketContext, last_buy_price: float, step: float
    ) -> float:
        self._turb_grid = False
        self._buying_core = False
        if self._core_due and self.mode == CALM and self._open:
            # A core top-up decided on the previous bar: at the market. A
            # level at or above the bar's open fills at the open under the
            # intrabar model, and triggers at the close under the close one.
            level = super()._grid_trigger_level(context, last_buy_price, step)
            if not self._buying_seed:
                self._buying_core = True
                return max(float(context.open), float(context.price)) * (1.0 + 1e-9)
            return level
        level = super()._grid_trigger_level(context, last_buy_price, step)
        if (
            self.mode == TURBULENT
            and self.turbulent_grid_scale > 0
            and self._open
            and not self._buying_seed
        ):
            grid = GatedLocalReferenceSizing._grid_trigger_level(
                self, context, last_buy_price, step * self.turbulent_step_scale
            )
            if grid > NO_BUY_LEVEL and grid > level:
                self._turb_grid = True
                level = grid
        if self._below_buy_floor(context, level):
            self._turb_grid = False
            return NO_BUY_LEVEL
        return level

    def _below_buy_floor(self, context: MarketContext, level: float) -> bool:
        """Whether this grid buy would fill below the session's buy floor: at
        the level, or at the bar's open if it opened below it (the intrabar
        model's fill). Reversal lots and seeds are not grid buys."""
        if self._buy_floor is None or level <= NO_BUY_LEVEL or self._buying_seed:
            return False
        if self.mode != CALM and not self._turb_grid:
            return False  # a capitulation reversal lot
        if min(level, float(context.open)) >= self._buy_floor:
            return False
        self.buy_floor_refusals += 1
        return True

    def next_lot_tag(self) -> str | None:
        return CORE if self._buying_core else super().next_lot_tag()

    def risk_overlay_exempt(self) -> bool:
        if self._turb_grid or self._buying_core:
            return False
        return super().risk_overlay_exempt()

    def _budget_room(self, context: MarketContext) -> float:
        """Dollars a buy may add under the drawdown budget (inf with none)."""
        if self.dd_budget is None or context.peak_equity <= 0:
            return math.inf
        floor = (1.0 - self.dd_budget) * float(context.peak_equity)
        cushion = max(0.0, float(context.equity) - floor)
        exposure = max(0.0, float(context.equity) - float(context.cash))
        return self._session_multiplier * cushion - exposure

    def _core_buy_value(self, context: MarketContext) -> float:
        """One core lot: core_lot of equity, at most the shortfall to the
        session's weight, the drawdown budget's room and the cash."""
        price = float(context.price)
        equity = float(context.equity)
        short = self._core_weight * equity - self._core_value(price)
        value = min(self.core_lot * equity, short, float(context.cash) * 0.999)
        room = self._budget_room(context)
        if value > room:
            if room <= 0:
                self.budget_refusals += 1
                return 0.0
            self.budget_cuts += 1
            value = room
        if value <= 0:
            return 0.0
        if self.whole_shares:
            shares = math.floor(value / price + 1e-9)
            if shares < 1:
                self.whole_share_refusals += 1
                return 0.0
            value = shares * price * (1 + SHARE_SLACK)
        self.core_buys += 1
        self._core_inflight = value
        self._core_inflight_bars = 0
        self._core_due_next = False  # the next bar's decision did not see this buy
        self._sized_buy = True  # classified on the next bar's walk
        return value

    def calculate_trade_value(self, context: MarketContext) -> float:
        if self._buying_core:
            return self._core_buy_value(context)
        if self._turb_grid:
            value = GatedLocalReferenceSizing.calculate_trade_value(self, context)
            value *= self.turbulent_grid_scale * self._size_mult
        else:
            value = super().calculate_trade_value(context)
        if value <= 0:
            return 0.0
        seed = self._buying_seed
        if not seed:
            if self.mode == CALM or self._turb_grid:
                value *= self._vol_mult
            room = self._budget_room(context)
            if value > room:
                if room <= 0:
                    self.budget_refusals += 1
                    return 0.0
                self.budget_cuts += 1
                value = room
        if self.whole_shares:
            price = float(context.price)
            shares = math.floor(value / price + 1e-9)
            if shares < 1:
                self.whole_share_refusals += 1
                return 0.0
            value = shares * price * (1 + SHARE_SLACK)
        if self._turb_grid:
            self._turb_sized = True
            self._sized_buy = True
            self.turbulent_grid_buys += 1
        return value

    # ------------------------------------------------------------ lots

    def wants_lot_retargeting(self) -> bool:
        return (
            self._bank_now
            or self._turb_walk
            or self._trim_now
            or self._core_sold
            or (self._core_inflight > 0 and self._new_lot)
            or super().wants_lot_retargeting()
        )

    def _core_target(self, lot, context: MarketContext) -> float | None:
        """A core lot's target: core_target, or the market while the core is
        over its weight and this lot is up harvest_min_gain (the trim)."""
        oid = lot.order_id
        if oid not in self._known_ids:
            self._known_ids.add(oid)
            self._core_ids.add(oid)
            self._core_shares[oid] = float(lot.shares)
            self._core_inflight = 0.0
            return self.core_target
        self._core_shares[oid] = float(lot.shares)
        if self._trim_now and self._trim_left > 0:
            value = float(lot.shares) * float(context.price)
            gain = float(context.price) * (1 - 1e-9) / float(lot.buy_price) - 1.0
            if (
                self.harvest_min_gain <= gain < float(lot.profit_target)
                and self._trim_left >= 0.5 * value
            ):
                self._trim_left -= value
                self.core_trims += 1
                return gain
        return None

    def adjust_profit_target(self, lot, context: MarketContext) -> float | None:
        oid = lot.order_id
        if oid in self._core_ids or (
            oid not in self._known_ids and getattr(lot, "entry_tag", None) == CORE
        ):
            return self._core_target(lot, context)
        known = oid in self._known_ids
        if self._bank_now and known and oid not in self._reversal_ids and oid not in self._seed_ids:
            gain = float(context.price) * (1 - 1e-9) / float(lot.buy_price) - 1.0
            if self.bank_min_gain <= gain < float(lot.profit_target):
                self._bank_ids.add(oid)
                return gain
        if known:
            return super().adjust_profit_target(lot, context)
        # A lot first seen now: split at this session's fraction, and a
        # turbulent grid lot classed as the calm-kind lot it is.
        saved_fraction, saved_mode = self.day_fraction, self._mode_prev
        self.day_fraction = self._session_fraction
        if self._turb_walk:
            self._mode_prev = CALM
        try:
            return super().adjust_profit_target(lot, context)
        finally:
            self.day_fraction, self._mode_prev = saved_fraction, saved_mode

    def lots_to_retarget(self, open_lots, context: MarketContext):
        """Forecast Harvest's lots and the core's; every lot on a bar that
        banks or trims."""
        if self._bank_now or self._trim_now:
            return open_lots
        asked = super().lots_to_retarget(open_lots, context)
        if asked is open_lots or not self._core_ids:
            return asked
        ids = {lot.order_id for lot in asked} | self._core_ids
        return [lot for lot in open_lots if lot.order_id in ids]

    def harvest_quantity(self, lot, context: MarketContext) -> float:
        oid = lot.order_id
        if oid in self._bank_ids:
            # Banked whole: its day part (if still open) goes with it.
            self._bank_ids.discard(oid)
            self._day_parts.pop(oid, None)
            self._split_pending.discard(oid)
            self.banked_lots += 1
            return float(lot.shares)
        return super().harvest_quantity(lot, context)

    def retain_lots(self, open_order_ids) -> None:
        super().retain_lots(open_order_ids)
        keep = set(open_order_ids)
        self._bank_ids &= keep
        self._core_ids &= keep
        for oid in [k for k in self._core_shares if k not in keep]:
            self._core_shares.pop(oid, None)

    def resume(self, open_lots) -> None:
        lots = list(open_lots)
        super().resume(lots)
        for lot in lots:
            if getattr(lot, "entry_tag", None) == CORE:
                oid = lot.order_id
                self._core_ids.add(oid)
                self._core_shares[oid] = float(lot.shares)
                self._reversal_ids.discard(oid)
                self._day_parts.pop(oid, None)
                self._swing.pop(oid, None)

    def lots_to_liquidate(self, open_lots, context: MarketContext) -> list:
        lots = super().lots_to_liquidate(open_lots, context)
        if self.regime_exit == "all" or not lots:
            return lots
        if self.regime_exit == "none":
            # Only a reversal lot the flip back to calm releases
            # (liquidate_reversal_on_calm); calm lots ride.
            return [lot for lot in lots if lot.order_id in self._reversal_ids]
        price = float(context.price)
        return [
            lot
            for lot in lots
            if lot.order_id in self._reversal_ids
            or price >= float(lot.buy_price) * (1.0 + self.harvest_min_gain)
        ]

    def diagnostics(self) -> dict:
        out = super().diagnostics()
        out.update(
            dd_budget=self.dd_budget,
            dd_cushion=self.cushion,
            dd_multiplier_session=self._session_multiplier,
            budget_cuts=self.budget_cuts,
            budget_refusals=self.budget_refusals,
            turbulent_grid_buys=self.turbulent_grid_buys,
            regime_exit=self.regime_exit,
            forecast_vol_multiplier=self._vol_mult,
            session_day_fraction=self._session_fraction,
            bank_session=self._bank_session,
            banked_lots=self.banked_lots,
            core_weight=self._core_weight,
            core_lots=len(self._core_ids),
            core_shares=sum(self._core_shares.values()),
            core_buys=self.core_buys,
            core_trims=self.core_trims,
            buy_floor=self._buy_floor,
            buy_floor_refusals=self.buy_floor_refusals,
        )
        return out


def _signature() -> inspect.Signature:
    """The run form reads parameters through inspect.signature and skips a
    **kwargs catch-all: Forecast Harvest's parameters plus this class's own."""
    own = [
        p
        for p in inspect.signature(DailyHarvestDrawdownSizing.__init__).parameters.values()
        if p.kind is inspect.Parameter.KEYWORD_ONLY
    ]
    parent = list(inspect.signature(ForecastHarvestSizing.__init__).parameters.values())
    names = {p.name for p in own}
    kept = [p for p in parent if p.name not in names]
    return inspect.Signature(
        [kept[0]] + [p.replace(kind=inspect.Parameter.KEYWORD_ONLY) for p in kept[1:]] + own
    )


DailyHarvestDrawdownSizing.__init__.__signature__ = _signature()  # type: ignore[attr-defined]
DailyHarvestDrawdownSizing.__init__.__annotations__ = {
    **{k: v for k, v in ForecastHarvestSizing.__init__.__annotations__.items() if k != "return"},
    **DailyHarvestDrawdownSizing.__init__.__annotations__,
}

__all__ = ["CORE", "REGIME_EXITS", "DailyHarvestDrawdownSizing"]
