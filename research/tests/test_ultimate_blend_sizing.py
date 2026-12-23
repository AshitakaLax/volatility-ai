"""research/strategies/ultimate_blend_sizing.py:
- the incremental target is the vectorised formula, session for session;
- warm-up carries every part's history, and a lookback that has not filled
  under-invests rather than guessing;
- a cut sells exactly the excess, splitting the last lot, and only as a
  signal exit;
- the engine trades the internal target exactly like the injected map;
- the registration, the form and the constructor agree."""

from __future__ import annotations

import inspect
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from engine.core.config import BacktestConfig
from engine.core.exceptions import ConfigurationError
from research.optimization.optimization_controller import OptimizationController
from research.strategies.param_schema import STRATEGY_DEFAULTS
from research.strategies.strategy_registry import STRATEGIES, may_realize_loss
from research.strategies.ultimate_blend_sizing import BlendSignal, UltimateBlendSizing
from research.strategies.ultimate_rsp_sizing import RspTimingSignal
from research.tests.test_ultimate_ursp_sizing import _daily, _sessions

VOTES = {
    "pd_periods": (5, 8),
    "pd_lookbacks": (20, 30),
    "ad_params": ((3, 10),),
    "ad_lookbacks": (20,),
}
PARTS = {
    "calm_periods": (4, 6),
    "calm_lookbacks": (15, 30),
    "bear_window": 40,
    "bear_gates": ((0.05, 0.15), (0.08, 0.2)),
}
FORM = {
    "pd_periods": "5,8",
    "pd_lookbacks": "20,30",
    "ad_params": "3/10",
    "ad_lookbacks": "20",
    "calm_periods": "4,6",
    "calm_lookbacks": "15,30",
    "bear_window": 40,
    "bear_gates": "0.05/0.15,0.08/0.2",
}


def _signal(scale=1.0) -> BlendSignal:
    return BlendSignal(exposure_scale=scale, **PARTS, **VOTES)


def _by_session(signal, minutes) -> dict:
    """{session: target} as a strategy sees it: from the session's first bar."""
    out, day = {}, None
    for ts, row in minutes.iterrows():
        signal.observe(ts, row["high"], row["low"], row["close"], row["volume"])
        if ts.date() != day:
            day = ts.date()
            if signal.target is not None:
                out[day] = signal.target
    return out


def _reference(minutes, scale=1.0) -> dict:
    daily = _daily(minutes)
    votes, seen = RspTimingSignal(**VOTES), []
    for ts, row in daily.iterrows():
        votes.observe(ts, row["high"], row["low"], row["close"], row["volume"])
        seen.append(votes.target)
    vote = pd.Series(seen, index=daily.index, dtype=float).shift(-1)
    prev = daily["close"].shift(1)
    true_range = pd.concat(
        [daily["high"] - daily["low"], (daily["high"] - prev).abs(), (daily["low"] - prev).abs()],
        axis=1,
    ).max(axis=1)
    calm = 0.0
    for p in PARTS["calm_periods"]:
        natr = true_range.ewm(alpha=1 / p, adjust=False, min_periods=p).mean() / daily["close"]
        for lookback in PARTS["calm_lookbacks"]:
            calm = calm + (1 - natr.rolling(lookback).rank(pct=True)).fillna(0.0) / 4
    under = 1 - daily["close"] / daily["close"].rolling(40, min_periods=1).max()
    gate = sum(((full - under) / (full - start)).clip(0, 1) for start, full in PARTS["bear_gates"])
    target = (scale * (vote + calm)).clip(upper=1.0) * gate / 2
    days = [t.date() for t in daily.index]
    return {days[i + 1]: float(target.iloc[i]) for i in range(len(days) - 1)}


@pytest.mark.parametrize("scale", [1.0, 0.5])
def test_the_target_is_the_formula_session_for_session(scale):
    minutes = _sessions()
    got = _by_session(_signal(scale), minutes)
    assert got == pytest.approx(_reference(minutes, scale))
    assert min(got.values()) == 0.0  # the crash shut the gate
    assert len({round(v, 6) for v in got.values()}) > 40  # and it moves by degrees


def test_warm_up_lands_where_replaying_the_minutes_does():
    minutes = _sessions()
    days = sorted({t.date() for t in minutes.index})
    history = minutes[[t.date() < days[90] for t in minutes.index]]
    rest = minutes[[t.date() >= days[90] for t in minutes.index]]
    seeded, replayed = _signal(), _signal()
    assert seeded.warm_up(_daily(history)) == 90
    _by_session(replayed, history)
    assert _by_session(seeded, rest) == pytest.approx(_by_session(replayed, rest))


def test_its_history_covers_every_part():
    assert _signal().history_sessions == 40  # the bear window binds
    assert UltimateBlendSizing().live_history_sessions() == (42 - 1 + 250) + 150
    slow = UltimateBlendSizing(calm_lookbacks="500")
    assert slow.live_history_sessions() == (20 - 1 + 500) + 150


def test_an_unfilled_lookback_counts_as_not_calm():
    signal = _signal()
    _by_session(signal, _sessions(n=20))
    # 19 closed sessions: the 15-session lookbacks have filled (a 4-session
    # NATR has 16 values), the 30-session ones have not.
    assert 0.0 <= signal.calm <= 0.5


def _run(minutes, **params):
    summary, full = OptimizationController(historical_data=minutes).run_sweep(
        grid_steps=[0.001],
        profit_targets=[10.0],
        strategy_class=UltimateBlendSizing,
        strategy_params_grid=[params],
        return_full_results=True,
        initial_cash=100_000.0,
        fill_model="intrabar",
        intrabar_fill="causal",
        allow_signal_exit=True,
    )
    assert full[0] is not None, summary.to_dict("records")
    return full[0]


def test_the_engine_trades_the_target_like_the_injected_map():
    minutes = _sessions()
    own = _run(minutes, **FORM)
    injected = _run(minutes, exposure_by_date=_reference(minutes))
    assert len(own.trade_blotter) > 10
    pd.testing.assert_frame_equal(own.trade_blotter, injected.trade_blotter)


def _exposure_after(result, minutes) -> pd.Series:
    """Shares held x close / equity at each session's end."""
    blotter = result.trade_blotter
    signed = np.where(blotter["side"] == "buy", 1.0, -1.0) * blotter["qty"].astype(float)
    held = np.zeros(len(minutes))
    np.add.at(held, blotter["bar_index"].to_numpy(int), signed)
    exposure = np.cumsum(held) * minutes["close"].to_numpy() / result.equity_curve.to_numpy()
    return pd.Series(exposure, index=[t.date() for t in minutes.index]).groupby(level=0).last()


def test_a_cut_lands_on_the_target_by_splitting_a_lot():
    minutes = _sessions(n=60)
    days = sorted({t.date() for t in minutes.index})
    plan = {d: (0.9 if i < 20 else 0.35) for i, d in enumerate(days)}
    result = _run(minutes, exposure_by_date=plan, rebalance_band=0.2)
    sells = result.trade_blotter[result.trade_blotter["side"] == "sell"]
    assert set(sells["sell_reason"]) == {"signal_exit"}
    after = _exposure_after(result, minutes)
    assert after[days[20]] == pytest.approx(0.35, abs=0.02)
    # One lot was bought; the cut sold part of it, and the rest stayed open.
    assert len(sells[sells["bar_index"] < 21 * 14]) == 1


def test_whole_shares_never_trades_a_fraction():
    blotter = _run(_sessions(), whole_shares=True, **FORM).trade_blotter
    qty = blotter["qty"].astype(float)
    assert len(qty) > 10 and np.allclose(qty, qty.round(), atol=1e-6)


@pytest.mark.parametrize(
    "bad",
    [
        {"bear_gates": ""},
        {"bear_gates": "0.5"},
        {"bear_gates": "0.6/0.3"},
        {"calm_periods": "0"},
        {"calm_lookbacks": "x"},
        {"exposure_scale": 0.0},
        {"bear_window": 1},
    ],
)
def test_bad_settings_are_refused(bad):
    with pytest.raises(ConfigurationError):
        UltimateBlendSizing(**bad)


def test_registered_with_the_constructors_defaults():
    assert STRATEGIES["ultimate_blend"] is UltimateBlendSizing
    assert may_realize_loss("ultimate_blend", {})
    constructor = {
        name: p.default for name, p in inspect.signature(UltimateBlendSizing).parameters.items()
    }
    for name, value in STRATEGY_DEFAULTS["ultimate_blend"].items():
        assert constructor[name] == value, name


def test_the_pinned_config_is_those_defaults_with_the_signal_exit_on():
    path = Path(__file__).resolve().parents[2] / "config" / "ultimate_blend_tqqq.yaml"
    config = BacktestConfig.from_yaml(path)
    config.validate()
    assert config.strategy.strategy_id == "ultimate_blend"
    assert dict(config.strategy.strategy_params) == STRATEGY_DEFAULTS["ultimate_blend"]
    assert config.to_run_sweep_kwargs(UltimateBlendSizing)["allow_signal_exit"] is True


def test_live_a_cut_sells_part_of_a_lot_and_the_rest_stays(tmp_path):
    """The live loop's own tick, broker answers included: up to 90% on the
    first session, down to 35% on the second, both an hour in."""
    from datetime import timedelta

    from engine.core.persistence import LedgerStore
    from engine.tests.test_live_trading_loop import (
        BASE_TS,
        FakeBroker,
        FakeMarketData,
        make_config,
        make_loop,
    )

    config = make_config(step=0.001, profit_target=10.0)
    object.__setattr__(config.execution, "allow_signal_exit", True)
    first, second = BASE_TS.date(), (BASE_TS + timedelta(days=1)).date()
    opening = pd.Timestamp(f"{first} 09:30", tz="America/New_York").tz_convert("UTC")
    strategy = UltimateBlendSizing(exposure_by_date={first: 0.9, second: 0.35}, whole_shares=True)
    broker, market = FakeBroker(), FakeMarketData()
    store = LedgerStore(str(tmp_path / "live.db"))
    loop = make_loop(store, broker, market, config=config, strategy=strategy)

    def tick(day, minute, price):
        market.push(price, ts=opening + timedelta(days=day, minutes=minute))
        return loop.run_once()

    tick(0, 59, 100.0)
    assert broker.buys == []  # not yet an hour in
    tick(0, 60, 100.0)
    [(symbol, value, buy_id)] = broker.buys
    assert symbol == "TQQQ" and value == pytest.approx(90_000.0, rel=1e-6)
    broker.fill(buy_id, 900.0, 100.0)
    tick(0, 61, 100.0)
    assert loop.ledger.total_open_shares == 900.0

    tick(1, 59, 110.0)
    assert broker.sells == []
    tick(1, 60, 110.0)
    [(_, qty, _, sell_id)] = broker.sells
    equity = 10_000.0 + 900 * 110.0
    assert qty == float(int((900 * 110.0 / equity - 0.35) * equity / 110.0))
    broker.fill(sell_id, qty, 110.0)
    tick(1, 61, 110.0)
    [lot] = loop.ledger.open_lots
    assert lot.shares == 900.0 - qty and lot.buy_price == pytest.approx(100.0)
    assert lot.shares * 110.0 / equity == pytest.approx(0.35, abs=0.002)
    tick(1, 120, 90.0)
    assert len(broker.sells) == 1 and len(broker.buys) == 1  # once a session
    store.close()
