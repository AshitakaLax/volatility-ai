"""tools/algo_eval.py: causal execution, the causality audit, the
circular-shift null, correction windows, the scorecard and the tier, and
the artifacts a run writes. Synthetic data only."""

from __future__ import annotations

import json
import math

import numpy as np
import pandas as pd
import pytest

from tools import algo_eval as ev


def _bars(close, opens=None) -> pd.DataFrame:
    index = pd.bdate_range("2010-01-04", periods=len(close))
    frame = pd.DataFrame({"close": np.asarray(close, dtype=float)}, index=index)
    if opens is not None:
        frame["open"] = np.asarray(opens, dtype=float)
    return frame


def _momentum_market(n=3000, seed=3, mu=0.002, switch=1 / 50) -> pd.DataFrame:
    """A market whose drift flips between +mu and -mu in regimes lasting
    about 1/switch sessions, so trailing returns carry information about
    the next ones (a trailing momentum rule scores at the 99th-100th null
    percentile on every seed tried)."""
    rng = np.random.default_rng(seed)
    state = np.ones(n)
    flips = rng.random(n) < switch
    for i in range(1, n):
        state[i] = -state[i - 1] if flips[i] else state[i - 1]
    returns = mu * state + rng.normal(0, 0.01, n)
    return _bars(100 * np.cumprod(1 + returns))


def trailing_momentum(bars, lookback=20):
    past = bars["close"] / bars["close"].shift(lookback) - 1.0
    return (past > 0).astype(float).where(past.notna())


def centred_mean(bars, window=21):
    mean = bars["close"].rolling(window, center=True).mean()
    return (bars["close"] > mean).astype(float).where(mean.notna())


def peeks_tomorrow(bars):
    return (bars["close"].shift(-1) > bars["close"]).astype(float)


def full_sample_zscore(bars):
    z = (bars["close"] - bars["close"].mean()) / bars["close"].std()
    return (z < 0).astype(float)


def constant_half(bars):
    return pd.Series(0.5, index=bars.index)


# ---------------------------------------------------------------- execution


def test_next_close_holds_the_decision_from_the_following_close():
    bars = _bars([100, 110, 121, 133.1, 146.41])
    decisions = np.array([1.0, 0.0, 1.0, 1.0, 1.0])
    ret, held = ev.apply_execution(decisions, bars, "next_close", cost_bps=0, cash_yield=0)
    assert np.isnan(ret[:2]).all()
    # held[t] = decision[t-2]
    np.testing.assert_allclose(held[2:], [1.0, 0.0, 1.0])
    np.testing.assert_allclose(ret[2:], [0.10, 0.0, 0.10], atol=1e-12)


def test_same_close_is_one_session_sooner():
    bars = _bars([100, 110, 121])
    ret, held = ev.apply_execution(np.array([1.0, 0.0, 0.0]), bars, "same_close", 0, 0)
    np.testing.assert_allclose(held[1:], [1.0, 0.0])
    np.testing.assert_allclose(ret[1:], [0.10, 0.0], atol=1e-12)


def test_next_open_splits_overnight_and_intraday():
    # close 100 -> open 102 (overnight +2%) -> close 105.06 (intraday +3%)
    bars = _bars([100, 105.06, 105.06], opens=[100, 102, 105.06])
    ret, held = ev.apply_execution(np.array([1.0, 1.0, 1.0]), bars, "next_open", 0, 0)
    # Day 1: entered at the open, so only the intraday move counts.
    assert ret[1] == pytest.approx(0.03)
    # Day 2: held overnight (flat) and intraday (flat).
    assert ret[2] == pytest.approx(0.0)
    np.testing.assert_allclose(held[1:], [1.0, 1.0])


def test_costs_are_charged_on_turnover_and_cash_earns_its_yield():
    bars = _bars([100.0] * 6)
    decisions = np.array([1.0, 0.0, 1.0, 1.0, 0.0, 0.0])
    ret, _ = ev.apply_execution(decisions, bars, "next_close", cost_bps=10, cash_yield=0.0)
    np.testing.assert_allclose(ret[2:], [-0.001, -0.001, -0.001, 0.0], atol=1e-12)
    ret, _ = ev.apply_execution(np.zeros(6), bars, "next_close", cost_bps=0, cash_yield=0.05)
    daily = 1.05 ** (1 / 252) - 1
    np.testing.assert_allclose(ret[2:], daily, rtol=1e-9)


# ---------------------------------------------------------------- metrics and windows


def test_metrics_of_a_known_path():
    ret = np.array([0.10, -0.20, 0.25])
    m = ev.metrics(ret, np.array([1.0, 1.0, 0.0]))
    assert m["total_return"] == pytest.approx(1.1 * 0.8 * 1.25 - 1)
    assert m["max_drawdown"] == pytest.approx(-0.20)
    assert m["exposure_mean"] == pytest.approx(2 / 3)
    assert ev.metrics(np.array([]))["cagr"] == 0.0


def test_percentile_is_mid_rank():
    dist = np.array([1.0, 2.0, 3.0, 4.0])
    assert ev.percentile_of(0.0, dist) == 0.0
    assert ev.percentile_of(5.0, dist) == 100.0
    assert ev.percentile_of(2.0, dist) == pytest.approx(37.5)


def test_correction_windows_are_peak_to_trough_episodes():
    close = pd.Series(
        [100, 120, 110, 100, 115, 130, 125, 128, 140, 130, 120],
        index=pd.bdate_range("2020-01-01", periods=11),
    )
    windows = ev.correction_windows(close, 0.10)
    assert [(w["peak"], w["trough"]) for w in windows] == [
        ("2020-01-02", "2020-01-06"),  # 120 -> 100
        ("2020-01-13", "2020-01-15"),  # 140 -> 120, still open at the end
    ]
    assert windows[0]["depth"] == pytest.approx(100 / 120 - 1)


def test_null_shifts_are_distinct_and_away_from_zero():
    shifts = ev.null_shifts(500, 100, seed=1)
    assert len(set(shifts)) == 100 and shifts.min() >= 21 and shifts.max() <= 479
    assert ev.null_shifts(30, 10, seed=1).size == 0


# ---------------------------------------------------------------- causality audit


@pytest.mark.parametrize(
    ("fn", "ok"),
    [
        (trailing_momentum, True),
        (centred_mean, False),
        (peeks_tomorrow, False),
        (full_sample_zscore, False),
    ],
)
def test_the_audit_catches_lookahead(fn, ok):
    bars = _momentum_market(600)
    result = ev.causality_audit(
        fn, bars, {}, None, to_series=lambda o: ev._as_decisions(o, bars.index, False, 1.0)
    )
    assert result["ok"] is ok, result


def _monthly(bars, months=10, leak=False):
    """Faber's rule on month-end closes. leak=True applies each month's own
    verdict to every day of that month, reading its last close early."""
    close = bars["close"]
    period = close.index.to_period("M")
    month_close = close.groupby(period).last()
    sma = month_close.rolling(months).mean()
    verdict = (month_close > sma).astype(float).where(sma.notna())
    by_month = verdict if leak else verdict.shift(1)
    return pd.Series(by_month.reindex(period).to_numpy(), index=bars.index)


def test_the_default_audit_catches_a_leak_through_a_month_end():
    """Found by a test run: eight cuts let this leak through; the default
    audit is dense enough to catch it, and the causal form still passes."""
    bars = _momentum_market(3000)
    to_series = lambda o: ev._as_decisions(o, bars.index, False, 1.0)  # noqa: E731
    leaky = ev.causality_audit(
        lambda b: _monthly(b, leak=True), bars, {}, None, to_series=to_series
    )
    causal = ev.causality_audit(lambda b: _monthly(b), bars, {}, None, to_series=to_series)
    assert leaky["ok"] is False and leaky["cuts"] >= 100
    assert causal["ok"] is True


def test_zero_cuts_means_every_session():
    bars = _momentum_market(300)
    result = ev.causality_audit(
        trailing_momentum,
        bars,
        {},
        None,
        n_cuts=0,
        to_series=lambda o: ev._as_decisions(o, bars.index, False, 1.0),
    )
    valid = trailing_momentum(bars).dropna()
    assert result["ok"] and result["cuts"] == len(valid) - 2 - 5 + 1


# ---------------------------------------------------------------- reading bars


def test_a_bare_date_stays_that_session(tmp_path):
    """Found by a test run: dates were read as midnight UTC and moved back a
    day into New York, so Monday's bar became Sunday's."""
    path = tmp_path / "X.csv"
    path.write_text(
        "timestamp,open,high,low,close,volume\n"
        "2024-01-08,10,11,9,10.5,100\n2024-01-09,10.5,11,10,10.8,100\n",
        encoding="utf-8",
    )
    bars = ev.load_bars_csv(path)
    assert [d.date().isoformat() for d in bars.index] == ["2024-01-08", "2024-01-09"]
    assert list(bars.index.day_of_week) == [0, 1]


def test_close_stamps_and_minute_bars_are_dated_in_new_york(tmp_path):
    closes = tmp_path / "C.csv"
    closes.write_text(
        "timestamp,close\n2024-01-08 21:00:00+00:00,10\n2024-01-09 21:00:00+00:00,11\n",
        encoding="utf-8",
    )
    assert [d.date().isoformat() for d in ev.load_bars_csv(closes).index] == [
        "2024-01-08",
        "2024-01-09",
    ]
    minutes = tmp_path / "M.csv"
    minutes.write_text(
        "timestamp,open,high,low,close,volume\n"
        "2024-03-08 09:30:00-05:00,10,10,10,10,1\n"
        "2024-03-08 15:59:00-05:00,10,12,9,11,1\n"
        "2024-03-11 09:30:00-04:00,11,11,11,11,1\n"
        "2024-03-11 15:59:00-04:00,11,13,10,12,1\n",
        encoding="utf-8",
    )
    bars = ev.load_bars_csv(minutes)
    assert [d.date().isoformat() for d in bars.index] == ["2024-03-08", "2024-03-11"]
    assert bars.loc["2024-03-08", "close"] == 11 and bars.loc["2024-03-11", "high"] == 13


# ---------------------------------------------------------------- evaluation


def test_a_signal_with_real_timing_beats_its_null():
    bars = _momentum_market()
    cell = ev.evaluate_asset(trailing_momentum, bars, {}, None, "next_close", 0, 0, 200, 7, [])
    assert cell["timing"] == "present"
    assert cell["null"]["n"] == 200
    assert cell["null_pct_calmar"] > 90


def test_a_shuffled_copy_of_the_signal_has_no_edge_on_average():
    """A persistent on/off series drawn independently of the market: its
    percentiles scatter around the middle, as an exposure-matched null
    promises."""
    bars = _momentum_market()
    pcts = []
    for seed in range(6):
        rng = np.random.default_rng(100 + seed)
        state = np.ones(len(bars))
        flips = rng.random(len(bars)) < 1 / 30
        for i in range(1, len(bars)):
            state[i] = 1.0 - state[i - 1] if flips[i] else state[i - 1]
        unrelated = pd.Series(state, index=bars.index)
        cell = ev.evaluate_asset(
            lambda b, s=unrelated: s, bars, {}, None, "next_close", 0, 0, 100, 7, []
        )
        pcts.append(cell["null_pct_calmar"])
    assert 15 < np.mean(pcts) < 85


def test_constant_exposure_has_no_timing():
    bars = _momentum_market(800)
    cell = ev.evaluate_asset(constant_half, bars, {}, None, "next_close", 0, 0, 50, 7, [])
    assert cell["timing"] == "none" and "null" not in cell


def test_corrections_are_scored_against_buy_and_hold():
    close = np.concatenate(
        [np.linspace(100, 150, 300), np.linspace(150, 90, 100), np.linspace(90, 160, 300)]
    )
    bars = _bars(close)
    windows = ev.correction_windows(bars["close"], 0.10)

    def out_after_falls(b):
        return (
            (b["close"] >= b["close"].rolling(10).max() * 0.97)
            .astype(float)
            .where(b["close"].notna())
        )

    cell = ev.evaluate_asset(out_after_falls, bars, {}, None, "next_close", 0, 0, 50, 7, windows)
    assert cell["corrections"]["n"] == 1
    assert cell["corrections"]["mean_excess"] > 0


# ---------------------------------------------------------------- scorecard and tier


def _card(**overrides) -> dict:
    card = {
        "causality_ok": True,
        "n_core": 6,
        "timing": "present",
        "skill_score": 80.0,
        "median_null_pct_calmar": 90.0,
        "breadth": 0.8,
        "harm_breadth": 0.0,
        "consistency": 0.8,
        "uplift_vs_null": 0.2,
        "robust_min_skill": 60.0,
        "corrections": {"median_mean_excess": 0.02, "improved": 9, "windows": 12},
    }
    card.update(overrides)
    return card


@pytest.mark.parametrize(
    ("overrides", "tier"),
    [
        ({}, "decisive"),
        ({"robust_min_skill": 30.0}, "strong"),
        ({"corrections": {"median_mean_excess": -0.01, "improved": 2, "windows": 12}}, "moderate"),
        ({"skill_score": 55.0, "breadth": 0.5, "consistency": 0.6}, "strong"),
        ({"skill_score": 30.0, "breadth": 0.3}, "moderate"),
        ({"skill_score": 12.0, "breadth": 0.0}, "marginal"),
        ({"skill_score": 0.0, "breadth": 0.0}, "negligible"),
        ({"skill_score": -30.0, "breadth": 0.0}, "harmful"),
        ({"skill_score": 5.0, "breadth": 0.0, "harm_breadth": 0.6}, "harmful"),
        ({"timing": "none"}, "negligible"),
        ({"causality_ok": False}, "invalid"),
        ({"n_core": 2}, "invalid"),
    ],
)
def test_suggested_tier(overrides, tier):
    assert ev.suggest_tier(_card(**overrides))[0] == tier


def test_probes_do_not_decide_the_tier():
    cell = lambda pct, years=10.0: {  # noqa: E731
        "strategy": {"years": years, "calmar": 1.0, "cagr": 0.1, "max_drawdown": -0.1},
        "buy_and_hold": {"calmar": 0.5, "cagr": 0.1, "max_drawdown": -0.2},
        "null": {"calmar_median": 0.5},
        "null_pct_calmar": pct,
        "timing": "present",
        "halves": {
            h: {"strategy_calmar": 1.0, "null_calmar_median": 0.5, "null_pct_calmar": pct}
            for h in ("first_half", "second_half")
        },
        "corrections": {"n": 0, "mean_excess": None, "improved": 0},
        "sharpe_daily": {"values": 2520, "mean": 0.0005, "std": 0.01, "skew": 0.0, "kurt": 3.0},
    }
    doc = {
        "mode": "exposure",
        "probes": ["BTC-USD"],
        "causality": {s: {"ok": True} for s in ("A", "B", "C", "BTC-USD")},
        "param_sets": [
            {
                "params": {},
                "assets": {"A": cell(95), "B": cell(92), "C": cell(90), "BTC-USD": cell(1)},
            }
        ],
    }
    card = ev.scorecard(doc)
    assert card["core_assets"] == ["A", "B", "C"]
    assert card["probes"]["BTC-USD"]["null_pct_calmar"] == 1
    assert card["skill_score"] == pytest.approx(84.0)
    assert card["suggested_tier"] == "decisive"
    doc["param_sets"][0]["assets"]["C"] = cell(90, years=2.0)
    assert ev.scorecard(doc)["suggested_tier"] == "invalid"  # two assets with enough history


# ---------------------------------------------------------------- end to end


SIGNAL_FILE = """
import pandas as pd

def signal(bars, lookback=40):
    past = bars["close"] / bars["close"].shift(lookback) - 1.0
    return (past > 0).astype(float).where(past.notna())

def inverse_vol(closes, window=60):
    vol = closes.pct_change().rolling(window).std()
    w = (1 / vol).div((1 / vol).sum(axis=1), axis=0)
    return w
"""


@pytest.fixture
def market_dir(tmp_path):
    for i, sym in enumerate(("AAA", "BBB", "CCC", "QQQ")):
        bars = _momentum_market(2000, seed=20 + i)
        frame = pd.DataFrame(
            {"timestamp": bars.index.strftime("%Y-%m-%d"), "close": bars["close"].round(6)}
        )
        frame.to_csv(tmp_path / f"yahoo_{sym}.csv", index=False)
    (tmp_path / "sig.py").write_text(SIGNAL_FILE, encoding="utf-8")
    return tmp_path


def test_run_writes_every_artifact(market_dir):
    out = market_dir / "evals" / "demo"
    code = ev.main(
        [
            "run",
            "--signal",
            f"{market_dir / 'sig.py'}:signal",
            "--assets",
            "AAA",
            "BBB",
            "CCC",
            "--probes",
            "QQQ",
            "--bars",
            str(market_dir),
            "--params",
            "lookback=40",
            "--params",
            "lookback=20",
            "--null",
            "60",
            "--out",
            str(out),
        ]
    )
    assert code == 0
    for name in ("run.json", "causality.json", "metrics.json", "scorecard.json", "report.md"):
        assert (out / name).is_file(), name
    run = json.loads((out / "run.json").read_text())
    assert run["execution"] == "next_close"  # closes only: no opens to trade at
    assert run["command"].startswith("python tools/algo_eval.py run --signal")
    assert all("sha256:" in v for v in run["data"].values())
    card = json.loads((out / "scorecard.json").read_text())
    assert card["causality_ok"] and card["core_assets"] == ["AAA", "BBB", "CCC"]
    assert card["suggested_tier"] in ev.THRESHOLDS or card["suggested_tier"] in (
        "decisive",
        "strong",
        "moderate",
        "marginal",
        "negligible",
        "harmful",
    )
    assert len(card["param_sets"]) == 2 and "QQQ" in card["probes"]
    assert "Suggested tier" in (out / "report.md").read_text()
    assert ev.main(["score", str(out)]) == 0


def test_allocator_mode_runs_one_portfolio(market_dir):
    out = market_dir / "evals" / "alloc"
    code = ev.main(
        [
            "run",
            "--mode",
            "allocator",
            "--signal",
            f"{market_dir / 'sig.py'}:inverse_vol",
            "--assets",
            "AAA",
            "BBB",
            "CCC",
            "--bars",
            str(market_dir),
            "--null",
            "40",
            "--out",
            str(out),
        ]
    )
    assert code == 0
    metrics = json.loads((out / "metrics.json").read_text())
    cell = metrics["param_sets"][0]["assets"]["portfolio"]
    assert cell["strategy"]["exposure_mean"] == pytest.approx(1.0, abs=1e-6)
    assert not math.isnan(cell["null_pct_calmar"])


def test_audit_command_fails_on_lookahead(market_dir):
    (market_dir / "bad.py").write_text(
        "def signal(bars):\n    return (bars['close'].shift(-1) > bars['close']).astype(float)\n",
        encoding="utf-8",
    )
    args = [
        "audit",
        "--signal",
        f"{market_dir / 'bad.py'}:signal",
        "--assets",
        "AAA",
        "--bars",
        str(market_dir),
    ]
    assert ev.main(args) == 1


PEEKS_WITH_ONE_PARAMETER = """
def signal(bars, peek=False):
    close = bars["close"]
    reference = close.shift(-1) if peek else close.shift(1)
    return (close > reference).astype(float).where(reference.notna())
"""


def test_every_parameter_set_is_audited(market_dir):
    """A lookahead in any parameter set, not only the first, invalidates the
    run: every set's metrics reach the scorecard."""
    (market_dir / "peeks.py").write_text(PEEKS_WITH_ONE_PARAMETER, encoding="utf-8")
    out = market_dir / "evals" / "peeks"
    common = ["--signal", f"{market_dir / 'peeks.py'}:signal", "--bars", str(market_dir)]
    code = ev.main(
        [
            "run",
            *common,
            "--assets",
            "AAA",
            "BBB",
            "CCC",
            "--params",
            "peek=false",
            "--params",
            "peek=true",
            "--null",
            "20",
            "--out",
            str(out),
        ]
    )
    assert code == 0
    causality = json.loads((out / "causality.json").read_text())
    assert [s["ok"] for s in causality["AAA"]["sets"]] == [True, False]
    assert causality["AAA"]["ok"] is False
    card = json.loads((out / "scorecard.json").read_text())
    assert card["causality_ok"] is False and card["suggested_tier"] == "invalid"
    assert [p["causality_ok"] for p in card["param_sets"]] == [True, False]
    audit = ["audit", *common, "--assets", "AAA", "--params", "peek=false"]
    assert ev.main(audit) == 0
    assert ev.main([*audit, "--params", "peek=true"]) == 1


def test_missing_bars_say_what_to_do(market_dir):
    with pytest.raises(FileNotFoundError, match="fetch them first or ask the user"):
        ev.main(
            [
                "run",
                "--signal",
                f"{market_dir / 'sig.py'}:signal",
                "--assets",
                "ZZZ",
                "--bars",
                str(market_dir),
                "--out",
                str(market_dir / "x"),
            ]
        )


def test_an_extra_series_keeps_zero_and_negative_values(tmp_path):
    path = tmp_path / "spread.csv"
    path.write_text("date,close\n2024-01-02,0.5\n2024-01-03,0.0\n2024-01-04,-0.25\n")
    series = ev.load_series_csv(path)
    assert series.tolist() == [0.5, 0.0, -0.25]
    assert len(ev.load_bars_csv(path)) == 1  # as bars, only the positive close is a price
