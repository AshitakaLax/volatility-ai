"""
Backtest orchestration: parameter sweeps over the grid-harvesting strategy.

OptimizationController owns one historical dataset and evaluates many
parameter combinations against it. _simulate_single runs exactly one
combination in isolation; run_sweep drives the search across many.

This module is the sweep: the dataset and its per-bar calendars, the search,
the worker processes and the results table. One run's bar-by-bar loop is
research/optimization/simulation.py, which shares its strategy call sequence
with the live loop through engine/trading/decision_cycle.py and its loss
check through engine/trading/no_loss_guard.py.
"""

import concurrent.futures
import contextlib
import copy
import logging
import time
from collections.abc import Callable
from concurrent.futures.process import BrokenProcessPool

import pandas as pd

from engine.core.config import INTRABAR_FILL_MODES
from engine.core.exceptions import ConfigurationError, DataValidationError
from engine.core.market_context import SimulationResult
from engine.core.risk_overlay import OverlaySchedule
from engine.core.validation import validate_run_sweep_config
from engine.data import data_validation
from engine.data.earnings_calendar import EARNINGS_REACTION_DATES
from engine.data.fomc_calendar import EASTERN_TZ as _EASTERN_TZ
from engine.data.fomc_calendar import FOMC_DECISION_DATES
from engine.data.intraday_profile import SESSION_MINUTES as _SESSION_MINUTES
from engine.data.intraday_profile import SESSION_OPEN_MINUTE as _SESSION_OPEN_MINUTE
from engine.execution.cost_models import TransactionCostModel, ZeroCostModel
from engine.trading.risk_manager import RiskManager
from research.optimization.search_strategies import BayesianSearch, GridSearch, SearchStrategy
from research.optimization.simulation import Simulation
from research.strategies.size_calculators import SizingStrategy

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


def _strategy_name(strategy_class) -> str:
    """Human-readable name for whatever run_sweep was handed.

    Deliberately not `strategy_class.__name__`. Despite the parameter
    name, run_sweep's contract is "a callable that constructs a
    strategy", and tests legitimately pass factory OBJECTS -- which
    have no __name__. Falling back to the callable's type keeps those
    call sites working and still yields something identifiable.
    """
    return getattr(strategy_class, "__name__", None) or type(strategy_class).__name__


def _cash_instrument_flag(cash_instrument) -> dict:
    """The result row's cash_instrument entry, or nothing when the run has
    none. engine.warehouse.hashing.EXECUTION_FLAG_FIELDS names the key, so
    it is part of a simulation's identity only when present."""
    return {} if cash_instrument is None else {"cash_instrument": cash_instrument.to_dict()}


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
    cash_instrument=None,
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
            cash_instrument=cash_instrument,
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
            # Only when set, so a run without one keeps its hash.
            **_cash_instrument_flag(cash_instrument),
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
            **_cash_instrument_flag(cash_instrument),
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
        cash_instrument,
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
        **_cash_instrument_flag(cash_instrument),
        "error": f"its worker process died twice ({exc!r}); out of memory is the likely cause",
    }


def require_ranking_columns(rows: list[dict], rank_by: str, tie_break_by: str | None) -> None:
    """Refuse to rank `rows` by a column none of them has. When that is because
    no run got as far as a metric, say what stopped them: the missing column's
    name is true and tells nobody anything."""
    wanted = {"rank_by": rank_by, "tie_break_by": tie_break_by}
    missing = [
        (setting, column)
        for setting, column in wanted.items()
        if column is not None and not any(column in row for row in rows)
    ]
    if not missing:
        return
    failures = [str(row["error"]) for row in rows if row.get("error")]
    if rows and len(failures) == len(rows):
        reasons = list(dict.fromkeys(failures))
        more = f"; and {len(reasons) - 3} other reasons" if len(reasons) > 3 else ""
        raise ConfigurationError(
            f"every combination failed ({len(rows)} of {len(rows)}): "
            + "; ".join(reasons[:3])
            + more
        )
    setting, column = missing[0]
    raise ConfigurationError(
        f"{setting} column {column!r} not found in results. "
        f"Available columns: {sorted({key for row in rows for key in row})}"
    )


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
        # A SECOND INSTRUMENT'S BARS (attach_instrument): the cash
        # instrument's closes, by symbol. Shipped with the controller (it
        # is source data, like self.data); the per-bar alignment derived
        # from it is a cache and is not.
        self.instruments: dict[str, pd.Series] = {}
        self._instrument_closes_cache = None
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
        "_instrument_closes_cache",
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

    def attach_instrument(self, symbol: str, bars: pd.DataFrame) -> None:
        """Give the controller a second instrument's bars: the cash
        instrument a run names (CashInstrumentConfig). Only the closes are
        kept. Validated like the traded fund's bars, so bad data fails here
        rather than inside a combination."""
        data_validation.validate(bars)
        self.instruments[str(symbol).upper()] = bars["close"].astype(float)
        self._instrument_closes_cache = None

    def _instrument_closes(self, symbol: str):
        """The instrument's price at each of this controller's bars: its
        latest close at or before the bar's timestamp, NaN before its first
        bar. Causal by construction (a backward as-of match), and the same
        convention as the traded fund's own bar, whose close a decision on
        that bar already uses."""
        symbol = str(symbol).upper()
        if self._instrument_closes_cache is None:
            self._instrument_closes_cache = {}
        if symbol not in self._instrument_closes_cache:
            closes = self.instruments.get(symbol)
            if closes is None:
                raise ConfigurationError(
                    f"cash_instrument {symbol!r} has no bars attached to this controller; "
                    "load them from the warehouse and call attach_instrument first"
                )
            aligned = closes.reindex(self.data.index, method="ffill")
            self._instrument_closes_cache[symbol] = aligned.to_numpy(dtype=float)
        return self._instrument_closes_cache[symbol]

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
            else:
                logger.warning(
                    f"No money-market history at {path}: idle cash earns the 0.01% floor in "
                    "this run. tools/refresh_external.py fetches it."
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
        cash_instrument=None,
    ) -> SimulationResult:
        """One isolated combination on this controller's data
        (research/optimization/simulation.py says how). strategy_instance is
        already constructed, one per call."""
        _validate_fill_model(fill_model, intrabar_priority)
        _validate_intrabar_fill(intrabar_fill)
        return Simulation(
            self,
            strategy_instance,
            step=step,
            target=target,
            symbol=symbol,
            initial_cash=initial_cash,
            cost_model=cost_model,
            risk_manager=risk_manager,
            on_flat_reentry=on_flat_reentry,
            fill_model=fill_model,
            intrabar_priority=intrabar_priority,
            enforce_no_loss=enforce_no_loss,
            allow_signal_exit=allow_signal_exit,
            settlement_days=settlement_days,
            cash_yield_pct=cash_yield_pct,
            intrabar_fill=intrabar_fill,
            cash_instrument=cash_instrument,
        ).run()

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
        cash_instrument=None,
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
            are queued there at once (one at a time for n_jobs=1, still in a
            worker and not in this process), and the bars travel once per
            worker as a dataset file instead of once per configuration. The
            rows are the same either way.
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
        :param cash_instrument: Optional CashInstrumentConfig: a second
            instrument (a T-bill ETF) that holds the cash the strategy is not
            using -- see _simulate_single. Its bars must be attached first
            (attach_instrument). None (default) is exactly today's behavior.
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
        if cash_instrument is not None:
            # Fail before any combination runs: aligning the bars here also
            # warms the cache a sequential sweep reuses.
            self._instrument_closes(cash_instrument.symbol)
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
        if n_jobs == 1 and executor is None:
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
                    cash_instrument,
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
                    cash_instrument,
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
                        cash_instrument,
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

        require_ranking_columns(results, rank_by, tie_break_by)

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
        """Re-run each finalist of a daily-close sweep against minute bars
        with the intrabar fill model, to catch the targets and triggers a bar
        touched and gave back before the close.

        :param finalist_params: list of {"grid_step": float, "profit_target": float,
            "strategy_params": dict} -- one entry per finalist combination to re-check.
        :param intraday_data: minute-bar OHLC data, same index conventions as
            run_sweep's historical_data.
        :param cost_model: applied to both runs, so the comparison isolates the
            intrabar effect. allow_signal_exit goes to both for the same reason.
        :param intrabar_priority: which phase goes first on a bar that touched
            both a target and the trigger. "buy_first" bounds the other order.
        """
        missing = {"open", "high", "low", "close"} - set(intraday_data.columns)
        if intraday_data.empty or missing:
            raise DataValidationError(
                f"intraday_data missing required columns: {sorted(missing)}"
                if missing
                else "intraday_data is empty."
            )
        replay = OptimizationController(historical_data=intraday_data)
        rows = []
        for finalist in finalist_params:
            combination = {
                "grid_steps": [finalist["grid_step"]],
                "profit_targets": [finalist["profit_target"]],
                "strategy_class": strategy_class,
                "strategy_params_grid": [finalist.get("strategy_params", {})],
                "cost_model": cost_model,
                "allow_signal_exit": allow_signal_exit,
            }
            daily = self.run_sweep(**combination).iloc[0]
            intraday = replay.run_sweep(
                **combination, fill_model="intrabar", intrabar_priority=intrabar_priority
            ).iloc[0]
            rows.append(
                {
                    "Grid Step": finalist["grid_step"],
                    "Profit Target": finalist["profit_target"],
                    **finalist.get("strategy_params", {}),
                    "Daily Closed Trades": daily["Closed Trade Count"],
                    "Intraday Closed Trades": intraday["Closed Trade Count"],
                    "Daily Final Equity": daily["Final Equity"],
                    "Intraday Final Equity": intraday["Final Equity"],
                    "Diverges": daily["Closed Trade Count"] != intraday["Closed Trade Count"],
                }
            )
        return pd.DataFrame(rows)
