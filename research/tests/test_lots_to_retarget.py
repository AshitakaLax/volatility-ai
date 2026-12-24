"""SizingStrategy.lots_to_retarget: which lots a retargeting walk asks.

A strategy that narrows the walk promises that adjust_profit_target would have
answered None for every lot it leaves out, and changed nothing. Pinned here:
- a class that overrides adjust_profit_target answers lots_to_retarget itself,
  so none inherits a parent's promise about the parent's rule;
- a run with the narrowed walk is the run that asks every lot, trade for trade.
"""

from __future__ import annotations

import pandas as pd
import pytest

from engine.core.sizing import SizingStrategy
from research.composition import catalog
from research.composition.book_exits import DailyUltimateExit, UltimateExit
from research.composition.composed_strategy import ComposedStrategy
from research.optimization.optimization_controller import OptimizationController
from research.strategies.daily_ultimate_forms import DailyUltimateForms
from research.strategies.strategy_registry import STRATEGIES
from tests.fixtures import composition_baseline as fixture

DAY_PARTS = {
    "whole_shares": True,
    "day_fraction": 0.5,
    "day_close_minute": 375,
    "day_k": 0.25,
    "day_target_min": 0.002,
    "day_target_max": 0.04,
    "swing_target": 0.2,
}
CASES = {
    "ultimate": {},
    "daily_ultimate": {"eod_harvest_minute": 375, "harvest_min_gain": 0.002},
    "forecast_harvest": DAY_PARTS,
    "daily_harvest_dd": {**DAY_PARTS, "dd_budget": 0.4, "turbulent_grid_scale": 0.5},
    "forecast_window": {**DAY_PARTS, "dd_budget": 0.4},
}


def _definer(cls: type, name: str) -> type:
    return next(k for k in cls.__mro__ if name in vars(k))


def _classes() -> list[type]:
    return sorted(
        set(STRATEGIES.values()) | {UltimateExit, DailyUltimateExit, DailyUltimateForms}, key=str
    )


@pytest.mark.parametrize("cls", _classes(), ids=lambda c: c.__name__)
def test_no_class_inherits_a_promise_about_another_classs_rule(cls):
    if not issubclass(cls, SizingStrategy):
        pytest.skip("duck-typed: asked about every lot")
    rule, promise = _definer(cls, "adjust_profit_target"), _definer(cls, "lots_to_retarget")
    if promise is SizingStrategy:
        return  # every lot is asked
    order = cls.__mro__
    assert order.index(promise) <= order.index(rule), (
        f"{rule.__name__} overrides adjust_profit_target but {promise.__name__} "
        "says which lots to ask: override lots_to_retarget beside it"
    )


def _run(ohlcv, cls, params):
    summary, full = OptimizationController(historical_data=ohlcv).run_sweep(
        grid_steps=[0.002],
        profit_targets=[0.2],
        strategy_class=cls,
        strategy_params_grid=[params],
        return_full_results=True,
        initial_cash=100_000.0,
        fill_model="intrabar",
        intrabar_fill="causal",
        allow_signal_exit=True,
    )
    assert full[0] is not None, summary.to_dict("records")
    return full[0]


@pytest.mark.parametrize("strategy_id", sorted(CASES))
def test_the_narrowed_walk_trades_exactly_as_the_full_one(strategy_id, monkeypatch):
    ohlcv = fixture.load_ohlcv()
    base = next(c for c in fixture.CASES if c.name == "ultimate").params(ohlcv)
    params = {**base, **CASES[strategy_id]}
    cls = STRATEGIES[strategy_id]
    assert _definer(cls, "lots_to_retarget") is not SizingStrategy

    asked = {"narrowed": 0, "all": 0}
    chosen = cls.lots_to_retarget

    def counting(self, open_lots, context):
        lots = chosen(self, open_lots, context)
        asked["narrowed"] += len(lots)
        asked["all"] += len(open_lots)
        return lots

    monkeypatch.setattr(cls, "lots_to_retarget", counting)
    narrowed = _run(ohlcv, cls, params)
    monkeypatch.setattr(cls, "lots_to_retarget", lambda self, open_lots, context: open_lots)
    full = _run(ohlcv, cls, params)

    assert not narrowed.trade_blotter.empty
    pd.testing.assert_frame_equal(narrowed.trade_blotter, full.trade_blotter)
    pd.testing.assert_series_equal(narrowed.equity_curve, full.equity_curve)
    assert 0 < asked["narrowed"] < asked["all"]


@pytest.mark.parametrize("buy", ["hf_local_reference", "ultimate"])
@pytest.mark.parametrize("sell", ["trailing", "scale_out", "scale_out_trail", "ultimate_exit"])
def test_a_pairs_narrowed_walk_trades_exactly_as_the_full_one(buy, sell, monkeypatch):
    ohlcv = fixture.load_ohlcv()
    params = {
        side: {"id": policy, "params": catalog.defaults_for(side, policy)}
        for side, policy in (("buy", buy), ("sell", sell))
    }
    params["buy"]["params"]["bars_per_day"] = fixture.BARS_PER_DAY
    narrowed = _run(ohlcv, ComposedStrategy, params)
    monkeypatch.setattr(
        ComposedStrategy, "lots_to_retarget", lambda self, open_lots, context: open_lots
    )
    full = _run(ohlcv, ComposedStrategy, params)
    pd.testing.assert_frame_equal(narrowed.trade_blotter, full.trade_blotter)
    pd.testing.assert_series_equal(narrowed.equity_curve, full.equity_curve)
