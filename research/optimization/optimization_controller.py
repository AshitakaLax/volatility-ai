"""
Backtest orchestration: parameter sweeps over the grid-harvesting strategy.

OptimizationController owns one historical dataset and evaluates many
parameter combinations against it. _simulate_single runs exactly one
combination in isolation; run_sweep drives the search across many.

This module is the backtest half of the system. Its live counterpart is
src/live_execution.py, and the two deliberately share their strategy
call sequence through src/decision_cycle.py (Task 7.1) and their
exit-boundary loss check through src/no_loss_guard.py (Task 7.15)
rather than keeping parallel copies that could drift apart.
"""

import concurrent.futures
import contextlib
import copy
import dataclasses
import logging
import time
from collections.abc import Callable
from concurrent.futures.process import BrokenProcessPool

import pandas as pd

from engine.core.config import INTRABAR_FILL_MODES
from engine.core.exceptions import ConfigurationError, DataValidationError
from engine.core.idempotency import ProcessedEventStore
from engine.core.ledger import SHARE_EPSILON, AssetLotLedger
from engine.core.market_context import MarketContext, SimulationResult
from engine.core.risk_overlay import OverlaySchedule, SessionOverlay, session_step, session_target
from engine.core.validation import validate_run_sweep_config
from engine.data import data_validation
from engine.data.earnings_calendar import EARNINGS_REACTION_DATES
from engine.data.fomc_calendar import EASTERN_TZ as _EASTERN_TZ
from engine.data.fomc_calendar import FOMC_DECISION_DATES
from engine.data.intraday_profile import SESSION_MINUTES as _SESSION_MINUTES
from engine.data.intraday_profile import SESSION_OPEN_MINUTE as _SESSION_OPEN_MINUTE
from engine.execution.cost_models import TransactionCostModel, ZeroCostModel
from engine.execution.order_management_system import OrderManagementSystem, OrderStatus
from engine.trading import decision_cycle
from engine.trading.no_loss_guard import (
    NoLossViolation,
    SellReason,
    compute_sell_economics,
    validate_sell,
)
from engine.trading.risk_manager import RiskManager
from research.analysis.performance_analyzer import (
    PerformanceAnalyzer,
    annual_returns,
    curve_metrics,
    trade_metrics,
)
from research.optimization import intraday_validation
from research.optimization.search_strategies import BayesianSearch, GridSearch, SearchStrategy
from research.strategies.size_calculators import SizingStrategy
from research.strategies.sizing_indicators import WilderRSI

logger = logging.getLogger("Optimizer")

# NOTE ON WHY THIS IS A BOOL AND NOT A SENTINEL OBJECT.
# None is a real value for the implied-vol series ("no file configured, or
# it failed to load"), so it cannot also mean "not yet attempted". The
# obvious fix -- a module-level `_UNLOADED = object()` compared with `is`
# -- is WRONG here and was caught by
# test_error_isolation_holds_across_process_boundaries: this controller is
# pickled to worker processes, and pickle rebuilds a bare object() as a
# NEW instance, so `is _UNLOADED` is False in the worker. The sentinel
# itself was then returned as the series and every parallel combination
# failed. A bool pickles by value and has no identity to lose.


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


def _resolve_search_strategy(
    search_strategy,
    grid_steps,
    profit_targets,
    strategy_params_grid,
    rank_by,
    search_seed,
    search_direction="maximize",
) -> SearchStrategy:
    """Task 5.3. None/"grid" -> GridSearch (today's exact exhaustive
    behavior). "bayesian" -> BayesianSearch over the same discrete
    space. An already-constructed SearchStrategy is used as-is,
    letting a caller configure e.g. BayesianSearch's own n_trials
    directly rather than being forced into the default (full
    combination count) budget."""
    if search_strategy is None or search_strategy == "grid":
        return GridSearch(grid_steps, profit_targets, strategy_params_grid)
    if search_strategy == "bayesian":
        return BayesianSearch(
            grid_steps,
            profit_targets,
            strategy_params_grid,
            rank_by=rank_by,
            direction=search_direction,
            seed=search_seed,
        )
    if isinstance(search_strategy, SearchStrategy):
        return search_strategy
    raise ConfigurationError(
        f"search_strategy must be None, 'grid', 'bayesian', or a SearchStrategy instance, got {search_strategy!r}"
    )


def _validate_fill_model(fill_model: str, intrabar_priority: str) -> None:
    """Range-check the fill-model pair. Module-level so run_sweep can
    front-load it (before any combination runs) and _simulate_single
    can enforce it for direct callers, without two copies of the
    rules."""
    if fill_model not in ("close", "intrabar"):
        raise ConfigurationError(f"fill_model must be 'close' or 'intrabar', got {fill_model!r}")
    if intrabar_priority not in ("sell_first", "buy_first"):
        raise ConfigurationError(
            f"intrabar_priority must be 'sell_first' or 'buy_first', got {intrabar_priority!r}"
        )
    if fill_model == "intrabar" and intrabar_priority == "buy_first":
        # Raised rather than silently ignored. _simulate_single evaluates
        # harvest-before-buy in fixed source order (the canonical
        # execution sequence), so honoring "buy_first" would mean
        # reordering the two phases -- a real change to a loop the whole
        # suite pins, not a flag read. Accepting the value and then not
        # applying it would be the worse failure: a config that says one
        # thing and does another.
        # OptimizationController.validate_finalists_intraday ->
        # intraday_validation.simulate_single_intraday does support
        # buy_first today, for the finalist replay pass.
        raise ConfigurationError(
            "fill_model='intrabar' currently supports intrabar_priority='sell_first' only "
            "(got 'buy_first'). Use validate_finalists_intraday for a buy_first replay."
        )


def _validate_intrabar_fill(intrabar_fill: str) -> None:
    """See engine.core.config.ExecutionConfig.intrabar_fill."""
    if intrabar_fill not in INTRABAR_FILL_MODES:
        raise ConfigurationError(
            f"intrabar_fill must be one of {INTRABAR_FILL_MODES}, got {intrabar_fill!r}"
        )


def _validate_warm_up(warm_up_daily: pd.DataFrame | None, data: pd.DataFrame) -> None:
    """See run_sweep's warm_up_daily. History that reaches past the data's
    first session would be observed out of order -- a later session
    replayed before an earlier one -- which corrupts the state silently."""
    if warm_up_daily is None or warm_up_daily.empty or data.empty:
        return
    last, first = warm_up_daily.index.max().date(), data.index[0].date()
    if last > first:
        raise ConfigurationError(
            f"warm_up_daily runs to {last}, past the data's first session {first}: it may "
            "hold only the sessions before the run"
        )


_NO_SUPERSEDES: frozenset = frozenset()


def risk_identity(risk_manager) -> dict:
    """The risk section and the risk report schedule as part of a result's
    identity (docs/daily_risk_report_plan.md, "Engine support for a
    schedule"). split_row hashes a key it does not know as a parameter, so
    two runs that differ only in risk no longer collide as one simulation
    -- the failure the execution flags above were added for. Only what is
    SET is written: a run with no risk limits and no schedule keeps the
    exact row, and hash, it always had."""
    if risk_manager is None:
        return {}
    out: dict = {}
    if getattr(risk_manager, "max_concurrent_lots", None) is not None:
        out["risk_max_concurrent_lots"] = risk_manager.max_concurrent_lots
    if getattr(risk_manager, "max_total_exposure_pct", None) is not None:
        out["risk_max_total_exposure"] = risk_manager.max_total_exposure_pct
    if getattr(risk_manager, "dd_exposure_start", None) is not None:
        out["risk_dd_exposure_start"] = risk_manager.dd_exposure_start
        out["risk_dd_exposure_full"] = risk_manager.dd_exposure_full
        out["risk_dd_exposure_floor_pct"] = risk_manager.dd_exposure_floor_pct
    schedule = getattr(risk_manager, "overlay", None)
    if schedule is not None and len(schedule):
        overlays = [overlay for _session, overlay in schedule.items()]
        out["risk_overlay_schedule"] = schedule.content_hash()[:16]
        out["risk_overlay_mapping"] = ",".join(sorted({o.mapping_id or "none" for o in overlays}))
        out["risk_overlay_mode"] = ",".join(sorted({o.mode for o in overlays}))
    return out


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


def _strategy_name(strategy_class) -> str:
    """Human-readable name for whatever run_sweep was handed.

    Deliberately not `strategy_class.__name__`. Despite the parameter
    name, run_sweep's contract is "a callable that constructs a
    strategy", and tests legitimately pass factory OBJECTS -- which
    have no __name__. Falling back to the callable's type keeps those
    call sites working and still yields something identifiable.
    """
    return getattr(strategy_class, "__name__", None) or type(strategy_class).__name__


def _run_one_combination(
    controller: "OptimizationController",
    step: float,
    target: float,
    strategy_class: type[SizingStrategy],
    params: dict,
    symbol: str,
    initial_cash: float,
    cost_model: TransactionCostModel,
    risk_manager: RiskManager,
    on_flat_reentry: str,
    fill_model: str = "close",
    intrabar_priority: str = "sell_first",
    enforce_no_loss: bool = True,
    allow_signal_exit: bool = False,
    settlement_days: int = 0,
    cash_yield_pct: float | None = 0.0,
    intrabar_fill: str = "level",
    warm_up_daily: pd.DataFrame | None = None,
):
    """
    Task 4.5. Module-level (not a method) so it, and everything passed
    to it, is picklable for ProcessPoolExecutor when n_jobs > 1 --
    controller (wraps only self.data, a DataFrame), strategy_class,
    and params must all be picklable for that path to work at all.

    Same per-combination try/except isolation (Task 4.4) whether
    called from the sequential loop or a worker process, so behavior
    can't drift between the two paths. Does NOT log the per-iteration
    "Evaluating..." debug line itself -- that stays in run_sweep, in
    the main process only, so subprocess logging setup/noise (an
    explicit concern this task raises) is never a question: worker
    processes only ever log on failure (logger.error below), and even
    that's best-effort, since a freshly spawned process doesn't
    inherit the parent's logging handlers without extra setup this
    task doesn't ask for -- the functional guarantee (an isolated
    failure becomes a returned {"error": ...} row) holds either way,
    independent of whether that log line is actually visible anywhere.

    Returns (result_row, simulation_result) -- simulation_result is
    None on failure (Task 4.6's return_full_results needs the full
    SimulationResult, not just the flattened row, and re-running to
    get it separately would double the work and risk it disagreeing
    with the row that was already reported).
    """
    try:
        sizing_engine = strategy_class(**params)
        # BayesianDualScaleSizing's target_return is a SEPARATE value
        # from `target` (this combination's real profit_target/exit
        # price) -- its own module docstring already called the
        # mismatch case out as "a silent modelling error" but nothing
        # anywhere enforced it: grepped optimization_controller.py,
        # decision_cycle.py, and config.py, zero cross-checks existed.
        # A sweep varying grid.profit_targets with target_return fixed
        # in strategy_params would silently run every combination but
        # one with a posterior confidently estimating the probability
        # of hitting the WRONG number, and every metric it produced
        # would look completely ordinary. Checked here via getattr,
        # not an isinstance check, so this generalizes to any future
        # strategy that declares the same convention without this
        # function needing to know its type.
        declared_target = getattr(sizing_engine, "target_return", None)
        mismatch_allowed = getattr(sizing_engine, "allow_target_return_mismatch", False)
        if declared_target is not None and declared_target != target and not mismatch_allowed:
            raise ConfigurationError(
                f"{_strategy_name(strategy_class)}'s target_return={declared_target} does not "
                f"match this combination's profit_target={target}. The posterior estimates "
                "P(reach target_return within horizon), so a mismatch means it is confidently "
                "answering a different question than the one being traded -- see "
                "BayesianDualScaleSizing's own module docstring. Set target_return to mirror "
                "grid.profit_targets, or pass allow_target_return_mismatch=True to confirm the "
                "mismatch is deliberate."
            )
        # The identical failure mode, one level up: MLReachabilitySizing
        # is trained on ONE ticker's price history (research/ml/
        # reachability_sizing.py's own module docstring), and
        # strategy_params has no per-run ticker field to keep in sync
        # with `symbol` -- the sizing-model dropdown always submits a
        # fixed committed default (ParameterForm.tsx never edits
        # strategy_params), so WHICH id was picked is the only thing
        # that could disagree with which fund is actually running.
        # getattr, not isinstance, for the same reason as above: this
        # generalizes to any future per-instrument model without this
        # function needing to import its type.
        declared_ticker = getattr(sizing_engine, "ticker", None)
        if declared_ticker is not None and declared_ticker != symbol:
            raise ConfigurationError(
                f"{_strategy_name(strategy_class)} was trained on {declared_ticker}, not "
                f"{symbol}. It would be confidently scoring a ticker's price action against a "
                f"different instrument's bars. Pick the sizing model that matches the fund "
                f"being simulated (e.g. ml_reachability_cowz for COWZ)."
            )
        # A strategy whose state needs more history than the run window
        # holds (UltimateSizing's volatility regime: ~250 sessions) is
        # handed the sessions before the window. Duck-typed like
        # target_return and ticker above, so this module never imports a
        # strategy type. Recorded in the row because a warmed run is a
        # different simulation from a cold one: split_row hashes a key it
        # does not know as a parameter, which keeps the two apart.
        warmed = {}
        warm_up = getattr(sizing_engine, "warm_up", None)
        if warm_up_daily is not None and callable(warm_up):
            warmed["warm_up_sessions"] = warm_up(warm_up_daily)
        result = controller._simulate_single(
            step=step,
            target=target,
            strategy_instance=sizing_engine,
            symbol=symbol,
            initial_cash=initial_cash,
            cost_model=cost_model,
            risk_manager=risk_manager,
            on_flat_reentry=on_flat_reentry,
            fill_model=fill_model,
            enforce_no_loss=enforce_no_loss,
            allow_signal_exit=allow_signal_exit,
            settlement_days=settlement_days,
            intrabar_priority=intrabar_priority,
            cash_yield_pct=cash_yield_pct,
            intrabar_fill=intrabar_fill,
        )
        # Strategy is identified by name rather than by the config's
        # strategy_id, because run_sweep takes a callable and never
        # sees the id -- and a row naming something the reader can go
        # look at beats one naming a registry key. It matters at all
        # only now that more than one sizing strategy exists: results
        # from different strategies were previously indistinguishable
        # once combined.
        identity = {"Strategy": _strategy_name(strategy_class)}
        # engine.warehouse.hashing.EXECUTION_FLAG_FIELDS names these 8
        # keys as part of a simulation's dedup identity, and
        # DuckDBResultSink.split_row() pulls them out of exactly this
        # row -- omitting them here (as this row always did before) left
        # every warehouse-recorded simulation hashing as if execution
        # were always {}, so two runs differing only in e.g. fill_model
        # silently collided as "the same simulation, already recorded."
        execution_flags = {
            "symbol": symbol,
            "initial_cash": initial_cash,
            "fill_model": fill_model,
            "intrabar_priority": intrabar_priority,
            "on_flat_reentry": on_flat_reentry,
            "enforce_no_loss": enforce_no_loss,
            "allow_signal_exit": allow_signal_exit,
            "settlement_days": settlement_days,
            "cash_yield_pct": cash_yield_pct,
            "intrabar_fill": intrabar_fill,
        }
        result_row = {
            "Grid Step": step,
            "Profit Target": target,
            **identity,
            **params,
            **warmed,
            **execution_flags,
            **risk_identity(risk_manager),
            **result.metrics,
        }
        return result_row, result
    except Exception as e:
        logger.error(f"Combination failed: step={step} target={target} params={params}: {e}")
        return {
            "Grid Step": step,
            "Profit Target": target,
            "Strategy": _strategy_name(strategy_class),
            **params,
            "symbol": symbol,
            "initial_cash": initial_cash,
            "fill_model": fill_model,
            "intrabar_priority": intrabar_priority,
            "on_flat_reentry": on_flat_reentry,
            "enforce_no_loss": enforce_no_loss,
            "allow_signal_exit": allow_signal_exit,
            "settlement_days": settlement_days,
            "cash_yield_pct": cash_yield_pct,
            "intrabar_fill": intrabar_fill,
            "error": str(e),
        }, None


def _lost_combination_row(suggestion: dict, task_args: tuple, exc: BaseException) -> dict:
    """The error row of a configuration whose worker died twice (see
    OptimizationController._run_on_shared_pool): the same shape as
    _run_one_combination's own failure row."""
    (
        strategy_class,
        symbol,
        initial_cash,
        _cost_model,
        _risk_manager,
        on_flat_reentry,
        fill_model,
        intrabar_priority,
        enforce_no_loss,
        allow_signal_exit,
        settlement_days,
        cash_yield_pct,
        intrabar_fill,
        _warm_up_daily,
    ) = task_args
    return {
        "Grid Step": suggestion["grid_step"],
        "Profit Target": suggestion["profit_target"],
        "Strategy": _strategy_name(strategy_class),
        **suggestion["strategy_params"],
        "symbol": symbol,
        "initial_cash": initial_cash,
        "fill_model": fill_model,
        "intrabar_priority": intrabar_priority,
        "on_flat_reentry": on_flat_reentry,
        "enforce_no_loss": enforce_no_loss,
        "allow_signal_exit": allow_signal_exit,
        "settlement_days": settlement_days,
        "cash_yield_pct": cash_yield_pct,
        "intrabar_fill": intrabar_fill,
        "error": f"its worker process died twice ({exc!r}); out of memory is the likely cause",
    }


class OptimizationController:
    """Runs parameter sweeps of the grid strategy over one historical dataset.

    The dataset is validated once at construction and then held immutable
    for the controller's lifetime, so every combination in a sweep is
    scored against identical data.
    """

    def __init__(self, historical_data: pd.DataFrame, implied_vol_path: str | None = None):
        """Validate and retain the historical dataset.

        Validation happens here rather than at sweep time so malformed
        data fails immediately, before any combination runs. Raises
        DataValidationError (Task 2.1) on empty, non-finite,
        non-positive, unsorted, or duplicate-timestamped input.

        implied_vol_path is optional and defaults to None, which yields
        an all-zero implied-vol signal -- an exact no-op, so every
        existing caller and recorded result is unaffected. See
        src/implied_vol_signal.py.
        """
        data_validation.validate(historical_data)
        self.data = historical_data
        self.implied_vol_path = implied_vol_path
        # Computed lazily, once per controller, and reused by every
        # combination in a sweep -- see _fomc_flags. Doing the Eastern
        # conversion per bar per combination meant 1.03M timezone
        # conversions x however many combinations the sweep runs.
        self._fomc_flags_cache = None
        self._earnings_flags_cache = None
        self._eastern_dates_cache = None
        self._eastern_index_cache = None
        self._minutes_since_open_cache = None
        self._event_intensity_cache = None
        self._minutes_to_event_cache = None
        self._implied_vol_change_cache = None
        self._implied_vol_series_cache = None
        self._implied_vol_series_loaded = False
        # Same split as implied vol just above: the loaded series is
        # tens of KB (one row per calendar day since 2000, not per bar)
        # and stays out of _DERIVED_CACHES; the per-bar array it expands
        # into is the thing that must not ship on every task.
        self._smart_cash_yield_series_cache = None
        self._smart_cash_yield_series_loaded = False
        self._smart_cash_yield_pct_cache = None
        # A handful of scalars, not one-per-bar -- deliberately NOT in
        # _DERIVED_CACHES below. It costs nothing to ship to a worker and
        # recomputing it there would still need self.data["close"]'s
        # cummax(), which is not free either.
        self._buy_hold_cache = None
        logger.info(
            f"OptimizationController initialized with historical dataset length: {len(historical_data)}"
        )

    # Every per-bar cache below is DERIVED from self.data and is one
    # element per bar -- five of them, at 1.03M bars on the real dataset.
    _DERIVED_CACHES = (
        "_fomc_flags_cache",
        "_earnings_flags_cache",
        "_eastern_dates_cache",
        "_eastern_index_cache",
        "_minutes_since_open_cache",
        "_event_intensity_cache",
        "_minutes_to_event_cache",
        "_implied_vol_change_cache",
        "_smart_cash_yield_pct_cache",
    )

    def __getstate__(self):
        """Drop the derived per-bar caches before pickling.

        This object is sent to a worker on EVERY task submission when
        n_jobs > 1, so anything on it is paid for per combination, not
        once. The caches exist to avoid recomputing an Eastern-time
        conversion per bar per combination -- they were never meant to
        be shipped.

        Measured: warming them inflated the pickle by 48% on a 2,000-bar
        fixture, and they scale one-for-one with bar count, so on the
        1.03M-bar dataset they dwarf the DataFrame they were derived
        from. That is a pure loss -- the receiving worker unpickles a
        FRESH controller per task and would rebuild them lazily anyway,
        so transferring them buys nothing and costs the transfer.

        Caught by test_n_jobs_shows_a_real_speedup_on_a_large_sweep,
        which measures sequential against parallel on the same
        controller: the sequential leg warms the caches, and the
        parallel leg then pays to ship them.
        """
        state = self.__dict__.copy()
        for name in self._DERIVED_CACHES:
            state[name] = None
        return state

    @property
    def _fomc_flags(self):
        """Per-bar FOMC-decision-day flags for this controller's data.

        Vectorized and cached rather than calling
        fomc_calendar.is_fomc_day_at() per bar: the dataset is
        immutable for the controller's lifetime, so the Eastern-date
        conversion is done once for the whole index and every
        combination in a sweep reuses it. Profiled at ~0.55s per
        combination before caching -- trivial once, meaningful when
        multiplied by a sweep's combination count.

        Uses the same conversion the scalar helper documents (naive
        index treated as UTC, matched on the Eastern calendar date), so
        the two cannot disagree; engine/tests/test_fomc_calendar.py pins
        the scalar semantics and an integration test pins that this
        path agrees with it.
        """
        if self._fomc_flags_cache is None:
            self._fomc_flags_cache = [d in FOMC_DECISION_DATES for d in self._eastern_dates]
        return self._fomc_flags_cache

    @property
    def _buy_hold(self):
        """Buy-and-hold on this controller's own data: the bar every
        grid/harvest strategy should be measured against, since a book
        that never traded is always a possible "strategy".

        Depends only on self.data, not on any per-combination parameter,
        so it is computed once here and reused by every combination in a
        sweep -- exactly the reasoning _fomc_flags documents. Mirrors
        tools/stage4_leverage.py's buy_and_hold(): raw close, no
        dividend adjustment (matching this project's own data feed), and
        the same growth/years CAGR formula _simulate_single uses on
        equity, applied to price instead.
        """
        if self._buy_hold_cache is None:
            close = self.data["close"]
            start_price = float(close.iloc[0])
            end_price = float(close.iloc[-1])
            span_days = (close.index[-1] - close.index[0]).days
            years = span_days / 365.25 if span_days > 0 else 0.0
            growth = end_price / start_price if start_price else 0.0
            if years > 0.0 and growth > 0.0:
                cagr_pct = ((growth ** (1.0 / years)) - 1.0) * 100.0
            else:
                cagr_pct = -100.0 if growth <= 0.0 else 0.0
            # Same peak-to-trough measure as the strategy's own Max
            # Drawdown %, computed on price rather than equity.
            max_drawdown_pct = abs(float((close / close.cummax() - 1.0).min())) * 100.0
            self._buy_hold_cache = {
                "Buy-Hold CAGR %": cagr_pct,
                "Buy-Hold Return %": (growth - 1.0) * 100.0,
                "Buy-Hold Max Drawdown %": max_drawdown_pct,
            }
        return self._buy_hold_cache

    @property
    def _eastern_index(self):
        """This controller's index converted to Eastern, once.

        Everything time-derived hangs off this: the two calendars need
        the DATE, the intraday profile needs the MINUTE. Converting
        separately for each would repeat the ~0.55s-per-combination cost
        _fomc_flags documents, three times over, for identical results.
        """
        if self._eastern_index_cache is None:
            index = self.data.index
            if getattr(index, "tz", None) is None:
                index = index.tz_localize("UTC")
            self._eastern_index_cache = index.tz_convert(_EASTERN_TZ)
        return self._eastern_index_cache

    def _overlays_by_bar(self, schedule: OverlaySchedule | None) -> list | None:
        """Each bar's ENFORCED risk report overlay (None where its session
        has none), from `schedule` -- looked up once per session. None when
        there is no schedule or nothing in it is enforced: the bar loop then
        runs exactly as it did before reports existed."""
        if schedule is None or not len(schedule):
            return None
        by_session: dict = {}
        for session, overlay in schedule.items():
            if overlay.enforced and overlay.changes_trading:
                by_session[session] = overlay
        if not by_session:
            return None
        return [by_session.get(day) for day in self._eastern_dates]

    @property
    def _eastern_dates(self):
        """Per-bar Eastern calendar dates for this controller's data.

        Factored out of _fomc_flags once a SECOND calendar
        (earnings_calendar) needed the same conversion. Now derived from
        the shared _eastern_index rather than converting again.
        """
        if self._eastern_dates_cache is None:
            self._eastern_dates_cache = self._eastern_index.date
        return self._eastern_dates_cache

    @property
    def _minutes_since_open(self):
        """Per-bar minutes since 09:30 Eastern, -1 outside the session.

        Vectorized rather than calling intraday_profile.minutes_since_open
        per bar, for the same reason the calendar flags are: this is
        1.03M lookups per combination otherwise. Uses the same Eastern
        conversion and the same 0-389 window as the scalar helper, so
        backtest and live cannot disagree about which minute a bar is.
        """
        if self._minutes_since_open_cache is None:
            eastern = self._eastern_index
            offset = eastern.hour * 60 + eastern.minute - _SESSION_OPEN_MINUTE
            self._minutes_since_open_cache = [
                int(m) if 0 <= m < _SESSION_MINUTES else -1 for m in offset
            ]
        return self._minutes_since_open_cache

    @property
    def _earnings_flags(self):
        """Per-bar mega-cap-earnings-reaction-day flags, cached exactly
        as _fomc_flags is and matching src/earnings_calendar.py's scalar
        semantics.

        Note these flags mark the session that TRADES the reaction, not
        the announcement date -- see that module's docstring for the
        measurement behind that distinction.
        """
        if self._earnings_flags_cache is None:
            self._earnings_flags_cache = [d in EARNINGS_REACTION_DATES for d in self._eastern_dates]
        return self._earnings_flags_cache

    def _load_event_table(self):
        """The minute-precision event table, or None if it is not built.

        data/earnings_releases_derived.csv (src/event_calendar.py's
        source) is a generated artifact, not a committed one -- a fresh
        checkout that has not run tools/build_earnings_calendar.py lacks it.
        Falling back to "no events" rather than raising keeps a sweep
        runnable without it: every strategy's weighted_event_boost_
        multiplier defaults to 1.0, so an all-zero event_intensity array
        changes nothing regardless.
        """
        try:
            from engine.data.event_calendar import EarningsEventTable

            return EarningsEventTable.from_csv()
        except (FileNotFoundError, DataValidationError):
            return None

    @property
    def _event_intensity(self):
        """Per-bar weighted event-intensity, cached exactly as
        _fomc_flags is. See src/event_calendar.py."""
        if self._event_intensity_cache is None:
            table = self._load_event_table()
            if table is None:
                self._event_intensity_cache = [0.0] * len(self.data)
                self._minutes_to_event_cache = [-1.0] * len(self.data)
            else:
                intensity, minutes = table.vectorized(self.data.index)
                self._event_intensity_cache = intensity
                self._minutes_to_event_cache = minutes
        return self._event_intensity_cache

    @property
    def _minutes_to_event(self):
        """Companion array to _event_intensity -- populated by the same
        call, so this triggers that computation if it has not run yet."""
        if self._minutes_to_event_cache is None:
            self._event_intensity  # noqa: B018 -- populates both caches
        return self._minutes_to_event_cache

    @property
    def _implied_vol_series(self):
        """The session-change series itself -- SMALL, and deliberately
        NOT in _DERIVED_CACHES so it survives pickling.

        Splitting this from the per-bar array below is a measured
        optimisation, not tidiness. Building it parses a 69MB minute CSV
        to produce ~2,680 session values:

            build from CSV          3.27s     <- was repeated per task
            join onto 2.56M bars    0.07s     <- genuinely per-controller
            the series pickles to  42.5 KB
            the per-bar array      20.5 MB

        __getstate__ ships this object on EVERY task submission, so the
        first version -- which put the series behind the same cache as
        the array -- re-read 69MB per combination. That is 40s on a
        12-combo sweep and ~14 minutes on a 250-trial one, multiplied by
        worker count.

        42.5KB is the right thing to ship: the same order as
        data/earnings_releases_derived.csv (40KB), which the event table
        already re-reads per task without anyone minding. The 20.5MB
        array is the thing that must not be.
        """
        if not self._implied_vol_series_loaded:
            from engine.data.implied_vol_signal import load_implied_vol_change

            series = None
            if self.implied_vol_path:
                try:
                    series = load_implied_vol_change(self.implied_vol_path)
                except (FileNotFoundError, DataValidationError) as exc:
                    logger.warning(
                        f"Implied-vol series {self.implied_vol_path} unusable ({exc}); "
                        "continuing with no implied-vol signal."
                    )
            self._implied_vol_series_cache = series
            self._implied_vol_series_loaded = True
        return self._implied_vol_series_cache

    @property
    def _implied_vol_change(self):
        """Per-bar implied-vol session change, cached like _fomc_flags.

        Absent file -> all-zero, the same fallback _load_event_table
        takes and for the same reason: the consumer's exponent defaults
        to 0.0, so a zero array is an exact no-op and a sweep stays
        runnable on a checkout without the implied-vol data.
        """
        if self._implied_vol_change_cache is None:
            from engine.data.implied_vol_signal import changes_for_index

            self._implied_vol_change_cache = changes_for_index(
                self._implied_vol_series, self.data.index
            )
        return self._implied_vol_change_cache

    @property
    def _smart_cash_yield_series(self):
        """The EFFR-proxy series itself (see money_market_yield.py) --
        SMALL (one row per calendar day since 2000, not per bar) and
        deliberately NOT in _DERIVED_CACHES, same split _implied_vol_series
        documents above and for the identical reason: cheap to ship,
        and rebuilding it on a worker still means re-reading the CSV.

        None when data/external/fred_EFFR.csv was never fetched (a Pi, a
        shard, a fresh clone) -- smart_cash_yield_pct_for_index's own
        FLOOR_PCT fallback handles that, so a sweep stays runnable
        without this data exactly like the implied-vol signal does.
        """
        if not self._smart_cash_yield_series_loaded:
            from research.ml.sources import default_directory
            from research.optimization.money_market_yield import (
                load_money_market_yield_history,
            )

            series = None
            path = default_directory() / "fred_EFFR.csv"
            if path.exists():
                try:
                    series = load_money_market_yield_history(path)
                except (FileNotFoundError, DataValidationError) as exc:
                    logger.warning(
                        f"Money-market yield history {path} unusable ({exc}); "
                        "continuing with the smart-default floor rate."
                    )
            self._smart_cash_yield_series_cache = series
            self._smart_cash_yield_series_loaded = True
        return self._smart_cash_yield_series_cache

    @property
    def _smart_cash_yield_pct(self):
        """Per-bar smart-default annual cash yield (percentage points),
        cached like _fomc_flags -- see money_market_yield.py for the
        EFFR-minus-expense-ratio-with-a-floor computation this wraps."""
        if self._smart_cash_yield_pct_cache is None:
            from research.optimization.money_market_yield import (
                smart_cash_yield_pct_for_index,
            )

            self._smart_cash_yield_pct_cache = smart_cash_yield_pct_for_index(
                self._smart_cash_yield_series, self.data.index
            )
        return self._smart_cash_yield_pct_cache

    def _simulate_single(
        self,
        step: float,
        target: float,
        strategy_instance: SizingStrategy,
        symbol: str,
        initial_cash: float,
        cost_model: TransactionCostModel,
        risk_manager: RiskManager,
        on_flat_reentry: str = "stale_reference",
        fill_model: str = "close",
        intrabar_priority: str = "sell_first",
        enforce_no_loss: bool = True,
        allow_signal_exit: bool = False,
        settlement_days: int = 0,
        cash_yield_pct: float | None = 0.0,
        intrabar_fill: str = "level",
    ) -> SimulationResult:
        """
        Task 4.1. One isolated combination: fresh AssetLotLedger and
        OrderManagementSystem every call, no state leaks between calls.
        strategy_instance is already-constructed (run_sweep instantiates
        it per combination, same as before extraction).

        on_flat_reentry isn't in Task 4.1's illustrative signature but is
        pre-existing behavior (Task 3.3) this extraction must preserve
        unchanged, per this task's own Non-goals ("this task extracts
        and unifies existing behavior -- it does not change ... logic").
        Threaded through as an extra parameter rather than dropped.

        --------------------------------------------------------------
        fill_model: "close" (default) or "intrabar".

        "close" is the original, unchanged behavior: a sell needs the
        bar's CLOSE at or above the lot's target, a buy needs the CLOSE
        at or below the trigger level, and a buy fills at the close.
        Every pre-existing caller and config gets exactly this, which is
        what tests/fixtures/regression_baseline.py pins.

        "intrabar" models the resting LIMIT orders a grid strategy
        actually works by: a level that the bar TOUCHED (high >= sell
        target, or low <= buy trigger) fills, and it fills AT that
        level, not at the close. Measured on this repo's 10-year TQQQ
        minute data, the close-only model sees roughly HALF the fills
        the touch model does -- 1.83x-1.91x fewer, consistently across
        every threshold from 3bps to 50bps -- because median intrabar
        range (14.5bps) is more than double median close-to-close
        movement (6.8bps). For a strategy harvesting bps-scale moves
        that difference is not a refinement, it is most of the
        behavior.

        This mirrors the fill convention src/intraday_validation.py
        established for its opt-in replay pass (fill at the touched
        level, not at high/low/close), so the two agree. Unlike that
        module, this path routes through decision_cycle and the real
        RiskManager, and asks the strategy for its own trigger LEVEL
        (SizingStrategy._grid_trigger_level) rather than assuming the
        default last_buy_price*(1-step) formula -- which that module
        hardcodes and which is wrong for any strategy that overrides
        the trigger.

        intrabar_priority ("sell_first" default / "buy_first") decides
        the order on bars where BOTH a sell target and a buy trigger
        were touched and OHLC alone cannot establish which came first
        -- 14.5% of bars on this dataset at representative thresholds,
        so not a rare tie-break. Ignored entirely when
        fill_model="close" (a close is a single price; no ambiguity
        exists). Same contract and default as intraday_validation's.
        """
        _validate_fill_model(fill_model, intrabar_priority)
        _validate_intrabar_fill(intrabar_fill)
        if fill_model == "intrabar" and intrabar_fill == "causal":
            # The level for bar t is compared with bar t's LOW below, so it
            # may only use bars before t -- see ExecutionConfig.intrabar_fill.
            strategy_instance.use_prior_bar_trigger(True)
        ledger = AssetLotLedger()
        # mode="SIMULATION" stays a bare string here (Task 4.3): a Mode
        # enum would live in src/order_management_system.py, which isn't
        # in this task's Files touched -- noted as a follow-up dependent
        # on that file, per Task 4.3's own alternative wording, rather
        # than extended here.
        oms = OrderManagementSystem(mode="SIMULATION")

        # Task 4.10: one store per combination run -- in-process is
        # sufficient for SIMULATION mode per that task's own wording
        # ("bounded by the run's lifetime, no restart to survive").
        # See src/idempotency.py's docstring for the full ID-scheme
        # contract (shared with Tasks 7.4/7.14).
        event_store = ProcessedEventStore()

        # Task 4.6: opt-in trade blotter / equity curve capture.
        blotter_records = []
        # RSI FOR REPORTING ONLY, WHICH IS WHY IT IS NOT ON MarketContext.
        #
        # `rsi_at_entry` is a column the UI filters executions by ("show
        # trades entered under 30"). Putting RSI on MarketContext would
        # instead make it available to every STRATEGY, which is a
        # behaviour change gated by test_task_7_9_macro_signals_discovery
        # and would need the four-part discovery block plus all four
        # construction sites. A blotter column needs none of that: it
        # describes what the market looked like when a fill happened and
        # nothing reads it back.
        #
        # WilderRSI is the same class RsiMomentumSizing uses -- a second
        # implementation would be free to disagree with the one the
        # strategy trades on, and then the filter would be describing a
        # different indicator than the chart it filters.
        rsi_tracker = WilderRSI(period=14)
        rsi_value: float | None = None
        # Boxed in a list because _apply_sell_fill is a closure that has
        # to MUTATE this, and it binds its per-iteration values as
        # default arguments -- a plain int would be rebound locally and
        # the count would stay zero. Incremented inside that closure, not
        # at the call site, so a de-duplicated fill event (Task 4.10's
        # apply_once) cannot count one exit twice.
        signal_exit_count = [0]
        equity_curve_timestamps = []
        equity_curve_values = []

        start_price = self.data["close"].iloc[0]
        state = BacktestState(initial_cash=initial_cash, start_price=start_price)

        # Task 7.5: the previous bar's close, fed to the cost model so
        # volatility-aware slippage can scale by this bar's move. None
        # on the first bar (no previous close exists) --
        # DynamicSlippageModel falls back to base_bps in that case.
        prev_close = None
        # None means SMART: look up the real historical rate per day
        # (money_market_yield.py's EFFR-proxy) instead of one fixed
        # number for the whole run -- see _smart_cash_yield_pct. 0.0 (the
        # default parameter here, matching every other flag in this
        # function) means the feature is off entirely, which makes
        # cash_yield_active False, so the day-boundary block below never
        # runs and this path costs nothing beyond the one comparison per
        # bar. A plain nonzero float is the explicit-override case,
        # unchanged from before this smart mode existed: compounded into
        # a daily rate once, outside the loop, since ** is not something
        # to pay per bar for a value that never changes mid-run.
        smart_cash_yield = cash_yield_pct is None
        cash_yield_active = smart_cash_yield or cash_yield_pct != 0.0
        daily_cash_yield_rate = (
            (1.0 + cash_yield_pct) ** (1.0 / 365.0) - 1.0
            if cash_yield_active and not smart_cash_yield
            else 0.0
        )
        # Only built when actually needed: this triggers loading and
        # expanding the EFFR-proxy series to one value per bar
        # (self._smart_cash_yield_pct), which a fixed-override or
        # feature-off run has no reason to pay for.
        smart_cash_yield_pct_by_bar = self._smart_cash_yield_pct if smart_cash_yield else None
        fomc_flags = self._fomc_flags
        earnings_flags = self._earnings_flags
        minute_flags = self._minutes_since_open
        event_intensity = self._event_intensity
        minutes_to_event = self._minutes_to_event
        implied_vol_change = self._implied_vol_change
        # THE NIGHTLY RISK REPORT (docs/daily_risk_report_plan.md): an
        # enforced overlay per session, from the RiskManager's schedule --
        # read once per session, not per bar. No schedule, or an advisory
        # one, leaves every bar exactly as before: the step is the
        # combination's, the context supersedes nothing, the clamp is today's.
        overlay_of_bar = self._overlays_by_bar(getattr(risk_manager, "overlay", None))
        overlay_stats = _OverlayStats() if overlay_of_bar is not None else None

        for bar_index, row in enumerate(self.data.itertuples()):
            timestamp = row.Index
            current_price = row.close
            # Updated at the TOP of the bar, so a fill recorded later in
            # this same iteration reports the RSI as of the bar it
            # executed on rather than the previous one. None until the
            # 14-period window seeds, which is honest: an unseeded RSI is
            # a partial average, and this project has already been caught
            # once trading a moving average that had not warmed up.
            rsi_value = rsi_tracker.update(current_price)

            # SESSION BOUNDARY, for T+N settlement AND money-market
            # accrual. Guarded on the flags so the default path (both
            # off) pays one boolean check per bar rather than a date
            # extraction over ~1M bars -- the same discipline
            # wants_lot_retargeting exists for.
            #
            # Counts CALENDAR days present in the data, not sessions in
            # the exchange sense. On a continuous minute series those are
            # the same thing for settlement purposes: what matters is
            # that a sale on one trading day is spendable on the next
            # one, and a day absent from the data cannot host a trade.
            # Interest for one day makes the same assumption: a day
            # absent from the data (a weekend, a holiday) still elapses
            # in the real account, but this only ever prices what the
            # DATA can see, same as everything else here.
            if settlement_days > 0 or cash_yield_active:
                day = timestamp.toordinal()
                if day != state.session:
                    if cash_yield_active:
                        if smart_cash_yield_pct_by_bar is not None:
                            annual_pct = smart_cash_yield_pct_by_bar[bar_index]
                            rate = (1.0 + annual_pct / 100.0) ** (1.0 / 365.0) - 1.0
                        else:
                            rate = daily_cash_yield_rate
                        state.accrue_daily_interest(rate)
                    state.advance_session(day)

            # Peaks/drawdown every bar (B3), before constructing context,
            # since MarketContext.equity/peak_equity/drawdown need this
            # bar's values.
            # price * total_shares, not sum(shares * price). Every lot is
            # the same symbol at the same bar, so the price is a common
            # factor, and the share total only changes on a fill. The
            # generator form profiled at 65% of runtime here -- 62.7M
            # steps over a ~522-lot book -- to compute a number that one
            # multiply gives. See AssetLotLedger.total_open_shares.
            open_assets_val = current_price * ledger.total_open_shares
            total_equity = state.cash + open_assets_val
            if total_equity > state.peak_equity:
                state.peak_equity = total_equity
            current_dd = (state.peak_equity - total_equity) / state.peak_equity
            if current_dd > state.max_drawdown:
                state.max_drawdown = current_dd

            bar_overlay = overlay_of_bar[bar_index] if overlay_of_bar is not None else None
            bar_step = session_step(step, bar_overlay) if bar_overlay is not None else step
            if overlay_stats is not None:
                overlay_stats.see(self._eastern_dates[bar_index], bar_overlay)
            context = MarketContext(
                timestamp=timestamp,
                open=row.open,
                high=row.high,
                low=row.low,
                close=current_price,
                cash=state.cash,
                equity=total_equity,
                peak_equity=state.peak_equity,
                drawdown=current_dd,
                open_lot_count=len(ledger.open_lots),
                bar_index=bar_index,
                is_macro_event_day=fomc_flags[bar_index],
                is_earnings_reaction_day=earnings_flags[bar_index],
                time_of_day_flag=minute_flags[bar_index],
                volume=float(getattr(row, "volume", 0.0) or 0.0),
                event_intensity=float(event_intensity[bar_index]),
                minutes_to_event=float(minutes_to_event[bar_index]),
                implied_vol_change=float(implied_vol_change[bar_index]),
                report_supersedes=(
                    bar_overlay.supersedes if bar_overlay is not None else _NO_SUPERSEDES
                ),
            )

            # Every bar, unconditionally -- B4. Routed through the shared
            # canonical decision cycle (Task 7.1) so live and backtest
            # provably call the same code, not two copies.
            decision_cycle.record_tick(strategy_instance, context)

            # Task 4.6: one equity-curve entry per bar, regardless of
            # trade activity, using the bar's start-of-bar equity
            # (matches context.equity's existing convention).
            equity_curve_timestamps.append(context.timestamp)
            equity_curve_values.append(context.equity)

            # Trailing exits, if the strategy implements them. No-op by
            # default, so a strategy that does not override
            # adjust_profit_target reproduces prior results exactly.
            decision_cycle.adjust_open_lot_targets(strategy_instance, ledger, context)

            # 1. Harvest target checks. Under "intrabar", a resting
            # limit sell fills if the bar's HIGH touched the target,
            # not only if the close finished above it; the fill price
            # is the target either way (oms.execute_sell below), so
            # only the trigger price differs between the two models.
            harvest_probe = context.price if fill_model == "close" else row.high
            marketable = ledger.get_marketable_lots(harvest_probe)

            # Signal exits, if the strategy asks for them AND config
            # permits. Empty on both defaults, so this reproduces prior
            # results exactly -- see decision_cycle.collect_liquidations
            # for why both conditions are required.
            #
            # Ordered FIRST and de-duplicated against the harvest so a
            # lot that is both condemned and marketable sells once. The
            # sale that fires is this one, at context.price rather than
            # at the target: a strategy saying "close this now" means
            # now, and letting the harvest win would silently convert a
            # signal exit into a price-contingent one that might never
            # fill on a later bar.
            liquidations = decision_cycle.collect_liquidations(
                strategy_instance,
                ledger,
                context,
                allow_signal_exit=allow_signal_exit,
                as_orders=True,
            )
            exits = [
                (order.lot, order.quantity, context.price, SellReason.SIGNAL_EXIT)
                for order in liquidations
            ]
            if liquidations:
                condemned = {order.lot.order_id for order in liquidations}
                marketable = [lot for lot in marketable if lot.order_id not in condemned]
            # How much of each marketable lot to sell: all of it unless the
            # strategy sells in tranches (SizingStrategy.harvest_quantity).
            harvest = decision_cycle.harvest_orders(strategy_instance, marketable, context)
            if fill_model == "intrabar" and intrabar_fill in ("open_or_level", "causal"):
                # The mirror of the buy side: a resting sell limit at the
                # target fills at the OPEN when the bar opens at or above it.
                exits.extend(
                    (
                        order.lot,
                        order.quantity,
                        max(order.lot.target_sell_price, row.open),
                        SellReason.PROFIT_TARGET,
                    )
                    for order in harvest
                )
            else:
                exits.extend(
                    (
                        order.lot,
                        order.quantity,
                        order.lot.target_sell_price,
                        SellReason.PROFIT_TARGET,
                    )
                    for order in harvest
                )

            for lot, sell_quantity, sell_price, sell_reason in exits:
                exec_res = oms.execute_sell(lot.symbol, sell_quantity, sell_price)
                if exec_res.get("status") != OrderStatus.FILLED:
                    logger.warning(
                        f"Sell not filled for lot {lot.order_id}: status={exec_res.get('status')}"
                    )
                    continue

                filled_qty = exec_res["filled_qty"]
                filled_price = exec_res["filled_avg_price"]

                # Task 7.15: the ONE no-loss guard. This block used to
                # carry its own copy of the net_sell_proceeds /
                # allocated_cost_basis comparison; it now calls the
                # canonical implementation so the two cannot drift.
                try:
                    economics = validate_sell(
                        lot,
                        filled_qty,
                        filled_price,
                        cost_model,
                        context=context,
                        prev_close=prev_close,
                        reason=sell_reason,
                    )
                except NoLossViolation:
                    if enforce_no_loss:
                        continue  # already logged by the guard
                    # Guard disabled via execution.enforce_no_loss=false.
                    # The sell proceeds, so the economics have to be
                    # recomputed without the raise. compute_sell_economics
                    # is the very formula validate_sell wraps -- it is
                    # exposed separately for exactly this case -- so the
                    # permitted path cannot drift from the guarded one.
                    economics = compute_sell_economics(
                        lot,
                        filled_qty,
                        filled_price,
                        cost_model,
                        context=context,
                        prev_close=prev_close,
                    )
                net_sell_proceeds = economics.net_sell_proceeds

                def _apply_sell_fill(
                    lot=lot,
                    sell_reason=sell_reason,
                    context=context,
                    net_sell_proceeds=net_sell_proceeds,
                    filled_price=filled_price,
                    filled_qty=filled_qty,
                    realized_pnl=economics.realized_pnl,
                    rsi_at_fill=rsi_value,
                ):
                    """Side effects of one confirmed sell, applied at most once.

                    Wrapped as a closure so ProcessedEventStore.apply_once
                    (Task 4.10) can guard it by order id -- a duplicated
                    fill event must not credit cash or close a lot twice.

                    Per-iteration values are bound as DEFAULT ARGUMENTS
                    rather than captured by reference. apply_once happens
                    to invoke this immediately, so late binding is not a
                    bug today -- but if it ever deferred or batched, a
                    free-variable capture would silently apply the wrong
                    lot's economics. Binding removes that failure mode
                    outright instead of relying on the caller's timing.
                    """
                    state.credit_sale(net_sell_proceeds, settlement_days)
                    if filled_qty >= lot.shares - SHARE_EPSILON:
                        ledger.close_lot(lot)  # the whole lot, booked as it always was
                    else:
                        # Part of the lot: the rest stays open at its cost basis.
                        ledger.close_lot(lot, sell_qty=filled_qty, execution_price=filled_price)
                    if sell_reason is SellReason.SIGNAL_EXIT:
                        signal_exit_count[0] += 1
                    blotter_records.append(
                        {
                            "timestamp": context.timestamp,
                            "side": "sell",
                            "price": filled_price,
                            "qty": filled_qty,
                            "equity": context.equity,
                            # IDENTITY. lot_id is the same id the lot's BUY
                            # row carries, which is the only thing that makes
                            # the two joinable -- and joining them is what a
                            # closed-cycle connector on a chart, an
                            # open-vs-closed filter, and any per-trade metric
                            # all require. Without it the blotter records that
                            # a sale happened but not which position it ended.
                            "lot_id": lot.order_id,
                            "ticker": symbol,
                            "bar_index": context.bar_index,
                            "rsi": rsi_at_fill,
                            "sell_reason": str(sell_reason),
                            # economics.realized_pnl, not
                            # (target - basis) * qty. A signal exit fills at
                            # the market and MAY be a loss; the target-based
                            # figure would report every trade as a winner.
                            "profit_realized": realized_pnl,
                        }
                    )
                    if len(ledger.open_lots) == 0 and on_flat_reentry == "reset_to_market":
                        state.last_buy_price = context.price

                event_store.apply_once(exec_res["id"], _apply_sell_fill, event_kind="sell_fill")

            # 2. Step purchase checks -- delegated to the shared canonical
            # decision cycle (Task 7.1), which live_execution.py also
            # calls, so the trigger/sizing/clamp sequence exists in
            # exactly one place. state.cash (not context.cash) is passed
            # deliberately: it reflects this same bar's harvest proceeds,
            # which have already landed by the time a buy is sized.
            #
            # Under "intrabar" the trigger is a TOUCH of the level by
            # the bar's low, and both sizing and the fill happen at
            # that level rather than at the close -- so the level is
            # asked of the strategy itself (_grid_trigger_level) and
            # passed through a context whose price is overridden to it.
            # dataclasses.replace because MarketContext is frozen.
            if fill_model == "close":
                buy_fill_price = context.price
                decision = decision_cycle.evaluate_grid_decision(
                    strategy_instance,
                    risk_manager,
                    context,
                    state.last_buy_price,
                    bar_step,
                    state.buying_power,
                )
            else:
                trigger_level = strategy_instance._grid_trigger_level(
                    context, state.last_buy_price, bar_step
                )
                buy_fill_price = trigger_level
                if intrabar_fill in ("open_or_level", "causal"):
                    # A resting buy limit at the level fills at the OPEN
                    # when the bar opens at or below it -- book a price the
                    # bar actually traded. See ExecutionConfig.intrabar_fill.
                    buy_fill_price = min(trigger_level, row.open)
                fill_context = dataclasses.replace(
                    context, close=buy_fill_price, low=min(row.low, buy_fill_price)
                )
                decision = decision_cycle.evaluate_grid_decision(
                    strategy_instance,
                    risk_manager,
                    context,
                    state.last_buy_price,
                    bar_step,
                    state.cash,
                    triggered=row.low <= trigger_level,
                    sizing_context=fill_context,
                )
            if decision.triggered:
                trade_value = decision.clamped_trade_value
                if overlay_stats is not None and bar_overlay is not None:
                    overlay_stats.buy(decision.proposed_trade_value, trade_value)

                if state.buying_power >= trade_value and trade_value > 0:
                    order = oms.execute_buy(symbol, trade_value, buy_fill_price)
                    if order.get("status") != OrderStatus.FILLED:
                        logger.warning(f"Buy not filled: status={order.get('status')}")
                    else:
                        filled_qty = order["filled_qty"]
                        filled_price = order["filled_avg_price"]

                        effective_price, buy_cost = cost_model.apply_buy(
                            filled_price, filled_qty, context=context, prev_close=prev_close
                        )
                        total_buy_outlay = (effective_price * filled_qty) + buy_cost
                        per_share_cost_basis = total_buy_outlay / filled_qty

                        # The lot's target: the combination's, unless an
                        # enforced overlay opts the session's lots into a
                        # wider one (spacing.target_follows) and the buy is
                        # not one it exempts -- as the live loop does.
                        lot_target = (
                            session_target(target, bar_overlay)
                            if bar_overlay is not None
                            and not decision_cycle.overlay_exempt(strategy_instance, bar_overlay)
                            else target
                        )

                        def _apply_buy_fill(
                            order=order,
                            context=context,
                            per_share_cost_basis=per_share_cost_basis,
                            total_buy_outlay=total_buy_outlay,
                            filled_price=filled_price,
                            filled_qty=filled_qty,
                            buy_fill_price=buy_fill_price,
                            rsi_at_fill=rsi_value,
                            lot_target=lot_target,
                        ):
                            """Side effects of one confirmed buy, applied at most once.

                            Closure for the same reason as _apply_sell_fill:
                            idempotency is enforced by order id, so a
                            replayed fill cannot open a second lot or debit
                            cash twice. Per-iteration values are likewise
                            bound as default arguments so the closure is
                            correct regardless of when it is invoked.
                            """
                            ledger.register_buy(
                                order["id"],
                                symbol,
                                per_share_cost_basis,
                                filled_qty,
                                lot_target,
                                entry_tag=decision_cycle.lot_tag(strategy_instance),
                            )
                            state.cash -= total_buy_outlay
                            # The grid reference advances to where this buy
                            # ACTUALLY filled -- the close under "close",
                            # the touched limit level under "intrabar".
                            # Using the close in the intrabar case would
                            # ratchet the ladder from a price no order
                            # transacted at, letting the next rung trigger
                            # from the wrong reference.
                            state.last_buy_price = buy_fill_price
                            blotter_records.append(
                                {
                                    "timestamp": context.timestamp,
                                    "side": "buy",
                                    "price": filled_price,
                                    "qty": filled_qty,
                                    "equity": context.equity,
                                    # The id register_buy is about to give the
                                    # lot, so the eventual sell row can name it.
                                    "lot_id": order["id"],
                                    "ticker": symbol,
                                    "bar_index": context.bar_index,
                                    "rsi": rsi_at_fill,
                                }
                            )

                        event_store.apply_once(order["id"], _apply_buy_fill, event_kind="buy_fill")

            # End of bar: this bar's close becomes the next bar's
            # prev_close. At the loop's own indentation so it advances
            # every bar, not only on triggering ones (Task 7.5).
            prev_close = current_price

        final_price = self.data["close"].iloc[-1]
        open_assets_val = sum(lot.shares * final_price for lot in ledger.open_lots)
        final_portfolio_value = state.cash + open_assets_val

        metrics = PerformanceAnalyzer.calculate_metrics(
            ledger, final_portfolio_value, initial_cash, mark_price=final_price
        )
        metrics["Max Drawdown %"] = state.max_drawdown * 100.0
        # Reported ALWAYS, not only when the feature is on. A column that
        # appears conditionally is one an analysis script silently reads
        # as absent-means-zero; a constant 0 says "measured, none
        # happened". These are the only sells in the system that can
        # realize a loss, so a results row that did not name them would
        # make a strategy quietly dumping inventory look like one that
        # simply performed worse.
        metrics["Signal Exit Count"] = signal_exit_count[0]
        if overlay_stats is not None:
            metrics.update(overlay_stats.metrics())
        # Assigned here rather than in PerformanceAnalyzer for the same
        # reason "Max Drawdown %" is: it is derived from the drawdown
        # this loop tracks per bar, and computing it in two places would
        # risk two figures under one key.
        #
        # Exists so a search can rank on something that PRICES the
        # drawdown it takes on. Ranking by "Total Return %" alone is
        # measured to walk straight into the corner of the space where
        # drawdown saturates near 80% on this dataset, because return
        # alone has no term pulling the other way.
        #
        # A zero-drawdown run is not penalized by a NaN (which
        # na_position="last" would sink to the bottom of a ranking,
        # exactly backwards): a positive return with no drawdown is the
        # best possible outcome and sorts as +inf, while a run that
        # neither gained nor drew down is a flat 0.0.
        drawdown_pct = metrics["Max Drawdown %"]
        total_return_pct = metrics["Total Return %"]
        if drawdown_pct > 0.0:
            metrics["Return/Drawdown"] = total_return_pct / drawdown_pct
        elif total_return_pct > 0.0:
            metrics["Return/Drawdown"] = float("inf")
        else:
            metrics["Return/Drawdown"] = 0.0

        # Annualized (compound) return. Ranking by this is IDENTICAL to
        # ranking by Total Return % over a fixed dataset -- it is a
        # monotonic transform of it -- so this exists to be READ, not to
        # change any ordering. It is reported because "192.91% over ten
        # and a half years" and "10.64% a year" are the same fact, and
        # only the second one can be compared against a benchmark, a
        # bond yield, or an expectation without arithmetic in the reader's
        # head.
        #
        # Span comes from the data's own index rather than a constant, so
        # it stays correct if the dataset is extended or a shorter slice
        # is passed.
        span_days = (self.data.index[-1] - self.data.index[0]).days
        years = span_days / 365.25 if span_days > 0 else 0.0
        growth = 1.0 + total_return_pct / 100.0
        if years > 0.0 and growth > 0.0:
            metrics["CAGR %"] = ((growth ** (1.0 / years)) - 1.0) * 100.0
        else:
            # A total loss (growth <= 0) has no real annualized rate, and
            # a zero-length span has no rate at all. -100% is the honest
            # reading of the first; the second cannot arise from a
            # validated dataset but must not raise here.
            metrics["CAGR %"] = -100.0 if growth <= 0.0 else 0.0

        # THE BAR THAT MATTERS: what buying this fund at the window's
        # first close and never selling would have returned. Cached at
        # the controller level (self._buy_hold) since it depends only on
        # self.data, not on this combination's step/target/strategy.
        metrics.update(self._buy_hold)

        # Built once here and reused for SimulationResult.equity_curve
        # below, rather than constructed twice from the same lists.
        equity_curve = pd.Series(
            data=equity_curve_values, index=pd.Index(equity_curve_timestamps, name="timestamp")
        )

        # Calendar-year returns, alongside the single whole-period CAGR
        # above. CAGR alone hides exactly the thing a grid/harvest
        # strategy needs shown: it is one smoothed number over a span
        # that can contain both a strategy's best regime and its worst,
        # and two runs with the same CAGR can have gotten there by wildly
        # different paths -- one steady, one one great year carrying ten
        # flat ones. Average/best/worst make that visible without having
        # to re-run analyze_annual.py's full year-by-year table.
        #
        # "Average Annual Return %" is the plain mean of calendar-year
        # returns, NOT a second annualization of the total -- it can
        # legitimately differ from CAGR %, and that gap is itself
        # informative (a mean pulled up by one outlier year while CAGR
        # stays modest says something CAGR alone cannot).
        #
        # A single-year dataset produces one calendar-year return, which
        # is simultaneously the average, the best, and the worst -- not a
        # bug, just what "best" and "worst" mean over one data point.
        yearly_returns = annual_returns(equity_curve)
        if len(yearly_returns) > 0:
            metrics["Average Annual Return %"] = float(yearly_returns.mean())
            metrics["Best Year Return %"] = float(yearly_returns.max())
            metrics["Worst Year Return %"] = float(yearly_returns.min())
        else:
            # Only reachable with an empty dataset, which validation
            # rejects upstream -- guarded rather than assumed unreachable.
            metrics["Average Annual Return %"] = 0.0
            metrics["Best Year Return %"] = 0.0
            metrics["Worst Year Return %"] = 0.0

        # Task 4.6. params captures every input _simulate_single itself
        # actually received -- the strategy's own constructor-derived
        # attributes (e.g. allocation_pct) are merged in via vars(),
        # since a "what configured this run" record that omitted the
        # strategy's own settings would be missing exactly the thing
        # someone re-inspecting a specific combination's blotter would
        # want to know. This isn't literally specified (the task only
        # says "set params"), documented here as a deliberate choice.
        params = {
            "step": step,
            "target": target,
            "symbol": symbol,
            "initial_cash": initial_cash,
            "on_flat_reentry": on_flat_reentry,
            "fill_model": fill_model,
            "enforce_no_loss": enforce_no_loss,
            "allow_signal_exit": allow_signal_exit,
            "settlement_days": settlement_days,
            "cash_yield_pct": cash_yield_pct,
            "intrabar_fill": intrabar_fill,
            # Underscore-prefixed attributes are excluded deliberately.
            # The intent above is "the strategy's own constructor-derived
            # attributes"; a stateful strategy's rolling indicator state
            # is not that. Without the filter, a strategy holding a
            # bounded price deque or posterior object would attach it to
            # every SimulationResult, which is both misleading as a
            # "what configured this run" record and a real memory cost
            # across a sweep held in return_full_results.
            **{k: v for k, v in vars(strategy_instance).items() if not k.startswith("_")},
        }

        blotter = pd.DataFrame(blotter_records)
        # Computed HERE rather than inside calculate_metrics because
        # they need the blotter and the equity curve, and that function
        # receives neither -- it takes a ledger and two scalars, which
        # is exactly why its own docstring says Sharpe and Sortino are
        # not computable there. Both are folded into the same metrics
        # dict so every consumer, the results table included, sees one
        # flat row.
        metrics.update(trade_metrics(blotter))
        metrics.update(curve_metrics(equity_curve))

        return SimulationResult(
            metrics=metrics,
            trade_blotter=blotter,
            equity_curve=equity_curve,
            params=params,
        )

    def _run_on_shared_pool(self, pool, n_jobs, search, task_args, finished) -> None:
        """run_sweep's parallel loop on a worker_pool.SharedPool.

        The same rolling window as the private-pool branch -- at most
        `n_jobs` of this sweep's configurations queued at once, a finished
        one's slot refilled at once -- with three differences:

        - the task carries a dataset handle, not this controller: the bars
          are written once (worker_pool.DatasetStore) and each worker keeps
          its copy;
        - a stop (the search suggesting None while it reports `stopped`)
          cancels this sweep's configurations still waiting in the shared
          queue, since other sweeps' work sits ahead of them and they were
          never checkpointed; the ones already running land as before;
        - a worker that dies breaks the pool for every sweep. Each lost
          configuration is resubmitted once on the restarted pool; lost a
          second time, it becomes an error row, as an exception would.
        """
        handle = pool.store.publish(self)
        in_flight: dict = {}
        retried: set[int] = set()

        def submit(s: dict) -> None:
            future = pool.submit(
                handle,
                _run_one_combination,
                s["grid_step"],
                s["profit_target"],
                *task_args[:1],
                s["strategy_params"],
                *task_args[1:],
            )
            in_flight[future] = (s, time.perf_counter())

        def submit_next() -> bool:
            s = search.suggest()
            if s is None:
                return False
            submit(s)
            return True

        try:
            exhausted = False
            while not exhausted and len(in_flight) < n_jobs:
                exhausted = not submit_next()
            while in_flight:
                if exhausted and getattr(search, "stopped", False):
                    for future in [f for f in in_flight if f.cancel()]:
                        del in_flight[future]
                    if not in_flight:
                        break
                done, _ = concurrent.futures.wait(
                    in_flight, return_when=concurrent.futures.FIRST_COMPLETED
                )
                for future in done:
                    suggestion, submitted_at = in_flight.pop(future)
                    if future.cancelled():
                        continue
                    try:
                        row, sim_result = future.result()
                    except BrokenProcessPool as exc:
                        if id(suggestion) not in retried:
                            retried.add(id(suggestion))
                            # The executor THIS future ran on: another sweep
                            # may already have replaced it.
                            pool.restart(getattr(future, "executor", None))
                            submit(suggestion)
                            continue
                        row, sim_result = _lost_combination_row(suggestion, task_args, exc), None
                    elapsed_ms = int((time.perf_counter() - submitted_at) * 1000)
                    finished(suggestion, row, sim_result, elapsed_ms)
                while not exhausted and len(in_flight) < n_jobs:
                    exhausted = not submit_next()
        finally:
            for future in in_flight:
                future.cancel()
            pool.store.release(handle)

    def run_sweep(
        self,
        grid_steps: list,
        profit_targets: list,
        strategy_class: type[SizingStrategy],
        strategy_params_grid: list[dict],
        cost_model: TransactionCostModel = None,
        risk_manager: RiskManager = None,
        on_flat_reentry: str = "stale_reference",
        fill_model: str = "close",
        intrabar_priority: str = "sell_first",
        enforce_no_loss: bool = True,
        allow_signal_exit: bool = False,
        settlement_days: int = 0,
        cash_yield_pct: float | None = 0.0,
        intrabar_fill: str = "level",
        symbol: str = "TQQQ",
        initial_cash: float = 100_000.0,
        n_jobs: int = 1,
        progress_callback: Callable[[int, int], None] | None = None,
        return_full_results: bool = False,
        rank_by: str = "Capital Velocity Index",
        tie_break_by: str | None = None,
        search_strategy=None,
        search_seed: int | None = None,
        search_direction: str = "maximize",
        result_sink=None,
        warm_up_daily: pd.DataFrame | None = None,
        risk_overlay=None,
        executor=None,
    ) -> pd.DataFrame:
        """
        Creates a parametric multi-dimensional sweep.
        :param strategy_class: The uninstantiated SizingStrategy subclass (e.g., RsiMomentumSizing).
        :param strategy_params_grid: A list of keyword-argument dictionaries to instantiate the strategy.
        :param cost_model: Commission/slippage model applied to every fill. Defaults to
            ZeroCostModel() (zero commission, zero slippage) -- exactly today's behavior.
        :param risk_manager: Clamps proposed new-buy value. Defaults to RiskManager() with
            both limits unset (unlimited) -- exactly today's behavior.
        :param on_flat_reentry: "stale_reference" (default, exactly today's behavior) keeps
            last_buy_price as-is when the portfolio goes fully flat (no open lots) --
            the next grid trigger compares against that stale reference. "reset_to_market"
            resets last_buy_price to the current bar's price the moment the portfolio goes
            flat, so the next trigger is measured from the price level at which it went flat.
        :param fill_model: "close" (default, exactly today's behavior) fills a sell only
            when the bar's CLOSE reaches the lot's target and a buy only when the CLOSE
            reaches the trigger, filling the buy at that close. "intrabar" models resting
            LIMIT orders instead: a level TOUCHED during the bar (high >= sell target,
            low <= buy trigger) fills, at that level. On this repo's 10-year TQQQ minute
            data the close-only model sees ~1.85x fewer fills on both sides -- see
            _simulate_single's docstring for the measurements and the rationale.
        :param intrabar_priority: Only meaningful with fill_model="intrabar"; "sell_first"
            (default) is the only value currently supported there (see _simulate_single).
        :param symbol: Ticker traded. Defaults to "TQQQ" -- exactly today's behavior.
        :param initial_cash: Starting cash for every combination. Defaults to 100_000.0 --
            exactly today's behavior.
        :param progress_callback: called (completed, total) after each
            combination finishes, in BOTH the sequential and parallel
            paths. Optional and defaulted to None, so nothing about an
            existing call changes.

            It exists because a sweep is the only thing in this project
            long enough that a caller needs to show progress, and a
            caller outside cannot see inside the loop. In the parallel
            path "completed" counts futures as they RESOLVE, so it is
            genuine completion rather than submission -- workers finish
            out of order, and counting submissions would show 100%
            while the last combination was still running.

            Exceptions from the callback are swallowed: a progress
            display must never be able to fail a sweep.
        :param n_jobs: 1 (default) runs combinations sequentially in this process --
            exactly today's behavior. >1 runs combinations across a
            ProcessPoolExecutor with that many workers. Row order may differ
            from n_jobs=1 (workers complete in whatever order they finish),
            but the *set* of rows is identical -- worker completion order
            never affects ranking or any metric value (Determinism contract,
            architecture_overview.md Section 5.5-adjacent). self.data,
            strategy_class, and every params dict must all be picklable
            for n_jobs > 1 to work.
        :param executor: None (default) gives an n_jobs > 1 sweep a process
            pool of its own, as before. A research.optimization.worker_pool
            .SharedPool instead sends its configurations to that pool, which
            other sweeps in this process share: up to n_jobs of this sweep's
            are queued there at once, and the bars travel once per worker as
            a dataset file instead of once per configuration. The rows are
            the same either way.
        :param return_full_results: False (default) returns a single summary
            DataFrame, exactly today's behavior -- return type unchanged.
            True additionally returns the list of per-combination
            SimulationResult objects (trade_blotter, equity_curve, params) as
            (summary_df, full_results); a failed combination contributes None
            to that list rather than a SimulationResult.
        :param rank_by: Column results are sorted by, descending. Defaults to
            "Capital Velocity Index" -- exactly today's behavior. Raises a
            clear error (naming available columns) if the column doesn't
            exist, rather than a raw pandas KeyError.
        :param tie_break_by: Optional secondary sort column for rows tied on
            rank_by, also descending. None (default) -- exactly today's
            behavior (ties broken arbitrarily by pandas' stable sort).
        :param search_strategy: None or "grid" (default) uses GridSearch --
            exactly today's exhaustive itertools.product behavior, same
            combinations, same order. "bayesian" uses Optuna-backed
            BayesianSearch over the same discrete space, with search_seed
            for reproducibility and a trial budget defaulting to the full
            combination count (pass a pre-configured BayesianSearch
            instance instead of the string for a smaller budget). A
            SearchStrategy instance can be passed directly instead of a
            string for advanced/custom configurations.
        :param search_seed: Seed for search_strategy="bayesian"'s sampler.
            Ignored for grid search (nothing stochastic to seed).
        :param search_direction: "maximize" (default) or "minimize" -- only
            affects search_strategy="bayesian" (passed to Optuna). Grid
            search always enumerates exhaustively regardless of direction;
            ranking/sorting is controlled separately by rank_by/ascending.
        :param result_sink: Optional SweepResultSink
            (research/optimization/result_sink.py) handed every finished
            combination as it lands, for durable storage. None (default)
            is exactly today's behavior -- nothing is written anywhere
            and no optional dependency is imported.

            Typed structurally against a stdlib Protocol rather than
            against the DuckDB implementation on purpose: this module is
            reachable from the live trading path, and requirements.txt's
            standing rule is that the Raspberry Pi running that path must
            never need an analytics library to start. See
            result_sink.py's header.

            Called in the PARENT process in both the sequential and
            parallel branches, so a sink may assume single-threaded
            access and does not need its own locking. A sink is
            contractually forbidden from raising and from retaining the
            SimulationResult it is handed.
        :param warm_up_daily: Optional session OHLC (natr_regime.daily_bars'
            shape) for the sessions BEFORE this controller's data. Every
            combination's strategy that defines warm_up(daily) is handed it
            before the first bar, so a strategy with long-memory state
            starts the window as if it had watched that history rather than
            spending the window's first year blind; its row gains
            warm_up_sessions. The last row may be the first session's own
            earlier bars; anything later is refused. None (default) calls
            nothing -- exactly today's behavior.
        """
        # Task 4.9: validate everything up front, before building
        # combinations or running anything -- a bad config fails
        # immediately rather than partway through a potentially
        # expensive sweep. Replaces the two inline checks this
        # previously did itself.
        validate_run_sweep_config(
            grid_steps=grid_steps,
            profit_targets=profit_targets,
            n_jobs=n_jobs,
            on_flat_reentry=on_flat_reentry,
            initial_cash=initial_cash,
        )
        # Front-loaded for the same reason as everything above it: these
        # are CONFIG errors, and _simulate_single runs inside
        # _run_one_combination's per-combination try/except (Task 4.4),
        # which would turn one bad value into an {"error": ...} row for
        # every combination in the sweep instead of one clear failure
        # before any work starts. _simulate_single validates them too,
        # for callers that reach it directly.
        _validate_fill_model(fill_model, intrabar_priority)
        _validate_intrabar_fill(intrabar_fill)
        _validate_warm_up(warm_up_daily, self.data)
        cost_model = cost_model if cost_model is not None else ZeroCostModel()
        risk_manager = risk_manager if risk_manager is not None else RiskManager()
        if risk_overlay is not None:
            # A config's risk.overlay (engine/core/config.py, enforce mode
            # only): the archive or schedule file it names, read once for the
            # whole sweep over this data's sessions, on a copy of the
            # manager so the caller's is left as it was.
            from research.risk_overlay.schedules import schedule_for_run

            schedule = schedule_for_run(risk_overlay, symbol, sorted(set(self._eastern_dates)))
            if schedule is not None:
                risk_manager = copy.copy(risk_manager)
                risk_manager.set_overlay(schedule)
        results = []
        full_results = []

        resolved_search_strategy = _resolve_search_strategy(
            search_strategy,
            grid_steps,
            profit_targets,
            strategy_params_grid,
            rank_by,
            search_seed,
            search_direction,
        )
        total_combinations = len(grid_steps) * len(profit_targets) * len(strategy_params_grid)
        logger.info(
            f"Starting parameter sweep. Evaluating up to {total_combinations} total variations."
        )

        completed = 0

        def _report_progress() -> None:
            """Tell the caller one more combination is done.

            Wrapped because a progress display must never fail a sweep:
            twenty minutes of engine time is not worth losing to a
            broken websocket on the other end of a callback.
            """
            if progress_callback is None:
                return
            with contextlib.suppress(Exception):
                progress_callback(completed, total_combinations)

        def _record_to_sink(row: dict, sim_result, elapsed_ms: int) -> None:
            """Hand one finished combination to the durable store.

            Suppressed for the same reason _report_progress is: a sink
            is contractually forbidden from raising, but "contractually"
            is not "structurally", and twenty minutes of engine time is
            not worth losing to a full disk in a storage layer the sweep
            itself does not need. A misbehaving sink degrades the sweep
            to exactly today's behavior -- results in memory, nothing
            persisted -- rather than destroying it.
            """
            if result_sink is None:
                return
            with contextlib.suppress(Exception):
                result_sink.record(row=row, sim_result=sim_result, elapsed_ms=elapsed_ms)

        idx = 0
        if n_jobs == 1:
            while True:
                suggestion = resolved_search_strategy.suggest()
                if suggestion is None:
                    break
                idx += 1
                logger.debug(
                    f"Evaluating iteration [{idx}]: Step={suggestion['grid_step']}, "
                    f"Target={suggestion['profit_target']}, Params={suggestion['strategy_params']}"
                )
                started_at = time.perf_counter()
                row, sim_result = _run_one_combination(
                    self,
                    suggestion["grid_step"],
                    suggestion["profit_target"],
                    strategy_class,
                    suggestion["strategy_params"],
                    symbol,
                    initial_cash,
                    cost_model,
                    risk_manager,
                    on_flat_reentry,
                    fill_model,
                    intrabar_priority,
                    enforce_no_loss,
                    allow_signal_exit,
                    settlement_days,
                    cash_yield_pct,
                    intrabar_fill,
                    warm_up_daily,
                )
                elapsed_ms = int((time.perf_counter() - started_at) * 1000)
                resolved_search_strategy.report(suggestion, sim_result)
                results.append(row)
                completed += 1
                _report_progress()
                _record_to_sink(row, sim_result, elapsed_ms)
                # Retained ONLY when the caller asked for them. Each
                # SimulationResult carries a per-bar equity curve (one
                # entry per bar -- ~1.03M on this repo's 10-year minute
                # dataset) and a full trade blotter (~540k rows for a
                # high-frequency combination), i.e. tens of MB EACH.
                # Appending unconditionally meant a sweep's peak memory
                # grew with combination count even when the caller only
                # ever reads summary_df -- which is what exhausted RAM
                # on a 1,260-combination run here. The search strategy's
                # report() above consumes sim_result transiently and
                # does not retain it, so dropping it here is safe.
                if return_full_results:
                    full_results.append(sim_result)
        elif executor is not None:

            def _finished(suggestion: dict, row: dict, sim_result, elapsed_ms: int) -> None:
                nonlocal completed
                resolved_search_strategy.report(suggestion, sim_result)
                results.append(row)
                completed += 1
                _report_progress()
                _record_to_sink(row, sim_result, elapsed_ms)
                if return_full_results:  # see the sequential branch
                    full_results.append(sim_result)

            self._run_on_shared_pool(
                executor,
                n_jobs,
                resolved_search_strategy,
                (
                    strategy_class,
                    symbol,
                    initial_cash,
                    cost_model,
                    risk_manager,
                    on_flat_reentry,
                    fill_model,
                    intrabar_priority,
                    enforce_no_loss,
                    allow_signal_exit,
                    settlement_days,
                    cash_yield_pct,
                    intrabar_fill,
                    warm_up_daily,
                ),
                _finished,
            )
        else:
            # A ROLLING WINDOW of n_jobs combinations, not batches of n_jobs.
            # Batches waited on their slowest member before the next started,
            # so every batch's tail left most workers idle -- measured 35% idle
            # in those stretches on a 64-thread brute-force sweep. Here a
            # finished combination's slot is refilled at once. A stop (the
            # search suggesting None) still ends it the same way: nothing new
            # starts, and the combinations in flight land.
            with concurrent.futures.ProcessPoolExecutor(max_workers=n_jobs) as executor:
                in_flight: dict = {}

                def submit_next() -> bool:
                    s = resolved_search_strategy.suggest()
                    if s is None:
                        return False
                    future = executor.submit(
                        _run_one_combination,
                        self,
                        s["grid_step"],
                        s["profit_target"],
                        strategy_class,
                        s["strategy_params"],
                        symbol,
                        initial_cash,
                        cost_model,
                        risk_manager,
                        on_flat_reentry,
                        fill_model,
                        intrabar_priority,
                        enforce_no_loss,
                        allow_signal_exit,
                        settlement_days,
                        cash_yield_pct,
                        intrabar_fill,
                        warm_up_daily,
                    )
                    in_flight[future] = (s, time.perf_counter())
                    return True

                exhausted = False
                while not exhausted and len(in_flight) < n_jobs:
                    exhausted = not submit_next()
                while in_flight:
                    done, _ = concurrent.futures.wait(
                        in_flight, return_when=concurrent.futures.FIRST_COMPLETED
                    )
                    for future in done:
                        suggestion, submitted_at = in_flight.pop(future)
                        row, sim_result = future.result()
                        # Wall time since this combination was submitted. The
                        # workers share the machine, so it is NOT comparable to
                        # the sequential branch's number -- but relative cost
                        # within one sweep is still the useful signal.
                        elapsed_ms = int((time.perf_counter() - submitted_at) * 1000)
                        resolved_search_strategy.report(suggestion, sim_result)
                        results.append(row)
                        completed += 1
                        _report_progress()
                        _record_to_sink(row, sim_result, elapsed_ms)
                        if return_full_results:  # see the sequential branch
                            full_results.append(sim_result)
                    while not exhausted and len(in_flight) < n_jobs:
                        exhausted = not submit_next()

        logger.info("Hyperparameter sweeping logic execution complete.")

        summary_df = pd.DataFrame(results)

        if rank_by not in summary_df.columns:
            available = sorted(summary_df.columns.tolist())
            raise ConfigurationError(
                f"rank_by column {rank_by!r} not found in results. Available columns: {available}"
            )
        if tie_break_by is not None and tie_break_by not in summary_df.columns:
            available = sorted(summary_df.columns.tolist())
            raise ConfigurationError(
                f"tie_break_by column {tie_break_by!r} not found in results. Available columns: {available}"
            )

        missing_rank_count = summary_df[rank_by].isna().sum()
        if missing_rank_count > 0:
            logger.warning(
                f"{missing_rank_count} row(s) have no {rank_by!r} value (error rows or NaN/inf metrics) "
                f"and were excluded from ranking -- sunk to the bottom regardless of sort direction."
            )

        sort_columns = [rank_by] if tie_break_by is None else [rank_by, tie_break_by]
        # Sort via the DataFrame's own resulting index (not a plain
        # sort_values-and-done) so full_results -- a separate,
        # same-order-as-results list -- can be reordered identically and
        # stay paired with the right row after sorting (Task 4.6's
        # return_full_results needs summary_df.iloc[i] and
        # full_results[i] to correspond). na_position="last" is
        # pandas' own default, made explicit here since sinking
        # rank_by-missing rows to the bottom is now a stated contract,
        # not an implicit side effect.
        sorted_df = summary_df.sort_values(by=sort_columns, ascending=False, na_position="last")
        sort_order = sorted_df.index
        summary_df = sorted_df.reset_index(drop=True)
        # Only populated when return_full_results is set (see above), so
        # the reorder is guarded to match -- an empty list must stay
        # empty rather than being indexed by the sorted row positions.
        if return_full_results:
            full_results = [full_results[i] for i in sort_order]

        if return_full_results:
            return summary_df, full_results
        return summary_df

    def validate_finalists_intraday(
        self,
        finalist_params: list,
        intraday_data: pd.DataFrame,
        strategy_class,
        cost_model: TransactionCostModel = None,
        intrabar_priority: str = "sell_first",
        allow_signal_exit: bool = False,
    ) -> pd.DataFrame:
        """
        Task 2.3 (F2). Re-runs each finalist combination -- typically a
        short list picked from a prior daily-close run_sweep() -- against
        minute-bar intraday_data, using high/low to catch any intrabar
        sell-target or grid-trigger touch the daily pass would have
        missed. Strictly additive: run_sweep()'s own behavior is
        unaffected by this method existing or being called.

        :param finalist_params: list of {"grid_step": float, "profit_target": float,
            "strategy_params": dict} -- one entry per finalist combination to re-check.
        :param intraday_data: minute-bar OHLC data (needs open/high/low/close),
            same index conventions as run_sweep's historical_data.
        :param cost_model: applied identically to both the daily comparison run
            and the intraday replay, so the comparison isolates the intrabar
            effect rather than mixing it with a cost-model difference.
        :param allow_signal_exit: threaded to BOTH runs, for the same reason
            cost_model is. Without it a strategy implementing
            lots_to_liquidate could not be intraday-validated at all: both
            sides would silently run with signal exits off, and the
            comparison would describe a configuration nobody intends to
            trade. Defaults False, so every existing caller is unchanged.
        """
        intraday_validation.validate_intraday_schema(intraday_data)

        rows = []
        for finalist in finalist_params:
            grid_step = finalist["grid_step"]
            profit_target = finalist["profit_target"]
            strategy_params = finalist.get("strategy_params", {})

            daily_result = self.run_sweep(
                grid_steps=[grid_step],
                profit_targets=[profit_target],
                strategy_class=strategy_class,
                strategy_params_grid=[strategy_params],
                cost_model=cost_model,
                allow_signal_exit=allow_signal_exit,
            ).iloc[0]

            intraday_metrics = intraday_validation.simulate_single_intraday(
                intraday_data=intraday_data,
                grid_step=grid_step,
                profit_target=profit_target,
                strategy_class=strategy_class,
                strategy_params=strategy_params,
                cost_model=cost_model,
                intrabar_priority=intrabar_priority,
                allow_signal_exit=allow_signal_exit,
            )

            rows.append(
                {
                    "Grid Step": grid_step,
                    "Profit Target": profit_target,
                    **strategy_params,
                    "Daily Closed Trades": daily_result["Closed Trade Count"],
                    "Intraday Closed Trades": intraday_metrics["Closed Trade Count"],
                    "Daily Final Equity": daily_result["Final Equity"],
                    "Intraday Final Equity": intraday_metrics["Final Equity"],
                    "Diverges": daily_result["Closed Trade Count"]
                    != intraday_metrics["Closed Trade Count"],
                }
            )

        return pd.DataFrame(rows)
