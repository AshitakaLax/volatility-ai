"""Forecast Window (research/strategies/forecast_window_sizing.py): without a
window it is Daily Harvest exactly; the index level it reads from a daily-reset
fund is the index's own move; the branch moves only on the forecast's lines;
the cap counts what the open lots cost, only ever shrinks or skips a buy, and
its trim sells only winners; inside the window nothing sells below cost."""

from __future__ import annotations

import inspect

import numpy as np
import pandas as pd
import pytest

from engine.core.exceptions import ConfigurationError
from engine.core.market_context import MarketContext
from research.optimization.optimization_controller import OptimizationController
from research.strategies.daily_harvest_dd_sizing import DailyHarvestDrawdownSizing
from research.strategies.forecast_window_sizing import (
    ForecastWindowSizing,
    parse_schedule,
    schedule_at,
)
from research.strategies.param_schema import _PARAM_ENUMS, STRATEGY_DEFAULTS
from research.strategies.strategy_registry import STRATEGIES, may_realize_loss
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


def _run(df, cls, params, cash=100_000.0):
    summary, full = OptimizationController(historical_data=df).run_sweep(
        grid_steps=[0.002],
        profit_targets=[0.2],
        strategy_class=cls,
        strategy_params_grid=[params],
        return_full_results=True,
        initial_cash=cash,
        **SIGNAL,
    )
    assert full[0] is not None, summary.to_dict("records")
    return summary.iloc[0], full[0]


def _ctx(ts, price, **kw):
    fields = dict(
        timestamp=ts,
        open=price,
        high=price,
        low=price,
        close=price,
        cash=100_000.0,
        equity=100_000.0,
        peak_equity=100_000.0,
        drawdown=0.0,
        open_lot_count=0,
        bar_index=0,
    )
    fields.update(kw)
    return MarketContext(**fields)


# ------------------------------------------------------------ registration


def test_registered_and_may_realise_a_loss_only_through_the_regime_exit():
    assert STRATEGIES["forecast_window"] is ForecastWindowSizing
    assert may_realize_loss("forecast_window", {})


def test_the_run_form_sees_every_parameter():
    params = inspect.signature(ForecastWindowSizing).parameters
    assert {"per_lot_pct", "dd_budget", "turbulent_grid_scale", "window_from", "cap_range"} <= set(
        params
    )
    assert _PARAM_ENUMS["window_regime_exit"] == _PARAM_ENUMS["regime_exit"]


def test_the_forms_defaults_build_and_name_the_forecasts_window():
    s = ForecastWindowSizing(**STRATEGY_DEFAULTS["forecast_window"])
    assert str(s.window_from) == "2026-12-14" and str(s.window_until) == "2027-04-30"
    assert s.caps["CRASH"] and s.caps["RANGE"] and s.window_regime_exit == "profitable"


def test_bad_settings_are_refused():
    ok = STRATEGY_DEFAULTS["forecast_window"]
    for bad in (
        {"bear_line": 0.01},
        {"crash_line": -0.01},
        {"range_top": 0.03},
        {"cap_range": "x:0.5"},
        {"cap_bull": "0.0:1.5"},
        {"turbulent_grid_states": "RANGE,SIDEWAYS"},
        {"window_regime_exit": "some"},
        {"window_until": "2026-01-01"},
        {"band_trim_minutes": "400"},
    ):
        with pytest.raises(ConfigurationError):
            ForecastWindowSizing(**{**ok, **bad})


def test_a_schedule_is_linear_between_knots_and_flat_beyond():
    knots = parse_schedule("0.06:0.05,-0.05:0.6,0.0:0.4", "cap_range")
    assert knots == ((-0.05, 0.6), (0.0, 0.4), (0.06, 0.05))
    assert schedule_at(knots, -0.30) == 0.6
    assert schedule_at(knots, -0.025) == pytest.approx(0.5)
    assert schedule_at(knots, 0.03) == pytest.approx(0.225)
    assert schedule_at(knots, 0.5) == 0.05
    assert schedule_at((), 0.0) == 1.0


# ------------------------------------------------------------ no window


def test_without_a_window_it_is_daily_harvest_exactly(ohlcv, base):
    row_a, a = _run(ohlcv, DailyHarvestDrawdownSizing, base)
    row_b, b = _run(ohlcv, ForecastWindowSizing, base)
    assert fixture.blotter_digest(a.trade_blotter) == fixture.blotter_digest(b.trade_blotter)
    for column in ("Final Equity", "Trade Count", "Signal Exit Count"):
        assert row_a[column] == row_b[column], column


# ------------------------------------------------------------ the level


def _drive(s, closes, start="2027-01-04"):
    """One bar a session at each close: the strategy's session bookkeeping."""
    days = pd.bdate_range(start, periods=len(closes))
    for d, c in zip(days, closes, strict=True):
        s.record_tick(_ctx(pd.Timestamp(f"{d.date()} 10:00", tz="America/New_York"), float(c)))
    return days


def test_the_level_read_from_a_daily_reset_fund_is_the_index_move():
    rng = np.random.default_rng(7)
    r = rng.normal(0.0, 0.02, 80)  # 32% a year, the forecast's volatility
    index = np.concatenate([[1.0], np.cumprod(1 + r)])
    fund = 50.0 * np.concatenate([[1.0], np.cumprod(1 + 3 * r)])
    s = ForecastWindowSizing(
        **{**STRATEGY_DEFAULTS["forecast_window"], "window_from": "2027-01-04"},
        index_cost_pct=0.0,
    )
    # one extra session so the last close is read at the next session's open
    _drive(s, [*fund, fund[-1]])
    assert s.index_level == pytest.approx(index[-1] - 1.0, abs=0.006)
    # undoing only the 3x (no drag) would read the index a few points low
    assert abs((fund[-1] / fund[0]) ** (1 / 3) - index[-1]) > 0.005


def test_the_branch_moves_only_on_the_forecasts_lines():
    # An unleveraged fund (no variance drag), so the level is the price move
    # and the test is about the lines alone.
    s = ForecastWindowSizing(
        **{**STRATEGY_DEFAULTS["forecast_window"], "window_from": "2027-01-04"},
        index_cost_pct=0.0,
        index_leverage=1.0,
    )

    def fund(x):
        return 100.0 * (1.0 + x)

    path = [0.0, 0.05, 0.11, 0.02, -0.01, -0.06, -0.13, -0.08, 0.05, 0.05]
    seen = []
    days = pd.bdate_range("2027-01-04", periods=len(path) + 1)
    for d, x in zip(days, [*path, path[-1]], strict=True):
        s.record_tick(_ctx(pd.Timestamp(f"{d.date()} 10:00", tz="America/New_York"), fund(x)))
        seen.append(s.branch)
    # each close is read at the next session's open
    assert seen[1:] == [
        "RANGE",  # 0%
        "RANGE",  # +5%
        "BULL",  # +11%: above the range top
        "BULL",  # +2%: still above the anchor
        "RANGE",  # -1%: the recovery is off
        "BEAR",  # -6%: below the bear line
        "CRASH",  # -13%: below the shallow bear's floor
        "CRASH",  # -8%: a bear leaves only above the recover line
        "RANGE",  # +5%: above it
        "RANGE",
    ]


# ------------------------------------------------------------ the cap


def test_the_cap_counts_what_the_lots_cost_not_what_they_are_worth():
    s = ForecastWindowSizing(
        **{**STRATEGY_DEFAULTS["forecast_window"], "window_from": "2027-01-04"}
    )
    _drive(s, [100.0, 100.0])
    assert s._window_open and s.branch == "RANGE"
    cap = s.cap_at(100.0)
    s._lot_cost = {"A": 30_000.0}
    # The lots have fallen to half their cost: market exposure is 15k, but the
    # room is the cap less the 30k they cost.
    ctx = _ctx(
        pd.Timestamp("2027-01-06 11:00", tz="America/New_York"),
        100.0,
        equity=85_000.0,
        cash=70_000.0,
    )
    assert s._budget_room(ctx) == pytest.approx(cap * 85_000.0 - 30_000.0)


def test_inside_the_window_nothing_sells_below_cost_and_the_cap_holds(ohlcv, base):
    days = sorted({ts.date() for ts in ohlcv.index})
    regime = {d: (i // 20) % 2 == 0 for i, d in enumerate(days)}
    params = {
        **base,
        "regime_by_date": regime,
        "per_lot_pct": 0.02,
        "window_from": str(days[1]),
        "turbulent_grid_scale": 1.0,
        "cap_range": "-0.05:0.3,0.0:0.2,0.06:0.05",
        "cap_bull": "0.0:0.3",
        "cap_bear": "-0.12:0.2,-0.05:0.1",
        "cap_crash": "-0.25:0.2,-0.12:0.05",
    }
    _, run = _run(ohlcv, ForecastWindowSizing, params)
    b = run.trade_blotter
    sells = b[b["side"] == "sell"]
    assert len(sells) > 0
    assert (sells["profit_realized"].astype(float) >= -1e-8).all()
    # The same book without the caps holds far more; with them the book stays
    # near the largest cap (30%), its lots' gains aside.
    _, uncapped = _run(
        ohlcv,
        DailyHarvestDrawdownSizing,
        {
            k: v
            for k, v in params.items()
            if k not in {"window_from", "cap_range", "cap_bull", "cap_bear", "cap_crash"}
        }
        | {"regime_exit": "profitable"},
    )
    assert _max_exposure(run, ohlcv) < _max_exposure(uncapped, ohlcv)
    assert _max_exposure(run, ohlcv) <= 0.3 * 100_000.0 * 1.6


def _max_exposure(result, df) -> float:
    """The most the run held, at market: shares held after each bar x its close."""
    b = result.trade_blotter
    held = np.zeros(len(df))
    sign = np.where(b["side"].to_numpy() == "buy", 1.0, -1.0)
    np.add.at(held, b["bar_index"].to_numpy(int), sign * b["qty"].to_numpy(float))
    return float((np.cumsum(held) * df["close"].to_numpy(float)).max())


def test_the_window_closes_after_window_until():
    s = ForecastWindowSizing(
        **{
            **STRATEGY_DEFAULTS["forecast_window"],
            "window_from": "2027-01-04",
            "window_until": "2027-01-08",
        }
    )
    _drive(s, [100.0] * 8)
    assert not s._window_open and s.cap_at(100.0) is None
    # ... and the turbulent grid is the window's: off once it has closed
    assert s._window_done


# ------------------------------------------------------------ live


class _Lot:
    def __init__(self, oid, shares, price, target=0.2, tag=None):
        self.order_id, self.shares, self.buy_price = oid, shares, price
        self.profit_target, self.entry_tag = target, tag


def test_a_restarted_trader_counts_its_open_lots_toward_the_cap():
    """A live trader starts every session cold. Its open lots' cost must be
    committed from resume, not from the first walk: a session with no day
    part open walks nothing on its first bar, and the cap would read zero."""
    s = ForecastWindowSizing(
        **{**STRATEGY_DEFAULTS["forecast_window"], "window_from": "2027-01-04"}
    )
    _drive(s, [100.0, 100.0])
    s.resume([_Lot("A", 100, 120.0), _Lot("B", 50, 110.0), _Lot("S", 10, 90.0, tag="seed")])
    # The seed is the owner's bet and is not capped, as in a backtest.
    assert s.committed() == pytest.approx(100 * 120.0 + 50 * 110.0)
    ctx = _ctx(pd.Timestamp("2027-01-06 11:00", tz="America/New_York"), 100.0)
    assert s._budget_room(ctx) == pytest.approx(s.cap_at(100.0) * 100_000.0 - 17_500.0)
    # A second resume replaces the count; it never adds to it.
    s.resume([_Lot("A", 100, 120.0)])
    assert s.committed() == pytest.approx(12_000.0)


def test_a_cold_start_replays_the_window_into_the_same_level_and_branch():
    """The live loop replays history through record_tick with a neutral
    portfolio (no cash, no equity) before the first tick: the anchor, the
    level and the branch come out as a strategy that watched every bar."""
    closes = [100.0, 95.0, 88.0, 82.0, 80.0, 85.0, 92.0, 100.0, 108.0, 115.0]
    params = {**STRATEGY_DEFAULTS["forecast_window"], "window_from": "2027-01-05"}
    watched = ForecastWindowSizing(**params)
    _drive(watched, closes)
    cold = ForecastWindowSizing(**params)
    assert cold.live_history_sessions() >= 95  # the window's whole length
    days = pd.bdate_range("2027-01-04", periods=len(closes))
    for d, c in zip(days, closes, strict=True):
        ts = pd.Timestamp(f"{d.date()} 10:00", tz="America/New_York")
        cold.record_tick(_ctx(ts, c, cash=0.0, equity=0.0, peak_equity=0.0))
    for name in ("_index_anchor", "index_level", "index_low", "branch", "branch_changes"):
        assert getattr(cold, name) == pytest.approx(getattr(watched, name)), name
    assert watched.branch_changes > 0  # the path did cross a line


def test_the_live_profile_is_the_committed_default():
    """config/live_profiles/forecast-window-aggressive-tqqq.yaml trades what the
    study measured: the committed defaults, step 0.2% and target 20%, with no
    report database (the window's sessions read the fund's own volatility)."""
    from pathlib import Path

    import yaml

    root = Path(__file__).resolve().parents[2]
    profile = yaml.safe_load(
        (root / "config/live_profiles/forecast-window-aggressive-tqqq.yaml").read_text(
            encoding="utf-8"
        )
    )
    assert profile["strategy_id"] == "forecast_window"
    assert profile["strategy_params"] == STRATEGY_DEFAULTS["forecast_window"]
    assert profile["step"] == 0.002 and profile["profit_target"] == 0.2
    assert profile["symbols"] == ["TQQQ"]
    assert "forecast_from_db" not in profile["strategy_params"]
