"""Daily Harvest, drawdown-budgeted (research/strategies/daily_harvest_dd_sizing.py):
with every addition off it is Forecast Harvest exactly; the drawdown budget
only ever shrinks or skips a buy and keeps exposure inside its multiple of
the cushion; the turbulent grid buys calm-kind lots in turbulent markets;
the regime exit can keep its losses; the forecast sizes lots and sets how
much of each is sold; nothing added sells below cost."""

from __future__ import annotations

import inspect
from datetime import date
from typing import ClassVar

import pandas as pd
import pytest

from engine.core.exceptions import ConfigurationError
from engine.core.market_context import MarketContext
from research.optimization.optimization_controller import OptimizationController
from research.strategies.daily_harvest_dd_sizing import REGIME_EXITS, DailyHarvestDrawdownSizing
from research.strategies.forecast_harvest_sizing import ForecastHarvestSizing
from research.strategies.param_schema import _PARAM_ENUMS, STRATEGY_DEFAULTS
from research.strategies.strategy_registry import STRATEGIES, may_realize_loss
from research.strategies.ultimate_sizing import CALM, TURBULENT
from tests.fixtures import composition_baseline as fixture

SIGNAL = {"fill_model": "intrabar", "intrabar_fill": "causal", "allow_signal_exit": True}
HARVEST = {
    "whole_shares": True,
    "day_fraction": 0.5,
    "day_close_minute": 375,
    "day_k": 0.25,
    "day_target_min": 0.002,
    "day_target_max": 0.04,
    "swing_target": 0.2,
}


@pytest.fixture(scope="module")
def ohlcv():
    return fixture.load_ohlcv()


@pytest.fixture(scope="module")
def base(ohlcv):
    case = next(c for c in fixture.CASES if c.name == "ultimate")
    return {**case.params(ohlcv), **HARVEST}


def _run(df, cls, params, target=0.2, cash=100_000.0):
    summary, full = OptimizationController(historical_data=df).run_sweep(
        grid_steps=[0.002],
        profit_targets=[target],
        strategy_class=cls,
        strategy_params_grid=[params],
        return_full_results=True,
        initial_cash=cash,
        **SIGNAL,
    )
    assert full[0] is not None, summary.to_dict("records")
    return summary.iloc[0], full[0]


def _sells_below_cost(blotter, reasons=("profit_target",)):
    sells = blotter[(blotter["side"] == "sell") & blotter["sell_reason"].astype(str).isin(reasons)]
    return sells[sells["profit_realized"].astype(float) < -1e-8]


# ------------------------------------------------------------ registration


def test_registered_and_may_realise_a_loss_only_through_the_regime_exit():
    assert STRATEGIES["daily_harvest_dd"] is DailyHarvestDrawdownSizing
    assert may_realize_loss("daily_harvest_dd", {})


def test_the_run_form_sees_every_parameter():
    params = inspect.signature(DailyHarvestDrawdownSizing).parameters
    assert {
        "per_lot_pct",
        "day_fraction",
        "dd_budget",
        "turbulent_grid_scale",
        "regime_exit",
        "forecast_vol_target",
        "bank_sigma_ratio",
    } <= set(params)
    assert not any(p.kind is inspect.Parameter.VAR_KEYWORD for p in params.values())


def test_the_forms_regime_exits_are_the_strategys():
    assert _PARAM_ENUMS["regime_exit"] == list(REGIME_EXITS)


def test_bad_settings_are_refused():
    for bad in (
        {"dd_budget": 0.0},
        {"dd_budget": 1.0},
        {"dd_multiplier": 0},
        {"dd_tail_k": -1},
        {"dd_multiplier_min": 2, "dd_multiplier_max": 1},
        {"turbulent_grid_scale": -0.1},
        {"turbulent_step_scale": 0},
        {"regime_exit": "some"},
        {"forecast_vol_target": 0},
        {"forecast_vol_min": 2, "forecast_vol_max": 1},
        {"bank_min_gain": 0},
        {"bank_minute": 390},
    ):
        with pytest.raises(ConfigurationError):
            DailyHarvestDrawdownSizing(**{**STRATEGY_DEFAULTS["forecast_harvest"], **bad})


# ------------------------------------------------------------ off is Forecast Harvest


def test_every_addition_off_is_forecast_harvest(ohlcv, base):
    row_a, a = _run(ohlcv, ForecastHarvestSizing, base)
    row_b, b = _run(ohlcv, DailyHarvestDrawdownSizing, base)
    assert fixture.blotter_digest(a.trade_blotter) == fixture.blotter_digest(b.trade_blotter)
    for column in ("Final Equity", "Trade Count", "Signal Exit Count"):
        assert row_a[column] == row_b[column], column


# ------------------------------------------------------------ the drawdown budget


def _ctx(**kw):
    ts = pd.Timestamp("2024-03-04 10:30", tz="America/New_York")
    fields = dict(
        timestamp=ts,
        open=100.0,
        high=100.0,
        low=100.0,
        close=100.0,
        cash=0.0,
        equity=0.0,
        peak_equity=0.0,
        drawdown=0.0,
        open_lot_count=0,
        bar_index=0,
    )
    fields.update(kw)
    return MarketContext(**fields)


def test_the_budget_room_is_the_multiple_of_the_cushion_less_what_is_held():
    s = DailyHarvestDrawdownSizing(
        **{**STRATEGY_DEFAULTS["forecast_harvest"], "dd_budget": 0.5, "dd_multiplier": 2.0}
    )
    # At the peak, 100k equity all cash: floor 50k, cushion 50k, room 100k.
    assert (
        s._budget_room(_ctx(equity=100_000.0, cash=100_000.0, peak_equity=100_000.0)) == 100_000.0
    )
    # 20 points down holding 60k: floor 50k, cushion 30k, room 2 x 30k - 60k = 0.
    assert s._budget_room(_ctx(equity=80_000.0, cash=20_000.0, peak_equity=100_000.0)) == 0.0
    # Below the floor nothing more may be bought.
    assert s._budget_room(_ctx(equity=45_000.0, cash=45_000.0, peak_equity=100_000.0)) <= 0
    # No budget: no limit.
    off = DailyHarvestDrawdownSizing(**STRATEGY_DEFAULTS["forecast_harvest"])
    assert off._budget_room(_ctx(equity=1.0, cash=0.0, peak_equity=100.0)) == float("inf")


def _max_exposure(result, df) -> float:
    """The most the run held, at market: shares held after each bar x its close."""
    import numpy as np

    b = result.trade_blotter
    held = np.zeros(len(df))
    sign = np.where(b["side"].to_numpy() == "buy", 1.0, -1.0)
    np.add.at(held, b["bar_index"].to_numpy(int), sign * b["qty"].to_numpy(float))
    return float((np.cumsum(held) * df["close"].to_numpy(float)).max())


def test_a_tight_budget_holds_less_and_never_sells_for_it(ohlcv, base):
    params = {**base, "per_lot_pct": 0.05}
    _, free = _run(ohlcv, DailyHarvestDrawdownSizing, params)
    _, tight = _run(
        ohlcv, DailyHarvestDrawdownSizing, {**params, "dd_budget": 0.1, "dd_multiplier": 1.0}
    )
    assert _max_exposure(tight, ohlcv) < _max_exposure(free, ohlcv)
    # At the peak the room is 1 x 10% of equity: the book never holds much more.
    assert _max_exposure(tight, ohlcv) <= 0.1 * 100_000.0 * 1.5
    assert _sells_below_cost(tight.trade_blotter).empty


def test_the_forecast_tail_sets_the_multiplier():
    s = DailyHarvestDrawdownSizing(
        **{
            **STRATEGY_DEFAULTS["forecast_harvest"],
            "dd_budget": 0.5,
            "dd_tail_k": 0.1,
            "dd_multiplier_max": 8.0,
        }
    )
    s._forecasts = {
        date(2024, 3, 4): {"p05": -10.0, "p25": -3.0, "p50": 0.0, "p75": 3.0, "p95": 10.0},
        date(2024, 3, 5): {"p05": -2.0, "p25": -0.6, "p50": 0.0, "p75": 0.6, "p95": 2.0},
    }
    s._ref_close = s._last_close = None
    s._new_session(_ctx())
    assert s._session_multiplier == pytest.approx(1.0)  # 0.1 / 10%
    s._new_session(_ctx(timestamp=pd.Timestamp("2024-03-05 09:30", tz="America/New_York")))
    assert s._session_multiplier == pytest.approx(5.0)  # 0.1 / 2%


# ------------------------------------------------------------ the regime exit and the turbulent grid


def _turbulent_runs(ohlcv, base, **extra):
    """The fixture's turbulent spells, read through a regime map that flips
    every 20 sessions so both modes and their flips occur."""
    days = sorted({ts.date() for ts in ohlcv.index})
    regime = {d: (i // 20) % 2 == 0 for i, d in enumerate(days)}
    return _run(
        ohlcv,
        DailyHarvestDrawdownSizing,
        {**base, "regime_by_date": regime, "per_lot_pct": 0.02, **extra},
    )


def test_regime_exit_none_and_profitable_sell_nothing_at_a_loss(ohlcv, base):
    _, every = _turbulent_runs(ohlcv, base)
    assert (every.trade_blotter["sell_reason"].astype(str).str.contains("signal")).any()
    for mode in ("none", "profitable"):
        _, kept = _turbulent_runs(ohlcv, base, regime_exit=mode)
        b = kept.trade_blotter
        sells = b[b["side"] == "sell"]
        assert (sells["profit_realized"].astype(float) >= -1e-8).all(), mode


def test_the_turbulent_grid_buys_calm_kind_lots_in_turbulent_markets(ohlcv, base):
    _, off = _turbulent_runs(ohlcv, base, regime_exit="none")
    _, on = _turbulent_runs(
        ohlcv, base, regime_exit="none", turbulent_grid_scale=0.5, turbulent_step_scale=2.0
    )
    assert len(on.trade_blotter) > len(off.trade_blotter)
    strat_buys = on.trade_blotter[on.trade_blotter["side"] == "buy"]
    assert len(strat_buys) > 0
    # Every sale is still a profit: grid lots carry targets, never a loss.
    assert _sells_below_cost(on.trade_blotter).empty


def test_a_turbulent_grid_lot_is_not_tagged_a_reversal_lot():
    s = DailyHarvestDrawdownSizing(
        **{**STRATEGY_DEFAULTS["forecast_harvest"], "turbulent_grid_scale": 0.5}
    )

    class Lot:
        order_id, shares, profit_target, buy_price, entry_tag = "L1", 10.0, 0.2, 100.0, None

    s.mode, s._mode_prev, s._turb_walk = TURBULENT, TURBULENT, True
    s._new_session(_ctx())
    s.adjust_profit_target(Lot, _ctx())
    assert "L1" not in s._reversal_ids
    assert s._mode_prev == TURBULENT  # restored after the call
    assert "L1" in s._day_parts  # split like a calm lot


# ------------------------------------------------------------ the forecast sets how much is sold


def test_a_report_leaning_down_banks_more_of_each_new_lot():
    s = DailyHarvestDrawdownSizing(
        **{**STRATEGY_DEFAULTS["forecast_harvest"], "day_fraction": 0.5, "day_fraction_tilt": 0.5}
    )
    # sigma = (p95 - p05) / 3.29 = 1%, median -1%: z = -1.
    s._forecasts = {
        date(2024, 3, 4): {"p05": -1.6449, "p25": -0.67, "p50": -1.0, "p75": 0.67, "p95": 1.6449}
    }
    s._new_session(_ctx())
    assert s._session_fraction == pytest.approx(1.0)  # 0.5 - 0.5 x (-1)
    assert s.day_fraction == 0.5  # the base, which resume() reads, is untouched


def test_a_wide_forecast_banks_winners_whole_and_never_at_a_loss(ohlcv, base):
    _, banked = _run(
        ohlcv,
        DailyHarvestDrawdownSizing,
        {**base, "bank_sigma_ratio": 0.5, "bank_minute": 30, "bank_min_gain": 0.005},
    )
    b = banked.trade_blotter
    assert _sells_below_cost(b).empty


def test_the_volatility_target_shrinks_lots_when_the_forecast_is_wide():
    s = DailyHarvestDrawdownSizing(
        **{**STRATEGY_DEFAULTS["forecast_harvest"], "forecast_vol_target": 0.02}
    )
    s._forecasts = {
        date(2024, 3, 4): {"p05": -6.58, "p25": -2.7, "p50": 0.0, "p75": 2.7, "p95": 6.58}
    }
    s._new_session(_ctx())
    assert s._vol_mult == pytest.approx(0.5, rel=1e-3)  # 2% / 4%


# ------------------------------------------------------------ the calm core

CORE = {"calm_core": 0.5, "core_lot": 0.1, "core_target": 0.2, "core_minute": 1, "core_band": 0.05}


class _Recording(DailyHarvestDrawdownSizing):
    """Records each run's instance, so a test can read what it tagged."""

    made: ClassVar[list] = []

    def __init__(self, **params):
        super().__init__(**params)
        type(self).made.append(self)
        self.core_buy_bars: list[int] = []

    def calculate_trade_value(self, context):
        value = super().calculate_trade_value(context)
        if self._buying_core and value > 0:
            self.core_buy_bars.append(int(context.bar_index))
        return value


def _lot(oid="C1", shares=10.0, target=0.2, buy=100.0, tag="core"):
    return type(
        "Lot",
        (),
        {
            "order_id": oid,
            "shares": shares,
            "profit_target": target,
            "buy_price": buy,
            "entry_tag": tag,
        },
    )()


def _core(**extra):
    return DailyHarvestDrawdownSizing(
        **{**STRATEGY_DEFAULTS["forecast_harvest"], **HARVEST, **CORE, **extra}
    )


def test_bad_core_settings_are_refused():
    for bad in (
        {"calm_core": 1.5},
        {"core_lot": 0.0},
        {"core_target": 0.0},
        {"core_minute": 389},
        {"core_band": 1.0},
        {"core_vol_target": 0.0},
        {"core_vol_min": 2.0, "core_vol_max": 1.0},
        {"buy_floor_k": 0.0},
    ):
        with pytest.raises(ConfigurationError):
            _core(**bad)
    # A core book names its swing target, so a restart never reads a core
    # lot's target as the day parts' swing target.
    with pytest.raises(ConfigurationError):
        _core(swing_target=None)


def test_the_core_is_bought_the_bar_after_it_is_decided_at_the_open():
    s = _core()
    s.mode, s._open, s._core_weight = CALM, True, 0.5
    s._core_tick(_ctx(equity=100_000.0, cash=100_000.0), minute=0)
    assert s._core_due_next and not s._core_due  # decided now ...
    s._core_tick(_ctx(equity=100_000.0, cash=100_000.0), minute=1)
    assert s._core_due  # ... bought on the next bar
    bar = _ctx(open=99.0, close=101.0, equity=100_000.0, cash=100_000.0, peak_equity=100_000.0)
    level = s._grid_trigger_level(bar, 100.0, 0.002)
    assert level >= 101.0 and s._buying_core and s.next_lot_tag() == "core"
    value = s.calculate_trade_value(bar)
    assert 0 < value <= 0.1 * 100_000.0 * (1 + 1e-9)  # one core lot
    assert s._core_inflight == value and not s._core_due_next


def test_no_core_is_bought_in_turbulence_or_at_the_weight():
    s = _core()
    s._open, s._core_weight = True, 0.5
    s.mode = TURBULENT
    s._core_tick(_ctx(equity=100_000.0, cash=100_000.0), minute=0)
    assert not s._core_due_next
    s.mode = CALM
    s._core_shares = {"C1": 500.0}  # 500 x 100 = the whole 50% weight
    s._core_tick(_ctx(equity=100_000.0, cash=50_000.0), minute=0)
    assert not s._core_due_next


def test_a_core_lot_is_tagged_never_split_and_never_a_reversal_lot():
    s = _core()
    s.mode, s._mode_prev = CALM, TURBULENT  # even read as a turbulent buy
    s._new_session(_ctx())
    assert s.adjust_profit_target(_lot(), _ctx()) == 0.2
    assert "C1" in s._core_ids and "C1" not in s._reversal_ids and "C1" not in s._day_parts
    assert s.harvest_quantity(_lot(), _ctx()) == 10.0  # sold whole


def test_the_trim_sells_only_core_lots_in_profit():
    s = _core(core_trim=True)
    s._new_session(_ctx())
    s.adjust_profit_target(_lot("C1", buy=90.0), _ctx())
    s.adjust_profit_target(_lot("C2", buy=110.0), _ctx())
    s._trim_now, s._trim_left = True, 5_000.0
    up = s.adjust_profit_target(_lot("C1", buy=90.0), _ctx())
    assert up == pytest.approx(100.0 / 90.0 - 1.0, rel=1e-6)  # at the market
    assert s.adjust_profit_target(_lot("C2", buy=110.0), _ctx()) is None  # at a loss: kept


def test_the_forecast_sets_the_cores_weight():
    s = _core(core_vol_target=0.02)
    s._forecasts = {
        date(2024, 3, 4): {"p05": -6.58, "p25": -2.7, "p50": 0.0, "p75": 2.7, "p95": 6.58}
    }
    s._new_session(_ctx())
    assert s._core_weight == pytest.approx(0.25, rel=1e-3)  # 0.5 x 2% / 4%


def test_a_resumed_core_lot_is_a_core_lot_whatever_its_target():
    s = _core(reversal_target=0.2)  # the core's target: read as a reversal lot by target
    s.resume([_lot("C1", target=0.2), _lot("G1", target=0.01, tag=None)])
    assert "C1" in s._core_ids and "C1" not in s._reversal_ids and "C1" not in s._day_parts
    assert s._core_shares["C1"] == 10.0
    assert "G1" in s._day_parts


def test_the_core_trades_only_calm_spells_and_sells_below_cost_only_at_the_flip(ohlcv, base):
    _Recording.made.clear()
    days = sorted({ts.date() for ts in ohlcv.index})
    regime = {d: (i // 20) % 2 == 0 for i, d in enumerate(days)}
    params = {**base, "regime_by_date": regime, **CORE}
    _, without = _run(ohlcv, DailyHarvestDrawdownSizing, {**params, "calm_core": 0.0})
    _, run = _run(ohlcv, _Recording, params)
    strat = _Recording.made[-1]
    assert strat.core_buy_bars, "the core was never bought"
    # Every core buy is in a calm session.
    for i in strat.core_buy_bars:
        assert regime[ohlcv.index[i].date()], ohlcv.index[i]
    assert _max_exposure(run, ohlcv) > _max_exposure(without, ohlcv)
    b = run.trade_blotter
    assert _sells_below_cost(b).empty  # target sales and the trim: never at a loss
    # The core's lots are sold by the regime exit with the calm lots.
    core_ids = set(b[(b["side"] == "buy") & b["bar_index"].isin(strat.core_buy_bars)]["lot_id"])
    exits = b[(b["side"] == "sell") & b["sell_reason"].astype(str).str.contains("signal")]
    assert core_ids & set(exits["lot_id"])


# ------------------------------------------------------------ the buy floor


def test_the_buy_floor_stops_grid_buys_past_the_forecasts_tail_and_never_reversal_lots():
    s = DailyHarvestDrawdownSizing(**{**STRATEGY_DEFAULTS["forecast_harvest"], "buy_floor_k": 2.0})
    s._forecasts = {
        date(2024, 3, 4): {"p05": -5.0, "p25": -2.0, "p50": 0.0, "p75": 2.0, "p95": 5.0}
    }
    s._closes, s._last_close = [100.0], None  # the previous session closed at 100
    s._new_session(_ctx())
    assert s._buy_floor == pytest.approx(90.0)  # 100 x (1 + 2 x -5%)
    s.mode = CALM
    assert not s._below_buy_floor(_ctx(open=95.0), 92.0)
    assert s._below_buy_floor(_ctx(open=95.0), 89.0)  # the level is past the floor
    assert s._below_buy_floor(_ctx(open=88.0), 92.0)  # it would fill at a gap's open
    s.mode = TURBULENT  # a capitulation reversal lot buys the panic on purpose
    assert not s._below_buy_floor(_ctx(open=80.0), 80.0)


def test_the_buy_floor_only_ever_skips_buys(ohlcv, base):
    _, free = _run(ohlcv, DailyHarvestDrawdownSizing, base)
    _, floored = _run(ohlcv, DailyHarvestDrawdownSizing, {**base, "buy_floor_k": 0.5})
    buys = lambda r: (r.trade_blotter["side"] == "buy").sum()  # noqa: E731
    assert buys(floored) < buys(free)
    assert _sells_below_cost(floored.trade_blotter).empty


# ------------------------------------------------------------ the four profiles

BUDGETS = (40, 50, 60, 70)


def _profile(budget: int) -> tuple[dict, object]:
    from pathlib import Path

    import yaml

    from engine.core.config import BacktestConfig

    root = Path(__file__).resolve().parents[2]
    profile = yaml.safe_load(
        (root / f"config/live_profiles/daily-harvest-{budget}-dd-forecast.yaml").read_text(
            encoding="utf-8"
        )
    )
    pinned = BacktestConfig.from_yaml(root / f"config/daily_harvest_{budget}_dd_forecast_tqqq.yaml")
    return profile, pinned


@pytest.mark.parametrize("budget", BUDGETS)
def test_each_profile_is_its_pinned_config_and_reads_the_morning_report(budget):
    profile, pinned = _profile(budget)
    pinned.validate()
    assert profile["id"] == f"daily-harvest-{budget}-dd-forecast"
    assert profile["symbols"] == ["TQQQ"]
    assert profile["strategy_id"] == pinned.strategy.strategy_id == "daily_harvest_dd"
    assert profile["strategy_params"] == dict(pinned.strategy.strategy_params)
    assert list(pinned.grid.steps) == [profile["step"]]
    assert list(pinned.grid.profit_targets) == [profile["profit_target"]]
    params = profile["strategy_params"]
    # A deployment reads the morning report from the forecast database.
    assert params["forecast_from_db"] is True
    assert pinned.execution.allow_signal_exit is True
    assert pinned.backtest.initial_cash == 250_000.0
    DailyHarvestDrawdownSizing(**params)
    # The evidence is inside the budget it is named for.
    assert profile["evidence"]["backtest"]["max_drawdown_pct"] <= budget


def test_the_forms_defaults_are_the_60_profile_without_the_database():
    profile, _ = _profile(60)
    expected = {k: v for k, v in profile["strategy_params"].items() if k != "forecast_from_db"}
    assert STRATEGY_DEFAULTS["daily_harvest_dd"] == expected
