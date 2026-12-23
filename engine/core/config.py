"""
Backtest/live configuration containers. Task 6.1 (A4 follow-through,
documentation completeness).

Originally built narrower, to unblock src/live_execution.py pushed
directly to main mid-session; extended here to the canonical schema
architecture_overview.md / implementation_task_specs.md Task 6.1
requires (strategy, backtest, grid, costs, risk, search, execution,
output, live). Every field maps to a real, already-implemented
capability in this codebase -- none were added just because the
schema names a category; where no backing implementation exists
(e.g. a drawdown-based risk limit -- RiskManager, Task 3.1, has none),
no field was added for it, per this task's own "do not document
parameters that haven't been implemented yet."

BacktestConfig.validate() delegates to src/validation.py's helpers
(Task 4.9) rather than re-implementing range/cross-field checks.

from_yaml() deserializes through from_dict() -- the same path
programmatic construction uses -- rather than a second, parallel
YAML-only schema, per this task's explicit instruction.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

from engine.core.exceptions import ConfigurationError
from engine.core.validation import (
    validate_grid_steps,
    validate_non_negative,
    validate_one_of,
    validate_positive,
    validate_positive_int,
    validate_profit_targets,
    validate_unit_interval,
)
from engine.core.venue_sessions import REGULAR, SESSIONS, check_sessions

# TYPE-ONLY, AND THE IMPORTS INSIDE build() BELOW ARE DELIBERATE.
#
# This module is the bottom of the dependency stack -- engine/core is what
# every other package imports. It used to import engine.execution.cost_models
# and engine.trading.risk_manager at module scope, which made `core` depend
# on `analysis` and `trading`, which depend on `core`: a cycle that put
# 10 of src/'s 12 subpackages into ONE strongly-connected component and
# made none of them separable (or readable) on their own.
#
# `from __future__ import annotations` makes every annotation a string at
# runtime, so the type names below cost nothing outside a type checker.
# The two build() methods import their concrete classes when called.
#
# WHAT THIS DOES AND DOES NOT FIX. The IMPORT-time cycle is gone, which
# is what makes core analysable, testable and openable on its own. A
# RUNTIME dependency remains: calling build() still reaches into those
# packages. Removing that too means moving the factories to the packages
# that own what they construct (cost_model_from_config in analysis,
# risk_manager_from_config in trading) and updating 28 call sites across
# 17 files, most of them tools/ probes whose command lines are named in
# ~130 places across README.md, plan.md and docs/. That is a worthwhile
# follow-up, not a prerequisite, and it is separated on purpose.
if TYPE_CHECKING:
    from engine.execution.cost_models import TransactionCostModel
    from engine.trading.risk_manager import RiskManager


# execution.intrabar_fill -- see ExecutionConfig.
INTRABAR_FILL_MODES: tuple[str, ...] = ("level", "open_or_level", "causal")


@dataclass(frozen=True)
class StrategyConfig:
    """Which sizing strategy to run and how to construct it.

    strategy_id is an opaque string label HERE -- this dataclass stores
    it without resolving it, so config parsing does not depend on every
    strategy class being importable. Callers resolve it through
    src/strategy_registry.resolve_strategy, which is the single mapping.

    This docstring previously said no registry existed and told the
    caller to map it themselves. That stopped being true when
    strategy_registry.py was added -- whose own docstring names this
    comment and docs/Run_Instructions as the two hand-maintained copies it
    replaced. Opaque-at-parse-time and no-registry-anywhere are
    different claims, and only the first one was ever the design.

    strategy_params are the constructor kwargs for that class.
    """

    strategy_id: str
    strategy_params: dict = field(default_factory=dict)


@dataclass(frozen=True)
class BacktestSection:
    """Instrument and capital settings for a run."""

    symbol: str = "TQQQ"
    initial_cash: float = 100_000.0
    # Metadata/provenance only -- not yet wired to actively filter or
    # load historical_data (OptimizationController takes an
    # already-loaded DataFrame; no date-range/data-loading step exists
    # in this codebase to wire these into). Kept as optional, documented
    # placeholders for "date/time range, data settings" rather than
    # omitted, since they're genuinely useful record-keeping even
    # unwired -- but not claimed to do more than that.
    start_date: str | None = None
    end_date: str | None = None
    data_path: str | None = None


@dataclass(frozen=True)
class GridConfig:
    """The grid search space: drop thresholds and profit targets.

    Held as tuples rather than lists so the config stays immutable and
    hashable, which matters for the artifact hashing in Task 6.3.
    """

    steps: tuple
    profit_targets: tuple


@dataclass(frozen=True)
class CostConfig:
    """Maps to src/cost_models.py (Task 2.2). model_type="zero"
    (default) builds ZeroCostModel(); "slippage_commission" builds
    SlippageCommissionModel from commission_per_trade/slippage_bps;
    "dynamic_slippage" builds DynamicSlippageModel from
    base_bps/vol_multiplier/commission_per_trade.

    base_bps and vol_multiplier default to 0.0/1.0 -- DynamicSlippageModel's
    own no-op defaults -- so they only need setting when model_type is
    actually "dynamic_slippage"; every existing "zero"/"slippage_commission"
    config round-trips unchanged with these fields simply unused.
    """

    model_type: str = "zero"
    commission_per_trade: float = 0.0
    slippage_bps: float = 0.0
    base_bps: float = 0.0
    vol_multiplier: float = 1.0

    def build(self) -> TransactionCostModel:
        """Construct the real TransactionCostModel this config describes.

        Config carries data; this turns it into behavior. Raises
        ConfigurationError for an unrecognized model_type rather than
        silently falling back to zero cost, which would understate
        every subsequent result.

        Imported here rather than at module scope -- see the note beside
        this module's TYPE_CHECKING block.
        """
        from engine.execution.cost_models import (
            DynamicSlippageModel,
            SlippageCommissionModel,
            ZeroCostModel,
        )

        if self.model_type == "zero":
            return ZeroCostModel()
        if self.model_type == "slippage_commission":
            return SlippageCommissionModel(
                commission_per_trade=self.commission_per_trade, slippage_bps=self.slippage_bps
            )
        if self.model_type == "dynamic_slippage":
            return DynamicSlippageModel(
                base_bps=self.base_bps,
                vol_multiplier=self.vol_multiplier,
                commission_per_trade=self.commission_per_trade,
            )
        raise ConfigurationError(
            "costs.model_type must be 'zero', 'slippage_commission', or 'dynamic_slippage', "
            f"got {self.model_type!r}"
        )


@dataclass(frozen=True)
class RiskConfig:
    """Maps to src/risk_manager.py (Task 3.1), plus the
    dd_exposure_start/full/floor_pct drawdown-conditioned exposure
    throttle. Deliberately still omits halt_new_buys_if_drawdown_exceeds
    (the live-only CircuitBreaker threshold) -- that remains
    programmatic-only, unrelated to this config-driven throttle, which
    runs identically in both live and backtest."""

    max_concurrent_lots: int | None = None
    max_total_exposure: float | None = None
    dd_exposure_start: float | None = None
    dd_exposure_full: float = 0.60
    dd_exposure_floor_pct: float = 0.0
    # The nightly risk report's overlay (docs/daily_risk_report_plan.md);
    # None: this deployment takes no reports.
    overlay: RiskOverlayConfig | None = None

    def build(self) -> RiskManager:
        """Construct the real RiskManager this config describes.

        Both static limits default to None (unlimited), and
        dd_exposure_start defaults to None (no-op throttle), so an
        omitted risk section yields an unconstrained manager rather than
        an error.

        Imported here rather than at module scope -- see the note beside
        this module's TYPE_CHECKING block.
        """
        from engine.trading.risk_manager import RiskManager

        return RiskManager(
            max_concurrent_lots=self.max_concurrent_lots,
            max_total_exposure_pct=self.max_total_exposure,
            dd_exposure_start=self.dd_exposure_start,
            dd_exposure_full=self.dd_exposure_full,
            dd_exposure_floor_pct=self.dd_exposure_floor_pct,
        )


OVERLAY_MODES = ("advisory", "enforce")
OVERLAY_SOURCES = ("reports", "proxy", "synthetic", "schedule")
OVERLAY_HORIZONS = ("next_month", "next_quarter", "max")
OVERLAY_RESETS = ("monday", "five_sessions")
OVERLAY_SUPERSEDABLE = ("governor", "event_boosts")
OVERLAY_EXEMPTIONS = ("reversal",)


@dataclass(frozen=True)
class OverlaySpacingConfig:
    """risk.overlay.spacing -- lever B: the grid step widened on a day the
    report expects a large move, step x (move / baseline) ^ exponent, at
    most max_multiplier, never narrower than live.step."""

    enabled: bool = True
    exponent: float = 1.0
    max_multiplier: float = 4.0
    target_follows: bool = False

    def to_dict(self) -> dict:
        return {
            "enabled": self.enabled,
            "exponent": self.exponent,
            "max_multiplier": self.max_multiplier,
            "target_follows": self.target_follows,
        }


@dataclass(frozen=True)
class OverlayWeeklyConfig:
    """risk.overlay.weekly -- lever G: an exposure ceiling held for the
    week from the report's 21- (and 63-) session tail risk."""

    enabled: bool = True
    horizon: str = "next_month"
    slope: float = 0.5
    reset: str = "monday"
    max_age_days: int = 7

    def to_dict(self) -> dict:
        return {
            "enabled": self.enabled,
            "horizon": self.horizon,
            "slope": self.slope,
            "reset": self.reset,
            "max_age_days": self.max_age_days,
        }


@dataclass(frozen=True)
class RiskOverlayConfig:
    """risk.overlay: whether, and how, the nightly risk report sets a
    session's risk (docs/daily_risk_report_plan.md, "Config").

    `advisory` (the default) builds the overlay exactly as `enforce` would,
    reports, archives and shadows it, and trades the YAML. `enforce` trades
    it. A report can only take risk away from what this file trades
    (engine/core/risk_overlay.py); the two exceptions -- `supersedes`
    naming the governor, `spacing.target_follows` -- are this file's own.
    Real money stays advisory until its paper gate passes: validate()
    refuses `enforce` on a live, real-money config.
    """

    mode: str = "advisory"
    mapping: str = "v1"
    source: str = "reports"
    path: str | None = None
    exposure_floor: float = 0.10
    exempt: tuple = OVERLAY_EXEMPTIONS
    blackout_minutes: float = 0.0
    supersedes: tuple = OVERLAY_SUPERSEDABLE
    daily: bool = True
    spacing: OverlaySpacingConfig = field(default_factory=OverlaySpacingConfig)
    weekly: OverlayWeeklyConfig = field(default_factory=OverlayWeeklyConfig)

    def to_dict(self) -> dict:
        return {
            "mode": self.mode,
            "mapping": self.mapping,
            "source": self.source,
            "path": self.path,
            "exposure_floor": self.exposure_floor,
            "exempt": list(self.exempt),
            "blackout_minutes": self.blackout_minutes,
            "supersedes": list(self.supersedes),
            "daily": self.daily,
            "spacing": self.spacing.to_dict(),
            "weekly": self.weekly.to_dict(),
        }

    def check(self, *, live: bool, paper: bool) -> None:
        """Raise ConfigurationError for a setting that cannot be traded as
        written. `live`: this config runs a deployment; `paper`: on paper."""
        where = "risk.overlay"
        validate_one_of(self.mode, OVERLAY_MODES, f"{where}.mode")
        if not isinstance(self.mapping, str) or not self.mapping:
            raise ConfigurationError(f"{where}.mapping must name a mapping, got {self.mapping!r}")
        validate_one_of(self.source, OVERLAY_SOURCES, f"{where}.source")
        if live and self.source != "reports":
            raise ConfigurationError(
                f"{where}.source must be reports in a live config: proxy, synthetic and schedule "
                "are backtest sources"
            )
        if live and self.path is not None:
            raise ConfigurationError(
                f"{where}.path is a backtest setting; a trader reads its own risk_reports/"
            )
        # A backtest of `reports` with no path has no reports: every session
        # NEUTRAL (a deployment's config as tools/track_live.py shadows it).
        if not live and self.source in ("proxy", "synthetic", "schedule") and not self.path:
            raise ConfigurationError(f"{where}.source {self.source} needs {where}.path")
        if not 0.0 < float(self.exposure_floor) <= 1.0:
            raise ConfigurationError(
                f"{where}.exposure_floor must be in (0, 1], got {self.exposure_floor}"
            )
        for name, values, known in (
            ("exempt", self.exempt, OVERLAY_EXEMPTIONS),
            ("supersedes", self.supersedes, OVERLAY_SUPERSEDABLE),
        ):
            unknown = set(values) - set(known)
            if unknown:
                raise ConfigurationError(
                    f"{where}.{name} names unknown {sorted(unknown)}; known: {list(known)}"
                )
        validate_non_negative(self.blackout_minutes, f"{where}.blackout_minutes")
        for name, value in (
            ("daily", self.daily),
            ("spacing.enabled", self.spacing.enabled),
            ("spacing.target_follows", self.spacing.target_follows),
            ("weekly.enabled", self.weekly.enabled),
        ):
            if not isinstance(value, bool):
                raise ConfigurationError(f"{where}.{name} must be true or false, got {value!r}")
        validate_positive(self.spacing.exponent, f"{where}.spacing.exponent")
        if float(self.spacing.max_multiplier) < 1.0:
            raise ConfigurationError(
                f"{where}.spacing.max_multiplier must be at least 1 (the step never narrows), "
                f"got {self.spacing.max_multiplier}"
            )
        validate_one_of(self.weekly.horizon, OVERLAY_HORIZONS, f"{where}.weekly.horizon")
        validate_positive(self.weekly.slope, f"{where}.weekly.slope")
        validate_one_of(self.weekly.reset, OVERLAY_RESETS, f"{where}.weekly.reset")
        validate_positive_int(self.weekly.max_age_days, f"{where}.weekly.max_age_days")
        if live and not paper and self.mode == "enforce":
            raise ConfigurationError(
                f"{where}.mode is enforce on a real-money deployment. Real money runs a report "
                "advisory until a lever passes its paper gate and the owner decides "
                "(docs/daily_risk_report_plan.md, Gates and Phase 4): keep mode: advisory."
            )


_OVERLAY_KEYS = tuple(RiskOverlayConfig().to_dict())
_SPACING_KEYS = tuple(OverlaySpacingConfig().to_dict())
_WEEKLY_KEYS = tuple(OverlayWeeklyConfig().to_dict())


def _parse_overlay(data) -> RiskOverlayConfig | None:
    """risk.overlay: unknown settings refused, values kept as given for
    check() to name (a "false" read as true is the mistake to avoid)."""
    if data is None:
        return None
    if not isinstance(data, dict):
        raise ConfigurationError(f"risk.overlay must be a mapping, got {data!r}")

    def known(section: dict, keys: tuple, where: str) -> dict:
        if not isinstance(section, dict):
            raise ConfigurationError(f"{where} must be a mapping, got {section!r}")
        unknown = set(section) - set(keys)
        if unknown:
            raise ConfigurationError(
                f"{where} has no setting(s) {sorted(unknown)}; known: {list(keys)}"
            )
        return section

    data = known(data, _OVERLAY_KEYS, "risk.overlay")
    spacing = OverlaySpacingConfig(
        **known(data.get("spacing") or {}, _SPACING_KEYS, "risk.overlay.spacing")
    )
    weekly = OverlayWeeklyConfig(
        **known(data.get("weekly") or {}, _WEEKLY_KEYS, "risk.overlay.weekly")
    )
    rest = {key: value for key, value in data.items() if key not in ("spacing", "weekly")}
    for name in ("exempt", "supersedes"):
        if name in rest:
            rest[name] = _as_string_tuple(rest[name], f"risk.overlay.{name}")
    return RiskOverlayConfig(**rest, spacing=spacing, weekly=weekly)


@dataclass(frozen=True)
class SearchConfig:
    """Maps to run_sweep's search_strategy/rank_by/search_direction/
    search_seed (Task 5.3)."""

    strategy: str = "grid"
    rank_by: str = "Capital Velocity Index"
    direction: str = "maximize"
    seed: int | None = None


@dataclass(frozen=True)
class ExecutionConfig:
    """on_flat_reentry maps to run_sweep (Task 3.3). intrabar_priority
    maps to run_sweep and validate_finalists_intraday: which phase goes
    first on a bar that touched both a target and the trigger.

    fill_model selects how a bar produces fills: "close" (the
    original behavior -- a level must be reached by the bar's CLOSE)
    or "intrabar" (default here; a level TOUCHED during the bar fills,
    at that level, modelling the resting limit orders a grid strategy
    actually uses). See research/optimization/simulation.py for the
    measured difference -- roughly 1.85x more fills on both sides on
    this repo's own minute data.

    This default is independent of run_sweep()'s own "close" default
    parameter (research/optimization/optimization_controller.py) and of
    tests/fixtures/regression_baseline.py's pinned config, which calls
    run_sweep directly and never passes through this dataclass -- so
    changing it here does not move the pinned baseline."""

    on_flat_reentry: str = "stale_reference"
    intrabar_priority: str = "sell_first"
    fill_model: str = "intrabar"
    # Task 7.15's no-loss guard, made switchable rather than absolute.
    # TRUE (default) preserves today's behavior exactly: a sell whose
    # net proceeds would not cover the lot's allocated cost basis is
    # rejected. FALSE permits it.
    #
    # The guard is not arbitrary caution -- it encodes a real retail
    # edge. An institution is periodically FORCED to liquidate
    # (redemptions, mandates, risk limits); a retail book is not, so
    # declining to realize a loss is a structural advantage genuinely
    # available here. The cost is that lots accumulate through a decline
    # and ride it fully marked to market, which is why max drawdown
    # saturates near 80% on this dataset.
    #
    # NOTE this flag alone does not sell losers. Sells are only ever
    # ATTEMPTED on lots whose profit target has been touched, so
    # disabling the guard permits marginally-unprofitable target sells
    # (the cost-floor case) -- it does not create a capitulation exit.
    # See max_lot_age_days for that.
    enforce_no_loss: bool = True
    # Permits a strategy to close a lot for a reason unrelated to price
    # -- a regime flip, a shutdown -- realising a loss if the lot is
    # underwater. See src/no_loss_guard.SellReason.
    #
    # HALF of a two-part gate, and deliberately useless alone: a loss can
    # only be realised when this is True AND the strategy implements
    # lots_to_liquidate. Neither condition on its own changes anything,
    # so switching this on cannot by itself alter a single result.
    #
    # Defaults False, which reproduces every recorded result exactly.
    allow_signal_exit: bool = False
    # Sessions between a sale and its proceeds becoming spendable.
    #
    # 0 (default) is instant redeployment, which is what every recorded
    # result in this project was produced with. 1 is T+1, which is what
    # a CASH account actually imposes -- and the target deployment is
    # one: a Fidelity Traditional IRA, where buying with unsettled
    # proceeds is a good-faith violation.
    #
    # This does not model the violation RULE, it models the CASH. A
    # strategy that cannot fund a buy simply does not make it, which is
    # the conservative direction and the one that reveals how much of a
    # result depended on money that would not have been there.
    settlement_days: int = 0
    # Annual yield (as a fraction -- 0.033 is 3.3%, not 33%) on cash NOT
    # tied up in an open lot. Every dollar this strategy has not put to
    # work sits in a brokerage's default cash sweep, which is a real
    # money-market fund and not a non-earning parking spot -- Fidelity's
    # own default (and the target deployment's, alongside the IRA note
    # above) is SPAXX. Compounded DAILY on
    # OptimizationController._simulate_single's BacktestState.cash,
    # unsettled included: a real sweep account earns yield on money
    # sitting there regardless of settlement status -- settlement_days
    # restricts what can be SPENT, not what earns yield.
    #
    # None (default) is SMART, not a fixed rate: a backtest run over
    # 2015-2020 should not price idle cash at TODAY's yield any more
    # than it prices TQQQ at today's price. OptimizationController looks
    # up the real historical rate for each day of the run instead --
    # research/optimization/money_market_yield.py, an EFFR-from-FRED
    # proxy for SPAXX (which publishes no fetchable yield history of its
    # own), haircut by SPAXX's expense ratio and floored at a realistic
    # minimum for the near-zero-rate stretches (2009-2015, 2020-2021)
    # where that haircut alone would go negative -- see that module's
    # docstring for the reasoning and the calibration check.
    #
    # A plain float still means exactly what it always did: a FIXED
    # override, for whoever wants one rate for the whole run instead of
    # history. 0.0 disables accrual entirely (no interest at all -- the
    # pre-existing behavior, and what run_sweep()'s own default
    # parameter still is, so this default does not move
    # tests/fixtures/regression_baseline.py, which calls run_sweep
    # directly and never passes through this dataclass).
    cash_yield_pct: float | None = None
    # Where an intrabar fill is BOOKED when the bar opened through the
    # order. Only meaningful with fill_model="intrabar".
    #
    # "level" (default) books every fill at the order price. Unchanged, so
    # every recorded intrabar result reproduces -- but that includes bars
    # that traded ENTIRELY below a buy level, where the booked price never
    # printed (measured: 125 of 183 of the champion's intrabar buys on a
    # synthetic two-session test were booked above their bar's high).
    #
    # "open_or_level" books such a fill at the bar's open, which is where a
    # resting limit order would actually have filled: buys at
    # min(level, open), profit-target sells at max(target, open). Every
    # booked price is then one the bar traded.
    #
    # "causal" books like "open_or_level" AND tells the strategy (via
    # SizingStrategy.use_prior_bar_trigger) to compute its trigger level
    # from bars BEFORE the current one. The champion's rolling high is
    # updated with bar t's close in record_tick, before the engine asks
    # for bar t's level and compares it with bar t's low -- so a bar that
    # dips and then closes at a new high can "trigger" a buy no resting
    # order would have filled. level -> open_or_level -> causal isolates
    # the booking effect, then the lookahead effect.
    intrabar_fill: str = "level"


@dataclass(frozen=True)
class CashInstrumentConfig:
    """A second instrument that holds the book's idle cash: a T-bill ETF
    such as SGOV or BIL. The first slice of engine/roadmap.md item 1.

    At each session's first bar the book invests its spendable cash above
    `reserve_pct` of equity in `symbol`. A buy that cash cannot cover sells
    the instrument's oldest lots first, and each of those sales goes through
    the no-loss guard (engine/trading/cash_instrument.py). Proceeds settle
    like any sale (execution.settlement_days), so under T+1 the instrument
    cannot pay for a same-day buy and only the reserve can.

    The strategy never sees the instrument. Its value counts as cash in the
    context a strategy sizes from, so every strategy's sizing and its
    `equity - cash` exposure arithmetic are unchanged.

    Live, it trades only on an Alpaca paper deployment in the regular session
    (validate() refuses any other live config that names one).
    Absent (None on BacktestConfig) means off, and a config without the
    section serialises, hashes and simulates exactly as before.
    """

    symbol: str
    # Fraction of equity kept as plain cash for buys, never invested.
    reserve_pct: float = 0.02
    # No order in the instrument below this value: a sweep or funding sale
    # smaller than it is not made.
    min_trade_value: float = 100.0
    # Each side's cost in basis points of the price (a T-bill ETF trades at
    # about a one-cent spread on $100).
    slippage_bps: float = 1.0
    # Whole shares only, for a broker that cannot trade fractions.
    whole_shares: bool = False

    def to_dict(self) -> dict:
        return {
            "symbol": self.symbol,
            "reserve_pct": self.reserve_pct,
            "min_trade_value": self.min_trade_value,
            "slippage_bps": self.slippage_bps,
            "whole_shares": self.whole_shares,
        }

    def build_cost_model(self) -> TransactionCostModel:
        """The instrument's own costs: slippage only, no commission. Kept
        apart from costs.* because the traded fund's model (a volatility-
        scaled one, say) describes a leveraged fund, not a T-bill ETF."""
        from engine.execution.cost_models import SlippageCommissionModel

        return SlippageCommissionModel(commission_per_trade=0.0, slippage_bps=self.slippage_bps)


def _parse_cash_instrument(data) -> CashInstrumentConfig | None:
    """The cash_instrument section, or None when it is absent. Unknown
    settings are refused; values are kept as given for validate() to name."""
    if data is None:
        return None
    if not isinstance(data, dict):
        raise ConfigurationError(f"cash_instrument must be a mapping, got {data!r}")
    known = ("symbol", "reserve_pct", "min_trade_value", "slippage_bps", "whole_shares")
    unknown = set(data) - set(known)
    if unknown:
        raise ConfigurationError(
            f"cash_instrument has no setting(s) {sorted(unknown)}; known: {list(known)}"
        )
    if "symbol" not in data:
        raise ConfigurationError("cash_instrument needs a symbol (a T-bill ETF such as SGOV)")
    symbol = data["symbol"]
    return CashInstrumentConfig(
        symbol=symbol.strip().upper() if isinstance(symbol, str) else symbol,
        **{k: data[k] for k in known[1:] if k in data},
    )


@dataclass(frozen=True)
class OutputConfig:
    """What a sweep returns. return_full_results=True additionally
    yields per-combination trade blotters and equity curves."""

    return_full_results: bool = False


def expand_strategy_params(strategy_params: dict) -> list[dict]:
    """Turn list-valued strategy params into a grid of concrete kwargs.

    `{"a": [1, 2], "b": 3}` becomes `[{"a": 1, "b": 3}, {"a": 2, "b": 3}]`,
    mirroring how grid.steps/grid.profit_targets already sweep. Without
    this the sweep could only ever see ONE strategy parameter set --
    strategy_params was passed through as a single-element list -- so
    every tunable a strategy exposed was reachable from the Python API
    but not from a config file, which is where sweeps are actually
    defined.

    A list is ALWAYS a sweep axis here, never a literal value. That is a
    real constraint: a strategy taking a genuine list argument cannot
    express it in YAML. No current strategy does, and the alternative
    (a sentinel wrapper key) would add ceremony to every ordinary config
    to serve a case that does not exist yet.

    COMPONENTS. A value shaped `{id: <name>, params: {...}}` -- one half
    of a composed strategy, say (research/composition/) -- is a component:
    the lists inside its params are swept too, and a LIST of components
    sweeps over them. Each becomes one axis of concrete `{id, params}`
    values, so `buy: [A, B]` x `sell: {id: C, params: {x: [1, 2]}}` is the
    four buy x sell cells. Nothing here knows what a component means.

    Scalars pass through untouched, so existing configs produce exactly
    one combination and are bit-identical to before.
    """
    if not strategy_params:
        return [{}]

    strategy_params = {
        key: (expand_component(value, key) if _is_component_axis(value) else value)
        for key, value in strategy_params.items()
    }
    swept = {k: v for k, v in strategy_params.items() if isinstance(v, list)}
    if not swept:
        return [dict(strategy_params)]

    for key, values in swept.items():
        if not values:
            raise ConfigurationError(
                f"strategy_params[{key!r}] is an empty list -- it would produce zero "
                "combinations and silently sweep nothing."
            )

    fixed = {k: v for k, v in strategy_params.items() if not isinstance(v, list)}
    keys = list(swept)
    combinations = []
    for values in itertools.product(*(swept[k] for k in keys)):
        combo = dict(fixed)
        combo.update(dict(zip(keys, values, strict=True)))
        combinations.append(combo)
    return combinations


def _is_component(value) -> bool:
    return (
        isinstance(value, dict)
        and isinstance(value.get("id"), str)
        and set(value) <= {"id", "params"}
        and isinstance(value.get("params", {}), dict)
    )


def _is_component_axis(value) -> bool:
    if _is_component(value):
        return True
    return isinstance(value, list) and bool(value) and all(_is_component(v) for v in value)


def expand_component(value, key: str = "component") -> list[dict]:
    """A component, or a list of them, as every concrete `{id, params}` it
    sweeps (see expand_strategy_params). Always a list, so the caller's
    product treats it as one axis even when it holds a single value."""
    out: list[dict] = []
    for component in value if isinstance(value, list) else [value]:
        params = dict(component.get("params") or {})
        for name, values in params.items():
            if isinstance(values, list) and not values:
                raise ConfigurationError(
                    f"strategy_params[{key!r}] {component['id']}.{name} is an empty list -- it "
                    "would produce zero combinations and silently sweep nothing."
                )
        for concrete in expand_strategy_params(params):
            out.append({"id": component["id"], "params": concrete})
    return out


def _as_account_tuple(value) -> tuple:
    """Coerce an allowed_accounts value to a tuple of strings.

    A bare string is REJECTED rather than coerced: tuple("Z12345678")
    yields nine single-character entries, and an allowlist that silently
    became nine one-character accounts would still be non-empty, still
    pass every emptiness check, and match nothing -- or, worse, match
    something. That is precisely the quiet misconfiguration an allowlist
    exists to prevent, so it fails loudly instead.
    """
    if isinstance(value, str):
        raise ConfigurationError(
            "live.fidelity.allowed_accounts must be a LIST of account "
            f"numbers, not a bare string (got {value!r}). A string would be "
            "read as one entry per character."
        )
    try:
        return tuple(str(item) for item in value)
    except TypeError as exc:
        raise ConfigurationError(
            f"live.fidelity.allowed_accounts must be a list, got {type(value).__name__}"
        ) from exc


def _as_string_tuple(value, name: str) -> tuple:
    """A list of strings as a tuple, refusing a bare string for the
    reason _as_account_tuple gives: "TQQQ" would otherwise become four
    one-letter entries."""
    if isinstance(value, str):
        raise ConfigurationError(f"{name} must be a LIST, not a bare string (got {value!r}).")
    try:
        return tuple(str(item) for item in value)
    except TypeError as exc:
        raise ConfigurationError(f"{name} must be a list, got {type(value).__name__}") from exc


def _parse_control(data: dict) -> LiveControlConfig:
    """live.control. Kept as given rather than coerced with bool(): the
    string "false" is truthy, and a grant read the wrong way round is the
    one mistake this section must not make -- validate() names it."""
    if not isinstance(data, dict):
        raise ConfigurationError(f"live.control must be a mapping, got {data!r}")
    unknown = set(data) - set(_CONTROL_FIELDS)
    if unknown:
        raise ConfigurationError(
            f"live.control has no setting(s) {sorted(unknown)}; known: {list(_CONTROL_FIELDS)}"
        )
    return LiveControlConfig(**data)


def _parse_section(data, name: str, section_class):
    """A small live.* section of numbers and switches (live.orders,
    live.secondary_feed): unknown settings refused, values kept as given for
    validate() to name."""
    if not isinstance(data, dict):
        raise ConfigurationError(f"{name} must be a mapping, got {data!r}")
    known = tuple(section_class().to_dict())
    unknown = set(data) - set(known)
    if unknown:
        raise ConfigurationError(
            f"{name} has no setting(s) {sorted(unknown)}; known: {list(known)}"
        )
    return section_class(**data)


def _parse_notifications(data) -> FidelityNotificationsConfig:
    """live.fidelity.bridge.notifications. An unknown setting is refused,
    as live.control's are: `event: [buy]` read as nothing at all would
    silently send every default kind."""
    if not isinstance(data, dict):
        raise ConfigurationError(
            f"live.fidelity.bridge.notifications must be a mapping, got {data!r}"
        )
    unknown = set(data) - set(_NOTIFICATIONS_FIELDS)
    if unknown:
        raise ConfigurationError(
            f"live.fidelity.bridge.notifications has no setting(s) {sorted(unknown)}; "
            f"known: {list(_NOTIFICATIONS_FIELDS)}"
        )
    defaults = FidelityNotificationsConfig()
    name = "live.fidelity.bridge.notifications"
    return FidelityNotificationsConfig(
        enabled=data.get("enabled", defaults.enabled),
        host=data.get("host", defaults.host),
        port=data.get("port", defaults.port),
        allowed_clients=_as_string_tuple(
            data.get("allowed_clients", defaults.allowed_clients), f"{name}.allowed_clients"
        ),
        blocked_clients=_as_string_tuple(
            data.get("blocked_clients", defaults.blocked_clients), f"{name}.blocked_clients"
        ),
        events=_as_string_tuple(data.get("events", defaults.events), f"{name}.events"),
    )


def _parse_options(data) -> FidelityOptionsConfig:
    """live.fidelity.bridge.options. An unknown setting is refused, as the
    notifications' are."""
    if not isinstance(data, dict):
        raise ConfigurationError(f"live.fidelity.bridge.options must be a mapping, got {data!r}")
    unknown = set(data) - set(_OPTIONS_FIELDS)
    if unknown:
        raise ConfigurationError(
            f"live.fidelity.bridge.options has no setting(s) {sorted(unknown)}; "
            f"known: {list(_OPTIONS_FIELDS)}"
        )
    defaults = FidelityOptionsConfig()
    return FidelityOptionsConfig(
        symbols=_as_string_tuple(
            data.get("symbols", defaults.symbols), "live.fidelity.bridge.options.symbols"
        ),
        after_close_minutes=data.get("after_close_minutes", defaults.after_close_minutes),
        strikes=data.get("strikes", defaults.strikes),
        expirations=data.get("expirations", defaults.expirations),
    )


def _parse_bridge(data: dict) -> FidelityBridgeConfig:
    defaults = FidelityBridgeConfig()
    return FidelityBridgeConfig(
        host=data.get("host", defaults.host),
        port=data.get("port", defaults.port),
        allowed_clients=_as_string_tuple(
            data.get("allowed_clients", defaults.allowed_clients),
            "live.fidelity.bridge.allowed_clients",
        ),
        blocked_clients=_as_string_tuple(
            data.get("blocked_clients", defaults.blocked_clients),
            "live.fidelity.bridge.blocked_clients",
        ),
        connect_timeout_seconds=data.get(
            "connect_timeout_seconds", defaults.connect_timeout_seconds
        ),
        allow_algorithm_changes=data.get(
            "allow_algorithm_changes", defaults.allow_algorithm_changes
        ),
        # Only an absent or empty (null) section means the defaults: `[]` or
        # `false` is a mistake to name, not a quiet way to turn them off.
        notifications=_parse_notifications(
            {} if data.get("notifications") is None else data["notifications"]
        ),
        options=_parse_options({} if data.get("options") is None else data["options"]),
    )


#: What the bridge can tell an app (fidelity_gateway/bridge/notifications.py's
#: EVENT_KINDS, where each is described; a test keeps the two the same).
FIDELITY_NOTIFICATION_EVENTS = (
    "buy",
    "sell",
    "order_update",
    "order_problem",
    "engine",
    "session",
    "readiness",
    "fidelity_signin",
    "account_check",
    "connected",
    "disconnected",
    "trading_switch",
    "refused",
    "bridge",
    "window",
)


@dataclass(frozen=True)
class FidelityNotificationsConfig:
    """The bridge's notifications for apps -- the Fidelity Bridge Notifier
    for Android -- on a listener of their own (fidelity_gateway/bridge/
    notify_server.py), with a key of their own, FIDELITY_BRIDGE_NOTIFY_KEY.
    The bridge host (the fidelity-bridge service) runs it, and picks up an
    edit to this section without dropping the extension.

    Off unless enabled. The defaults accept an app on this computer only;
    a phone needs host 0.0.0.0 (or this machine's address) AND its address,
    or its network's range, in allowed_clients. events is what the bridge
    sends at all; the app chooses again which of those it shows. All but
    order_update by default -- the routine middle of an order's life.

    Read-only by construction: nothing an app sends reaches the extension,
    the engine or Fidelity.
    """

    enabled: bool = False
    host: str = "127.0.0.1"
    port: int = 8766
    allowed_clients: tuple = ("127.0.0.1", "::1")
    blocked_clients: tuple = ()
    events: tuple = tuple(e for e in FIDELITY_NOTIFICATION_EVENTS if e != "order_update")

    def to_dict(self) -> dict:
        return {
            "enabled": self.enabled,
            "host": self.host,
            "port": self.port,
            "allowed_clients": list(self.allowed_clients),
            "blocked_clients": list(self.blocked_clients),
            "events": list(self.events),
        }


_NOTIFICATIONS_FIELDS = tuple(FidelityNotificationsConfig().to_dict())


@dataclass(frozen=True)
class FidelityOptionsConfig:
    """Option-market readings the bridge host collects for `symbols` once a
    trading day, `after_close_minutes` after its close and only while no
    trading loop is attached (fidelity_gateway/options_live.py): each fund's
    volatility statistics, its expirations, and `strikes` strikes around the
    money for its nearest `expirations` expirations -- three read-only GETs
    of market data through the extension, appended to data/external/ as
    `fidelity_<SYMBOL>_<READING>.csv`.

    Off while `symbols` is empty. The funds need not be the one the
    deployment trades. An edit is picked up without dropping the extension.
    """

    symbols: tuple = ()
    after_close_minutes: int = 10
    strikes: int = 10
    expirations: int = 5

    def to_dict(self) -> dict:
        return {
            "symbols": list(self.symbols),
            "after_close_minutes": self.after_close_minutes,
            "strikes": self.strikes,
            "expirations": self.expirations,
        }


_OPTIONS_FIELDS = tuple(FidelityOptionsConfig().to_dict())


@dataclass(frozen=True)
class FidelityBridgeConfig:
    """Where the engine listens for the Fidelity Bridge extension.

    The defaults accept a browser on this computer only. A browser on
    another machine needs host 0.0.0.0 (or this machine's address) AND
    its own address in allowed_clients; the extension, for its part, only
    connects to engine addresses on ITS allowed list.
    """

    host: str = "127.0.0.1"
    port: int = 8765
    allowed_clients: tuple = ("127.0.0.1", "::1")
    blocked_clients: tuple = ()
    connect_timeout_seconds: float = 120.0
    # Whether the extension may change the trading algorithm -- strategy,
    # its parameters, live.step and live.profit_target -- of a running
    # deployment. Off unless this file says so: what real capital trades
    # is decided here, and a browser may change it only when the file
    # that describes the deployment grants that.
    allow_algorithm_changes: bool = False
    notifications: FidelityNotificationsConfig = field(default_factory=FidelityNotificationsConfig)
    options: FidelityOptionsConfig = field(default_factory=FidelityOptionsConfig)


@dataclass(frozen=True)
class FidelityConfig:
    """Fidelity-venue settings. Only meaningful when live.broker == "fidelity".

    allowed_accounts is the user's explicit requirement and the reason
    this type exists at all. fidelity-api provides no allowlist and no
    validation: it selects an account with a case-insensitive SUBSTRING
    match against dropdown text. That fails closed on ambiguity
    (Playwright strict mode raises on 2+ matches) and on zero matches (a
    timeout), which is good -- but a truncated account number that
    uniquely matches the WRONG button would simply be clicked. So the
    allowlist is enforced here, before anything reaches the library, and
    matched exactly rather than by substring.

    Held as a tuple for the same reason GridConfig's lists are: the
    config must stay immutable and hashable for artifact hashing.

    dry_run defaults to True and flipping it is the deliberate go-live
    act. It is a separate switch from live.paper_trading because they
    mean different things: paper_trading selects a PAPER-mode OMS, while
    dry_run controls whether the browser stops at the order preview.
    A Fidelity account has no paper mode, so dry_run is the only thing
    standing between a preview and a real order.

    account_name is the account's display name as Fidelity lists it
    ("Traditional IRA"). The order list (transactions/pending) refuses an
    account filter without it -- 400 "filter.accounts.0.acctName should
    not be empty" -- so a broker built without it cannot read its own
    orders back. It identifies nothing on its own; account is still the
    only thing matched against the allowlist.

    PLACING REAL ORDERS (dry_run: false) needs three more, each a
    deliberate statement in a committed file rather than something
    inferred:

      allowed_symbols   the exact tickers this deployment may trade; it
                        must include backtest.symbol.
      max_order_value   a hard dollar ceiling per BUY. A buy above it is
                        refused, never trimmed -- an order this size is a
                        bug to surface. Sells are not capped: a ceiling
                        must never trap a position it cannot exit.
      journal_path      where each order's confirmation number is made
                        durable before the order is committed. Defaults
                        to beside the live state database.

    bridge says where the engine listens for the Fidelity Bridge browser
    extension, and which browser addresses may connect.
    """

    allowed_accounts: tuple = ()
    account: str | None = None
    dry_run: bool = True
    account_name: str | None = None
    allowed_symbols: tuple = ()
    max_order_value: float = 0.0
    journal_path: str | None = None
    bridge: FidelityBridgeConfig = field(default_factory=FidelityBridgeConfig)


@dataclass(frozen=True)
class LiveControlConfig:
    """What the web UI may do to this deployment (server/live_control.py).

    Pausing new buys has no switch: it only ever reduces exposure, so it is
    always allowed. Everything else is off unless this file grants it --
    whether a deployment trades, and what, is decided in a reviewable file,
    and a browser may change it only when that file says so. The browser
    extension keeps its own grant, live.fidelity.bridge.allow_algorithm_changes.

    A real-money deployment (paper_trading: false) never resets its ledger,
    and switches algorithms only between committed profiles -- see
    effective(), which every reader of these flags goes through.
    """

    resume_buys: bool = False
    enable_disable: bool = False
    algorithm_changes: bool = False
    profiles_only: bool = False
    ledger_reset: bool = False
    # Whether the Live page may submit the nightly risk report for this
    # deployment (apply_risk_report; docs/daily_risk_report_plan.md). What a
    # report then does is the deployment's own risk.overlay -- in advisory
    # mode, nothing to its trading.
    risk_reports: bool = False

    def effective(self, paper_trading: bool) -> LiveControlConfig:
        """These grants with the real-money rules applied."""
        if paper_trading:
            return self
        return replace(self, profiles_only=True, ledger_reset=False)

    def grants(self) -> dict:
        """Every grant, as set."""
        return {
            "resume_buys": self.resume_buys,
            "enable_disable": self.enable_disable,
            "algorithm_changes": self.algorithm_changes,
            "profiles_only": self.profiles_only,
            "ledger_reset": self.ledger_reset,
            "risk_reports": self.risk_reports,
        }

    def to_dict(self) -> dict:
        """The grants as a config writes them. risk_reports only when set,
        so every config written before it existed keeps its exact hash."""
        grants = self.grants()
        if grants["risk_reports"] is False:
            del grants["risk_reports"]
        return grants


_CONTROL_FIELDS = tuple(LiveControlConfig().grants())


@dataclass(frozen=True)
class LiveOrdersConfig:
    """How long a limit order may rest outside the regular session, and how
    it is priced there (engine/execution/limit_pricing.py). Used only by a
    deployment that names live.sessions; the regular session's orders keep
    their behaviour.

    Outside the regular session every order is a LIMIT, the books are thin
    and the spreads wide, so an order that does not fill must not rest
    unwatched: a buy left resting for ttl_seconds is cancelled (and decided
    again on a later bar), and every order of a window is cancelled
    session_close_margin_seconds before that window ends, and confirmed gone.
    """

    ttl_seconds: float = 300.0
    session_close_margin_seconds: float = 120.0
    # A grid buy is skipped while the quote's spread is wider than this
    # fraction of its midpoint: it would rest far from where it triggered.
    max_spread: float = 0.01
    # A rebalance or exit crosses to the quote's far side, but never more
    # than this fraction past the bar's price.
    max_premium: float = 0.01

    def to_dict(self) -> dict:
        return {
            "ttl_seconds": self.ttl_seconds,
            "session_close_margin_seconds": self.session_close_margin_seconds,
            "max_spread": self.max_spread,
            "max_premium": self.max_premium,
        }


@dataclass(frozen=True)
class SecondaryFeedConfig:
    """The venue's own quotes as a second source behind Alpaca's bars
    (engine/trading/market_feed.py): Fidelity's real-time quote, read
    through the browser extension.

    Alpaca stays the primary source. The secondary one prices limit orders
    (its bid and ask), cross-checks Alpaca's price, and -- only inside a
    traded window outside the regular session -- stands in for a minute
    Alpaca has no bar for. Off unless enabled.
    """

    enabled: bool = False
    # A quote older than this is not used at all.
    max_age_seconds: float = 90.0
    # Alpaca's price and the quote's further apart than this fraction: the
    # tick is refused rather than trading on either.
    max_divergence: float = 0.01

    def to_dict(self) -> dict:
        return {
            "enabled": self.enabled,
            "max_age_seconds": self.max_age_seconds,
            "max_divergence": self.max_divergence,
        }


@dataclass(frozen=True)
class LiveConfig:
    """Live-trading switches.

    paper_trading=True (the default) routes to a PAPER-mode OMS that
    cannot touch real capital. Setting it False additionally requires
    passing promotion evidence (Task 7.7); it is not sufficient alone.

    step and profit_target are the SINGLE grid parameters the live loop
    trades, deliberately separate from grid.steps/grid.profit_targets.
    Those are lists a sweep explores; taking element [0] of a sweep list
    would make the parameters real capital trades on an implicit side
    effect of sweep ordering. They are required whenever enabled=True
    and validated as such -- there is no default, because there is no
    safe default for "which strategy is running".

    feed defaults to IEX because it is available on every Alpaca
    account. SIP covers the full market but requires a paid data
    subscription; selecting it without one makes every data request
    fail. The feed whitelist is ALPACA's -- it is only validated when
    broker == "alpaca", since those names mean nothing to another venue.

    broker defaults to "alpaca" so that every config written before
    Fidelity existed keeps its exact previous meaning. A second venue
    must be opted into by name, never arrived at by default.
    """

    enabled: bool = False
    paper_trading: bool = True
    step: float | None = None
    profit_target: float | None = None
    broker: str = "alpaca"
    fidelity: FidelityConfig | None = None
    feed: str = "iex"
    # Eligibility for pre-market (4:00-9:30 ET) and after-hours
    # (16:00-20:00 ET) execution. Off by default: extended-hours books
    # are thinner, spreads wider, and every recorded backtest here was
    # produced from regular-hours bars, so turning this on trades a
    # session no result was measured against.
    extended_hours: bool = False
    poll_interval_seconds: float = 60.0
    # Bounds one tick's harvest work. A tick that tried to place an
    # unbounded number of sell orders could stall past the next tick;
    # the remainder is simply picked up on the following pass. A signal
    # exit is ONE order however many lots it closes, so it counts once.
    max_sells_per_tick: int = 25
    # How far through the market a signal exit's limit is placed: the
    # bar's price x (1 - this). A limit AT the last trade often rests
    # (the bid is usually a tick below it), and a resting exit is the one
    # outcome an exit must not have; still a limit, so a thin book cannot
    # fill it arbitrarily far away. The fill is the market's price, not
    # the limit. Harvests at a lot's own target are unaffected.
    exit_limit_buffer: float = 0.005
    # What the web UI may change on this deployment; see LiveControlConfig.
    control: LiveControlConfig = field(default_factory=LiveControlConfig)
    # The venue's windows this deployment trades (engine/core/venue_sessions.py):
    # pre_market, regular, after_hours. Empty -- every config written before
    # there were windows -- keeps the old clock: the regular session, or
    # Alpaca's 04:00-20:00 with extended_hours. Naming them moves the
    # deployment onto its venue's own windows: the supervisor starts the
    # engine engine_lead_minutes before the first, the engine readies itself
    # (history replayed) before it waits for the broker, and orders are
    # placed only inside the windows.
    sessions: tuple = ()
    engine_lead_minutes: float = 30.0
    # A difference between the ledger's lots and the broker's position worth
    # less than this many dollars (at the broker's price) is reconciled to
    # the broker's count instead of halting: the newest open lots take or give
    # the difference, at their own cost (engine/execution/reconciliation.py).
    # The owner's rule from 2026-12-17, after a 0.000000003-share rounding
    # difference held paper-ultimate out of two sessions. 0 halts on any.
    auto_reconcile_usd: float = 5.0
    orders: LiveOrdersConfig = field(default_factory=LiveOrdersConfig)
    secondary_feed: SecondaryFeedConfig = field(default_factory=SecondaryFeedConfig)

    @property
    def venue_clock(self) -> bool:
        """Whether this deployment runs on its venue's windows (live.sessions)."""
        return bool(self.sessions)

    @property
    def traded_sessions(self) -> tuple:
        """The windows traded: live.sessions, else what extended_hours means."""
        if self.sessions:
            return self.sessions
        return SESSIONS if self.extended_hours else (REGULAR,)


@dataclass(frozen=True)
class BacktestConfig:
    """The complete, validated configuration for a run.

    Single source of truth for a sweep's settings, constructible from a
    dict or YAML (both go through from_dict, so they validate
    identically). Frozen, so a validated config cannot drift afterward.
    """

    strategy: StrategyConfig
    grid: GridConfig
    backtest: BacktestSection = field(default_factory=BacktestSection)
    costs: CostConfig = field(default_factory=CostConfig)
    risk: RiskConfig = field(default_factory=RiskConfig)
    search: SearchConfig = field(default_factory=SearchConfig)
    execution: ExecutionConfig = field(default_factory=ExecutionConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    live: LiveConfig = field(default_factory=LiveConfig)
    # A second instrument for idle cash; None (the default) is off.
    cash_instrument: CashInstrumentConfig | None = None

    @classmethod
    def from_dict(cls, data: dict) -> BacktestConfig:
        """Build a config from a nested dict.

        `strategy` (with strategy_id) and `grid` are required; every
        other section is optional and falls back to documented defaults,
        so a minimal config is genuinely runnable. Raises
        ConfigurationError naming the missing section otherwise.

        Note this only assembles the object -- call validate() to check
        ranges and cross-field constraints.
        """
        strategy_data = data.get("strategy")
        if not strategy_data or "strategy_id" not in strategy_data:
            raise ConfigurationError("config['strategy']['strategy_id'] is required")
        strategy = StrategyConfig(
            strategy_id=strategy_data["strategy_id"],
            strategy_params=dict(strategy_data.get("strategy_params", {})),
        )

        grid_data = data.get("grid")
        if not grid_data:
            raise ConfigurationError("config['grid'] is required")
        grid = GridConfig(
            steps=tuple(grid_data.get("steps", ())),
            profit_targets=tuple(grid_data.get("profit_targets", ())),
        )

        backtest_data = data.get("backtest", {})
        backtest = BacktestSection(
            symbol=backtest_data.get("symbol", "TQQQ"),
            initial_cash=backtest_data.get("initial_cash", 100_000.0),
            start_date=backtest_data.get("start_date"),
            end_date=backtest_data.get("end_date"),
            data_path=backtest_data.get("data_path"),
        )

        costs_data = data.get("costs", {})
        costs = CostConfig(
            model_type=costs_data.get("model_type", "zero"),
            commission_per_trade=costs_data.get("commission_per_trade", 0.0),
            slippage_bps=costs_data.get("slippage_bps", 0.0),
            base_bps=costs_data.get("base_bps", 0.0),
            vol_multiplier=costs_data.get("vol_multiplier", 1.0),
        )

        risk_data = data.get("risk", {})
        risk = RiskConfig(
            max_concurrent_lots=risk_data.get("max_concurrent_lots"),
            max_total_exposure=risk_data.get("max_total_exposure"),
            dd_exposure_start=risk_data.get("dd_exposure_start"),
            dd_exposure_full=risk_data.get("dd_exposure_full", 0.60),
            dd_exposure_floor_pct=risk_data.get("dd_exposure_floor_pct", 0.0),
            overlay=_parse_overlay(risk_data.get("overlay")),
        )

        search_data = data.get("search", {})
        search = SearchConfig(
            strategy=search_data.get("strategy", "grid"),
            rank_by=search_data.get("rank_by", "Capital Velocity Index"),
            direction=search_data.get("direction", "maximize"),
            seed=search_data.get("seed"),
        )

        execution_data = data.get("execution", {})
        execution = ExecutionConfig(
            on_flat_reentry=execution_data.get("on_flat_reentry", "stale_reference"),
            intrabar_priority=execution_data.get("intrabar_priority", "sell_first"),
            fill_model=execution_data.get("fill_model", "intrabar"),
            enforce_no_loss=bool(execution_data.get("enforce_no_loss", True)),
            allow_signal_exit=bool(execution_data.get("allow_signal_exit", False)),
            settlement_days=int(execution_data.get("settlement_days", 0)),
            intrabar_fill=execution_data.get("intrabar_fill", "level"),
            cash_yield_pct=(
                float(execution_data["cash_yield_pct"])
                if execution_data.get("cash_yield_pct") is not None
                else None
            ),
        )

        output_data = data.get("output", {})
        output = OutputConfig(return_full_results=output_data.get("return_full_results", False))

        live_data = data.get("live", {})
        fidelity_data = live_data.get("fidelity")
        fidelity = None
        if fidelity_data is not None:
            fidelity = FidelityConfig(
                # tuple() for immutability/hashability, matching
                # GridConfig. A bare string would silently become a
                # tuple of CHARACTERS, so it is rejected rather than
                # coerced -- allowed_accounts: "Z123" reading as eight
                # single-character accounts is exactly the kind of quiet
                # misconfiguration an allowlist must not have.
                allowed_accounts=_as_account_tuple(fidelity_data.get("allowed_accounts", ())),
                account=fidelity_data.get("account"),
                dry_run=bool(fidelity_data.get("dry_run", True)),
                account_name=fidelity_data.get("account_name"),
                allowed_symbols=tuple(
                    symbol.upper()
                    for symbol in _as_string_tuple(
                        fidelity_data.get("allowed_symbols", ()), "live.fidelity.allowed_symbols"
                    )
                ),
                # Kept as given, not coerced: validate() names a bad value
                # rather than float() raising on it here.
                max_order_value=fidelity_data.get("max_order_value", 0.0),
                journal_path=fidelity_data.get("journal_path"),
                bridge=_parse_bridge(fidelity_data.get("bridge") or {}),
            )
        live = LiveConfig(
            enabled=live_data.get("enabled", False),
            paper_trading=live_data.get("paper_trading", True),
            step=live_data.get("step"),
            profit_target=live_data.get("profit_target"),
            extended_hours=bool(live_data.get("extended_hours", False)),
            broker=live_data.get("broker", "alpaca"),
            fidelity=fidelity,
            feed=live_data.get("feed", "iex"),
            poll_interval_seconds=live_data.get("poll_interval_seconds", 60.0),
            max_sells_per_tick=live_data.get("max_sells_per_tick", 25),
            exit_limit_buffer=float(live_data.get("exit_limit_buffer", 0.005)),
            control=_parse_control(live_data.get("control") or {}),
            sessions=_as_string_tuple(live_data.get("sessions") or (), "live.sessions"),
            engine_lead_minutes=live_data.get("engine_lead_minutes", 30.0),
            auto_reconcile_usd=live_data.get("auto_reconcile_usd", 5.0),
            orders=_parse_section(live_data.get("orders") or {}, "live.orders", LiveOrdersConfig),
            secondary_feed=_parse_section(
                live_data.get("secondary_feed") or {}, "live.secondary_feed", SecondaryFeedConfig
            ),
        )

        return cls(
            strategy=strategy,
            grid=grid,
            backtest=backtest,
            costs=costs,
            risk=risk,
            search=search,
            execution=execution,
            output=output,
            live=live,
            cash_instrument=_parse_cash_instrument(data.get("cash_instrument")),
        )

    @classmethod
    def from_yaml(cls, yaml_source: str, is_path: bool = True) -> BacktestConfig:
        """is_path=True (default): yaml_source is a file path, read and
        parsed. is_path=False: yaml_source is the YAML text itself
        (useful for tests/inline config without a real file). Either
        way, deserializes through from_dict -- the identical path
        programmatic construction uses, so YAML-loaded and
        programmatically-built configs are validated identically."""
        import yaml

        if is_path:
            with open(yaml_source) as f:
                data = yaml.safe_load(f)
        else:
            data = yaml.safe_load(yaml_source)
        if not isinstance(data, dict):
            raise ConfigurationError(
                f"YAML config must deserialize to a mapping, got {type(data).__name__}"
            )
        return cls.from_dict(data)

    def validate(self) -> None:
        """Front-loaded validation, mirroring
        src/validation.py::validate_run_sweep_config's own contract
        (fail before any simulation/live work starts), reusing its
        actual helper functions rather than duplicating range checks."""
        if not self.strategy.strategy_id:
            raise ConfigurationError("strategy.strategy_id must not be empty")
        validate_positive(self.backtest.initial_cash, "backtest.initial_cash")
        validate_grid_steps(self.grid.steps)
        validate_profit_targets(self.grid.profit_targets)

        validate_one_of(
            self.costs.model_type,
            ("zero", "slippage_commission", "dynamic_slippage"),
            "costs.model_type",
        )
        validate_non_negative(self.execution.settlement_days, "execution.settlement_days")
        validate_one_of(
            self.execution.intrabar_fill, INTRABAR_FILL_MODES, "execution.intrabar_fill"
        )
        if self.execution.cash_yield_pct is not None:
            validate_unit_interval(self.execution.cash_yield_pct, "execution.cash_yield_pct")
        validate_non_negative(self.costs.commission_per_trade, "costs.commission_per_trade")
        validate_non_negative(self.costs.slippage_bps, "costs.slippage_bps")
        validate_non_negative(self.costs.base_bps, "costs.base_bps")
        validate_non_negative(self.costs.vol_multiplier, "costs.vol_multiplier")

        if self.risk.max_concurrent_lots is not None:
            validate_positive_int(self.risk.max_concurrent_lots, "risk.max_concurrent_lots")
        if self.risk.max_total_exposure is not None:
            validate_unit_interval(self.risk.max_total_exposure, "risk.max_total_exposure")
        # dd_exposure_start/full/floor_pct: validated by attempting to
        # build the real RiskManager rather than re-deriving its
        # ordering/ramp-base logic a second time here -- see
        # src/risk_manager.py's constructor for the authoritative checks.
        self.risk.build()
        if self.risk.overlay is not None:
            self.risk.overlay.check(
                live=bool(self.live.enabled), paper=bool(self.live.paper_trading)
            )

        validate_one_of(self.search.strategy, ("grid", "bayesian", "random"), "search.strategy")
        validate_one_of(self.search.direction, ("maximize", "minimize"), "search.direction")

        validate_one_of(
            self.execution.on_flat_reentry,
            ("stale_reference", "reset_to_market"),
            "execution.on_flat_reentry",
        )
        validate_one_of(
            self.execution.intrabar_priority,
            ("sell_first", "buy_first"),
            "execution.intrabar_priority",
        )
        validate_one_of(self.execution.fill_model, ("close", "intrabar"), "execution.fill_model")
        if self.cash_instrument is not None:
            self._validate_cash_instrument(self.cash_instrument)

        # Live parameters are range-checked when SUPPLIED, but their
        # PRESENCE is not required here. LiveExecutionLoop takes step
        # per call, so plenty of legitimate live.enabled configs never
        # need a config-level step at all; only the long-running trading
        # loop does, and it enforces that itself (see
        # src/live_trading_loop.py). Demanding them here would reject
        # configs that are genuinely complete for their use.
        if self.live.step is not None:
            validate_positive(self.live.step, "live.step")
        if self.live.profit_target is not None:
            validate_positive(self.live.profit_target, "live.profit_target")
        validate_positive(self.live.poll_interval_seconds, "live.poll_interval_seconds")
        validate_positive_int(self.live.max_sells_per_tick, "live.max_sells_per_tick")
        if not 0.0 <= self.live.exit_limit_buffer < 0.1:
            raise ConfigurationError(
                f"live.exit_limit_buffer must be in [0, 0.1) -- a fraction of the price "
                f"(0.005 is 0.5%), got {self.live.exit_limit_buffer}"
            )
        for name, value in self.live.control.grants().items():
            if not isinstance(value, bool):
                raise ConfigurationError(
                    f"live.control.{name} must be true or false, got {value!r}"
                )
        validate_one_of(self.live.broker, ("alpaca", "fidelity"), "live.broker")
        self._validate_sessions(self.live)

        # The feed whitelist is ALPACA's -- "iex"/"sip" are names of
        # Alpaca data feeds and mean nothing at another venue, so
        # applying it to a Fidelity deployment would reject a config for
        # failing to name a feed it does not have. A Fidelity deployment
        # still needs a market-data source, but that is a separate
        # connection from the trading venue (see the plan's section H).
        if self.live.broker == "alpaca":
            validate_one_of(
                self.live.feed,
                ("iex", "sip", "delayed_sip", "otc", "boats", "overnight"),
                "live.feed",
            )

        if self.live.broker == "fidelity":
            if self.live.fidelity is None:
                raise ConfigurationError(
                    "live.broker='fidelity' requires a live.fidelity section "
                    "naming allowed_accounts -- there is no safe default for "
                    "which brokerage account real orders go to."
                )
            if not self.live.fidelity.allowed_accounts:
                raise ConfigurationError(
                    "live.fidelity.allowed_accounts must not be empty. The "
                    "library selects accounts by case-insensitive SUBSTRING "
                    "match on dropdown text, so an unconstrained account "
                    "string could match the wrong account."
                )

        if self.live.fidelity is not None:
            # Checked whenever the section is PRESENT, not only when the
            # broker is active: a config that names an account outside
            # its own allowlist is wrong however it is later used, and
            # catching it here means a broker switch cannot turn a latent
            # contradiction into a live order against the wrong account.
            for account in self.live.fidelity.allowed_accounts:
                if not str(account).strip():
                    raise ConfigurationError(
                        "live.fidelity.allowed_accounts contains a blank entry"
                    )
            account = self.live.fidelity.account
            if account is not None and account not in self.live.fidelity.allowed_accounts:
                raise ConfigurationError(
                    f"live.fidelity.account={account!r} is not in "
                    f"allowed_accounts={list(self.live.fidelity.allowed_accounts)!r}. "
                    "Exact match is required -- never a substring or a nickname."
                )
            account_name = self.live.fidelity.account_name
            if account_name is not None and (
                not isinstance(account_name, str) or not account_name.strip()
            ):
                raise ConfigurationError(
                    "live.fidelity.account_name must be the account's display name as "
                    f"Fidelity lists it, e.g. 'Traditional IRA'; got {account_name!r}."
                )
            self._validate_fidelity_placing(self.live.fidelity)
            self._validate_fidelity_bridge(self.live.fidelity.bridge)

    def _validate_cash_instrument(self, cash: CashInstrumentConfig) -> None:
        """The cash_instrument section: a symbol other than the traded fund,
        sane numbers, and no live deployment until the live loop can hold a
        second instrument (its ledger, feed and reconciliation are not built)."""
        if not isinstance(cash.symbol, str) or not cash.symbol.strip():
            raise ConfigurationError(
                f"cash_instrument.symbol must be a ticker such as SGOV, got {cash.symbol!r}"
            )
        if cash.symbol == str(self.backtest.symbol).upper():
            raise ConfigurationError(
                f"cash_instrument.symbol {cash.symbol!r} is the traded fund itself; "
                "it must be a different instrument"
            )
        for name in ("reserve_pct", "min_trade_value", "slippage_bps"):
            value = getattr(cash, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ConfigurationError(f"cash_instrument.{name} must be a number, got {value!r}")
        validate_unit_interval(cash.reserve_pct, "cash_instrument.reserve_pct")
        validate_non_negative(cash.min_trade_value, "cash_instrument.min_trade_value")
        validate_non_negative(cash.slippage_bps, "cash_instrument.slippage_bps")
        if cash.slippage_bps > 100:
            raise ConfigurationError(
                f"cash_instrument.slippage_bps is in basis points (1.0 is 0.01%); "
                f"{cash.slippage_bps} is not a T-bill ETF's cost"
            )
        if not isinstance(cash.whole_shares, bool):
            raise ConfigurationError(
                f"cash_instrument.whole_shares must be true or false, got {cash.whole_shares!r}"
            )
        if self.live.enabled:
            # The live loop holds one only on an Alpaca paper account in the
            # regular session: real money waits for a paper trial of it, and
            # the venue-window path (Fidelity, extended hours) has no orders
            # for a second instrument.
            if self.live.broker != "alpaca" or not self.live.paper_trading:
                raise ConfigurationError(
                    "cash_instrument trades only on an Alpaca paper deployment so far; real "
                    "money waits for a paper trial of it (engine/roadmap.md item 1)"
                )
            if self.live.venue_clock or self.live.extended_hours:
                raise ConfigurationError(
                    "cash_instrument trades only in the regular session: remove live.sessions "
                    "and live.extended_hours, or the cash_instrument section"
                )

    @staticmethod
    def _validate_sessions(live: LiveConfig) -> None:
        """live.sessions and the settings that go with trading in them."""
        if live.sessions:
            ordered = check_sessions(live.sessions)
            if ordered != tuple(live.sessions):
                raise ConfigurationError(
                    f"live.sessions must be listed in the day's order: {list(ordered)}"
                )
            if live.extended_hours and live.sessions == (REGULAR,):
                raise ConfigurationError(
                    "live.extended_hours is true but live.sessions trades the regular session "
                    "only. Name the windows in live.sessions and drop extended_hours."
                )

        def number(value, name: str, low: float, high: float, *, low_open: bool = False) -> None:
            if isinstance(value, bool) or not isinstance(value, int | float):
                raise ConfigurationError(f"{name} must be a number, got {value!r}")
            if value > high or value < low or (low_open and value == low):
                bounds = f"({low}, {high}]" if low_open else f"[{low}, {high}]"
                raise ConfigurationError(f"{name} must be in {bounds}, got {value!r}")

        number(live.engine_lead_minutes, "live.engine_lead_minutes", 0, 240)
        number(live.auto_reconcile_usd, "live.auto_reconcile_usd", 0, 1000)
        orders = live.orders
        number(orders.ttl_seconds, "live.orders.ttl_seconds", 0, 6 * 3600, low_open=True)
        number(
            orders.session_close_margin_seconds,
            "live.orders.session_close_margin_seconds",
            0,
            1800,
        )
        number(orders.max_spread, "live.orders.max_spread", 0, 0.1, low_open=True)
        number(orders.max_premium, "live.orders.max_premium", 0, 0.1)
        feed = live.secondary_feed
        if not isinstance(feed.enabled, bool):
            raise ConfigurationError(
                f"live.secondary_feed.enabled must be true or false, got {feed.enabled!r}"
            )
        number(feed.max_age_seconds, "live.secondary_feed.max_age_seconds", 0, 3600, low_open=True)
        number(feed.max_divergence, "live.secondary_feed.max_divergence", 0, 0.1, low_open=True)
        if feed.enabled and live.broker != "fidelity":
            raise ConfigurationError(
                "live.secondary_feed reads the venue's own quotes, and only a Fidelity "
                "deployment has them (through the browser extension). Turn it off here."
            )

    def _validate_fidelity_placing(self, fidelity: FidelityConfig) -> None:
        """The settings real orders need, and the ones they contradict."""
        for symbol in fidelity.allowed_symbols:
            if not symbol.strip():
                raise ConfigurationError("live.fidelity.allowed_symbols contains a blank entry")
        value = fidelity.max_order_value
        if isinstance(value, bool) or not isinstance(value, int | float) or value < 0:
            raise ConfigurationError(
                f"live.fidelity.max_order_value must be a dollar amount, got {value!r}"
            )
        if fidelity.journal_path is not None and (
            not isinstance(fidelity.journal_path, str) or not fidelity.journal_path.strip()
        ):
            raise ConfigurationError("live.fidelity.journal_path must be a file path")

        if self.live.broker != "fidelity" or fidelity.dry_run:
            return
        # dry_run: false -- this deployment places REAL orders.
        if self.live.paper_trading:
            raise ConfigurationError(
                "live.fidelity.dry_run is false, so this deployment places REAL orders at "
                "Fidelity, but live.paper_trading is true. A Fidelity account has no paper "
                "mode; set paper_trading: false so the file says what it does."
            )
        if fidelity.account is None or fidelity.account_name is None:
            raise ConfigurationError(
                "Placing real orders needs live.fidelity.account and live.fidelity.account_name."
            )
        if self.backtest.symbol.upper() not in fidelity.allowed_symbols:
            raise ConfigurationError(
                f"live.fidelity.allowed_symbols={list(fidelity.allowed_symbols)} does not include "
                f"{self.backtest.symbol}, the symbol this deployment trades. Name it there: the "
                "list is the deliberate statement of what real money may buy."
            )
        if not value > 0:
            raise ConfigurationError(
                "live.fidelity.max_order_value must be a positive dollar ceiling per buy when "
                "placing real orders. It is the last thing standing between a sizing bug and "
                "an order the account cannot afford."
            )

    @staticmethod
    def _validate_fidelity_bridge(bridge: FidelityBridgeConfig) -> None:
        if not isinstance(bridge.host, str) or not bridge.host.strip():
            raise ConfigurationError("live.fidelity.bridge.host must be an address to listen on")
        port = bridge.port
        if isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535:
            raise ConfigurationError(
                f"live.fidelity.bridge.port must be a whole number from 1 to 65535, got {port!r}"
            )
        if not bridge.allowed_clients:
            raise ConfigurationError(
                "live.fidelity.bridge.allowed_clients must not be empty: an empty list allows "
                "no browser at all, never every browser."
            )
        for entry in (*bridge.allowed_clients, *bridge.blocked_clients):
            if not entry.strip():
                raise ConfigurationError("live.fidelity.bridge has a blank client address")
        timeout = bridge.connect_timeout_seconds
        if isinstance(timeout, bool) or not isinstance(timeout, int | float) or timeout <= 0:
            raise ConfigurationError(
                "live.fidelity.bridge.connect_timeout_seconds must be a positive number of "
                f"seconds, got {timeout!r}"
            )
        if not isinstance(bridge.allow_algorithm_changes, bool):
            raise ConfigurationError(
                "live.fidelity.bridge.allow_algorithm_changes must be true or false, got "
                f"{bridge.allow_algorithm_changes!r}"
            )
        BacktestConfig._validate_fidelity_notifications(bridge)
        BacktestConfig._validate_fidelity_options(bridge.options)

    @staticmethod
    def _validate_fidelity_options(options: FidelityOptionsConfig) -> None:
        name = "live.fidelity.bridge.options"
        for symbol in options.symbols:
            if not symbol.strip() or not all(ch.isalnum() or ch in ".^-" for ch in symbol):
                raise ConfigurationError(f"{name}.symbols has {symbol!r}, which is not a ticker")
        for setting, low, high in (
            ("after_close_minutes", 1, 240),
            ("strikes", 2, 100),
            ("expirations", 1, 20),
        ):
            value = getattr(options, setting)
            if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
                raise ConfigurationError(
                    f"{name}.{setting} must be a whole number from {low} to {high}, got {value!r}"
                )

    @staticmethod
    def _validate_fidelity_notifications(bridge: FidelityBridgeConfig) -> None:
        notify = bridge.notifications
        name = "live.fidelity.bridge.notifications"
        if not isinstance(notify.enabled, bool):
            raise ConfigurationError(
                f"{name}.enabled must be true or false, got {notify.enabled!r}"
            )
        if not isinstance(notify.host, str) or not notify.host.strip():
            raise ConfigurationError(f"{name}.host must be an address to listen on")
        port = notify.port
        if isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535:
            raise ConfigurationError(
                f"{name}.port must be a whole number from 1 to 65535, got {port!r}"
            )
        if notify.enabled and port == bridge.port:
            raise ConfigurationError(
                f"{name}.port is {port}, the extension's port too. Apps get a listener of "
                "their own: give it another port (8766 by default)."
            )
        if not notify.allowed_clients:
            raise ConfigurationError(
                f"{name}.allowed_clients must not be empty: an empty list allows no app at "
                "all, never every app."
            )
        for entry in (*notify.allowed_clients, *notify.blocked_clients):
            if not entry.strip():
                raise ConfigurationError(f"{name} has a blank client address")
        unknown = [event for event in notify.events if event not in FIDELITY_NOTIFICATION_EVENTS]
        if unknown:
            raise ConfigurationError(
                f"{name}.events has unknown event(s) {unknown}; known: "
                f"{list(FIDELITY_NOTIFICATION_EVENTS)}"
            )

    def to_dict(self) -> dict:
        """Inverse of from_dict() -- round-trips through the same nested
        shape (BacktestConfig.from_dict(config.to_dict()) == config).
        Tuples (grid.steps/profit_targets, held as tuples internally for
        immutability/hashability) are converted back to lists, since
        JSON has no tuple type and this needs to be JSON-serializable
        for Task 6.3's configuration hash."""
        return {
            "strategy": {
                "strategy_id": self.strategy.strategy_id,
                "strategy_params": dict(self.strategy.strategy_params),
            },
            "grid": {
                "steps": list(self.grid.steps),
                "profit_targets": list(self.grid.profit_targets),
            },
            "backtest": {
                "symbol": self.backtest.symbol,
                "initial_cash": self.backtest.initial_cash,
                "start_date": self.backtest.start_date,
                "end_date": self.backtest.end_date,
                "data_path": self.backtest.data_path,
            },
            "costs": {
                "model_type": self.costs.model_type,
                "commission_per_trade": self.costs.commission_per_trade,
                "slippage_bps": self.costs.slippage_bps,
                "base_bps": self.costs.base_bps,
                "vol_multiplier": self.costs.vol_multiplier,
            },
            "risk": {
                "max_concurrent_lots": self.risk.max_concurrent_lots,
                "max_total_exposure": self.risk.max_total_exposure,
                "dd_exposure_start": self.risk.dd_exposure_start,
                "dd_exposure_full": self.risk.dd_exposure_full,
                "dd_exposure_floor_pct": self.risk.dd_exposure_floor_pct,
                # Only when set, so every config written before it keeps its hash.
                **(
                    {"overlay": self.risk.overlay.to_dict()}
                    if self.risk.overlay is not None
                    else {}
                ),
            },
            "search": {
                "strategy": self.search.strategy,
                "rank_by": self.search.rank_by,
                "direction": self.search.direction,
                "seed": self.search.seed,
            },
            "execution": {
                "on_flat_reentry": self.execution.on_flat_reentry,
                "intrabar_priority": self.execution.intrabar_priority,
                "fill_model": self.execution.fill_model,
                "enforce_no_loss": self.execution.enforce_no_loss,
                "allow_signal_exit": self.execution.allow_signal_exit,
                "settlement_days": self.execution.settlement_days,
                "cash_yield_pct": self.execution.cash_yield_pct,
                "intrabar_fill": self.execution.intrabar_fill,
            },
            "output": {"return_full_results": self.output.return_full_results},
            "live": {
                "enabled": self.live.enabled,
                "paper_trading": self.live.paper_trading,
                "step": self.live.step,
                "profit_target": self.live.profit_target,
                "broker": self.live.broker,
                # Omitted entirely when absent rather than emitted as
                # None, so that from_dict(to_dict(c)) == c holds for
                # every Alpaca config: from_dict builds a FidelityConfig
                # for any non-None value, and a None round-trips back to
                # None either way -- but an explicit null in the emitted
                # YAML would suggest a section that was configured and
                # left blank, rather than one that does not apply.
                **(
                    {
                        "fidelity": {
                            "allowed_accounts": list(self.live.fidelity.allowed_accounts),
                            "account": self.live.fidelity.account,
                            "dry_run": self.live.fidelity.dry_run,
                            "account_name": self.live.fidelity.account_name,
                            "allowed_symbols": list(self.live.fidelity.allowed_symbols),
                            "max_order_value": self.live.fidelity.max_order_value,
                            "journal_path": self.live.fidelity.journal_path,
                            "bridge": {
                                "host": self.live.fidelity.bridge.host,
                                "port": self.live.fidelity.bridge.port,
                                "allowed_clients": list(self.live.fidelity.bridge.allowed_clients),
                                "blocked_clients": list(self.live.fidelity.bridge.blocked_clients),
                                "connect_timeout_seconds": (
                                    self.live.fidelity.bridge.connect_timeout_seconds
                                ),
                                "allow_algorithm_changes": (
                                    self.live.fidelity.bridge.allow_algorithm_changes
                                ),
                                "notifications": (
                                    self.live.fidelity.bridge.notifications.to_dict()
                                ),
                                "options": self.live.fidelity.bridge.options.to_dict(),
                            },
                        }
                    }
                    if self.live.fidelity is not None
                    else {}
                ),
                "feed": self.live.feed,
                "extended_hours": self.live.extended_hours,
                "poll_interval_seconds": self.live.poll_interval_seconds,
                "max_sells_per_tick": self.live.max_sells_per_tick,
                "exit_limit_buffer": self.live.exit_limit_buffer,
                **(
                    {"control": self.live.control.to_dict()}
                    if self.live.control != LiveControlConfig()
                    else {}
                ),
                # Emitted only when set, as control is, so that every config
                # written before there were windows keeps its exact hash.
                **({"sessions": list(self.live.sessions)} if self.live.sessions else {}),
                **(
                    {"engine_lead_minutes": self.live.engine_lead_minutes}
                    if self.live.engine_lead_minutes != LiveConfig.engine_lead_minutes
                    else {}
                ),
                **(
                    {"auto_reconcile_usd": self.live.auto_reconcile_usd}
                    if self.live.auto_reconcile_usd != LiveConfig.auto_reconcile_usd
                    else {}
                ),
                **(
                    {"orders": self.live.orders.to_dict()}
                    if self.live.orders != LiveOrdersConfig()
                    else {}
                ),
                **(
                    {"secondary_feed": self.live.secondary_feed.to_dict()}
                    if self.live.secondary_feed != SecondaryFeedConfig()
                    else {}
                ),
            },
            # Only when set, so every config written before it keeps its hash.
            **(
                {"cash_instrument": self.cash_instrument.to_dict()}
                if self.cash_instrument is not None
                else {}
            ),
        }

    def to_run_sweep_kwargs(self, strategy_class) -> dict:
        """Builds the actual kwargs for
        OptimizationController.run_sweep(**kwargs) -- constructs real
        TransactionCostModel/RiskManager instances via costs.build()/
        risk.build(), not just passes config values through unchanged.
        strategy_class is an explicit argument since BacktestConfig only
        holds strategy_id (a string identifier). src/strategy_registry.py
        can now resolve one, but this signature stays explicit so a
        caller can sweep a class the registry does not know about.

        allow_signal_exit and settlement_days used to be dropped here, so
        a config that set either was silently simulated without it (the
        ledger's V5 caveat records the same gap in run_hf_sweep). Both
        pass through now. Their defaults are unchanged -- off and 0 --
        so a config that does not set them runs exactly as before, and
        a signal exit still needs BOTH the strategy's lots_to_liquidate
        and this flag (decision_cycle.collect_liquidations)."""
        return {
            "grid_steps": list(self.grid.steps),
            "profit_targets": list(self.grid.profit_targets),
            "strategy_class": strategy_class,
            "strategy_params_grid": expand_strategy_params(self.strategy.strategy_params),
            "cost_model": self.costs.build(),
            "risk_manager": self.risk.build(),
            # The nightly risk report's schedule, which run_sweep builds from
            # this section (research/risk_overlay/schedules.py). Only for an
            # ENFORCED overlay: advisory trades the YAML, and every config
            # without one gets exactly the kwargs it always did.
            **(
                {"risk_overlay": self.risk.overlay}
                if self.risk.overlay is not None and self.risk.overlay.mode == "enforce"
                else {}
            ),
            "on_flat_reentry": self.execution.on_flat_reentry,
            "fill_model": self.execution.fill_model,
            "intrabar_priority": self.execution.intrabar_priority,
            "enforce_no_loss": self.execution.enforce_no_loss,
            "allow_signal_exit": self.execution.allow_signal_exit,
            "settlement_days": self.execution.settlement_days,
            "cash_yield_pct": self.execution.cash_yield_pct,
            "intrabar_fill": self.execution.intrabar_fill,
            "symbol": self.backtest.symbol,
            "initial_cash": self.backtest.initial_cash,
            "search_strategy": self.search.strategy,
            "search_seed": self.search.seed,
            "search_direction": self.search.direction,
            "rank_by": self.search.rank_by,
            "return_full_results": self.output.return_full_results,
            # The caller attaches the instrument's bars to the controller
            # (OptimizationController.attach_instrument) before the sweep.
            **(
                {"cash_instrument": self.cash_instrument}
                if self.cash_instrument is not None
                else {}
            ),
        }
