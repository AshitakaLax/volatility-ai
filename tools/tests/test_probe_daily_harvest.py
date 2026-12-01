"""tools/probe_daily_harvest.py: the rule that chooses each budget's book
(the drawdown binds, on the history and in every fresh account; banking is
preferred; near-ties go to banking), and the refine stage's plan."""

from __future__ import annotations

import json

import pytest

from engine.core.config import BacktestConfig
from research.strategies.strategy_registry import resolve_strategy
from tools import probe_daily_harvest as probe
from tools import probe_forecast_harvest as pfh


def _row(name, geo, dd, banked=40.0, stage="budget", **meta):
    return {
        "stage": stage,
        "name": name,
        "metrics": {"geo_daily": geo, "max_dd": dd},
        "daily": {"pct_invested_sessions_profit": banked},
        "meta": {"design": name, **meta},
    }


def test_the_drawdown_binds_before_the_return():
    rows = [_row("bold", 0.150, 25.0), _row("crash-proof", 0.138, 23.0)]
    fresh = {"bold": 67.6, "crash-proof": 59.2}
    assert probe.choose(rows, 60, {}, fresh)["name"] == "crash-proof"
    assert probe.choose(rows, 70, {}, fresh)["name"] == "bold"


def test_a_stress_path_past_the_budget_rules_a_design_out():
    rows = [_row("a", 0.146, 25.0), _row("b", 0.140, 24.0)]
    assert probe.choose(rows, 60, {"a": 61.0}, {"a": 40.0, "b": 41.0})["name"] == "b"


def test_banking_is_preferred_where_a_design_inside_the_budget_banks():
    rows = [_row("more", 0.150, 25.0, banked=45.0), _row("daily", 0.140, 24.0, banked=52.0)]
    fresh = {"more": 50.0, "daily": 50.0}
    assert probe.choose(rows, 60, {}, fresh)["name"] == "daily"


def test_within_noise_the_tie_goes_to_banking_then_the_smaller_worst_case():
    rows = [_row("a", 0.1410, 24.0, banked=44.0), _row("b", 0.1395, 24.0, banked=47.0)]
    assert probe.choose(rows, 60, {}, {"a": 59.0, "b": 59.0})["name"] == "b"
    rows = [_row("a", 0.1410, 24.0, banked=47.0), _row("b", 0.1395, 24.0, banked=47.0)]
    assert probe.choose(rows, 60, {}, {"a": 59.5, "b": 58.0})["name"] == "b"
    past_noise = [_row("a", 0.1420, 24.0, banked=44.0), _row("b", 0.1395, 24.0, banked=47.0)]
    assert probe.choose(past_noise, 60, {}, {"a": 59.0, "b": 59.0})["name"] == "a"


def test_with_none_inside_the_budget_the_closest_is_reported():
    rows = [_row("a", 0.150, 25.0), _row("b", 0.140, 24.0)]
    assert probe.choose(rows, 40, {}, {"a": 67.0, "b": 49.0})["name"] == "b"
    assert probe.choose(rows, 40, {}, {}) is None  # never measured fresh: never chosen


def test_a_design_missing_a_fresh_account_has_not_passed():
    rows = [
        {**_row(f"x {tag}", 0.0, 0.0, fresh=tag), "entry_metrics": {"max_dd": 30.0 + i}}
        for i, tag in enumerate(probe.FRESH)
    ]
    for r in rows:
        r["meta"]["design"] = "x"
    assert probe.fresh_dd(rows) == {"x": 30.0 + len(probe.FRESH) - 1}
    assert probe.fresh_dd(rows[:-1]) == {}


def test_every_run_is_scored_to_the_same_last_session():
    params, step, target = pfh.pinned()
    assert probe.spec("refine", "x", params, step, target)["end"] == probe.END
    assert probe.spec("refine", "x", params, step, target, end="2025-01-02")["end"] == "2025-01-02"


def _builds(spec):
    config = BacktestConfig.from_dict(spec["config"])
    config.validate()
    cls = resolve_strategy(config.strategy.strategy_id)
    for params in config.to_run_sweep_kwargs(cls)["strategy_params_grid"]:
        cls(**params)
    return config


def _results(tmp_path, rows):
    (tmp_path / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return tmp_path


def _crash_proof(budget=60):
    params, step, target = pfh.pinned()
    p = {
        **params,
        **probe.REVERSALS["rev10x2"],
        "dd_budget": budget / 100,
        **probe.FLOORS["m1.6"],
    }
    row = _row(f"budget rev10x2 b{budget} m1.6", 0.138, 23.5, budget=budget, source="chronos")
    return {**row, "params": p, "step": step, "target": target}


def test_the_refine_stage_measures_each_change_in_its_own_fresh_accounts(tmp_path):
    specs = probe.plan_refine(_results(tmp_path, [_crash_proof()]), 60)
    assert len({s["name"] for s in specs}) == len(specs), "names are the resume key"
    tags = {**probe.REFINE, **probe.REFINE_COMBOS, **probe.REFINE_NEIGHBOURS}
    assert len(specs) == len(tags) * (1 + len(probe.FRESH))
    for tag, extra in tags.items():
        design = f"refine b60 {tag}"
        mine = [s for s in specs if s["meta"]["design"] == design]
        history = [s for s in mine if not s["meta"].get("fresh")]
        assert len(history) == 1 and history[0]["meta"]["source"] == probe.HISTORY_SOURCE
        fresh = {s["meta"]["fresh"]: s for s in mine if s["meta"].get("fresh")}
        assert set(fresh) == set(probe.FRESH)
        for name, (day, scenario) in probe.FRESH.items():
            p = fresh[name]["config"]["strategy"]["strategy_params"]
            assert p["trade_from"] == day
            assert fresh[name].get("stress") == scenario
            assert fresh[name]["meta"]["source"] == ("none" if scenario else "chronos")
        p = history[0]["config"]["strategy"]["strategy_params"]
        assert {k: p[k] for k in extra} == extra
        assert p["dd_budget"] == 0.6
    for spec in specs:
        assert spec["end"] == probe.END
    for spec in specs[:: max(1, len(specs) // 12)]:
        config = _builds(spec)
        assert config.execution.allow_signal_exit
        assert config.execution.intrabar_fill == "causal"


def test_the_refine_stage_needs_the_budgets_crash_proof_book(tmp_path):
    with pytest.raises(SystemExit):
        probe.plan_refine(_results(tmp_path, []), 60)


def _fresh_rows(design, worst, stage):
    return [
        {
            **_row(f"{design} {tag}", 0.0, 0.0, stage=stage, fresh=tag),
            "meta": {"design": design, "fresh": tag},
            "entry_metrics": {"max_dd": worst},
        }
        for tag in probe.FRESH
    ]


def test_a_neighbour_is_never_chosen_and_is_measured_against_the_choice(tmp_path):
    pick = _crash_proof()  # banks 40%: no banking preference to keep
    ahead, level = (f"refine b60 {tag}" for tag in list(probe.REFINE_NEIGHBOURS)[:2])
    rows = [
        pick,
        *_fresh_rows(pick["name"], 59.2, "fresh"),
        _row(ahead, 0.138 + 2 * probe.NOISE, 23.0, stage="refine"),
        *_fresh_rows(ahead, 59.7, "refine"),
        _row(level, 0.138 + probe.NOISE / 2, 23.0, stage="refine"),
        *_fresh_rows(level, 59.5, "refine"),
    ]
    out = _results(tmp_path, rows)
    choice = probe.chosen(out, ("budget", "refine"))[60]
    assert choice["name"] == pick["name"], "a neighbour is not a candidate"
    near = {r["name"]: (worst, beats) for r, worst, beats in probe.neighbours(out, 60, choice)}
    assert near == {ahead: (59.7, True), level: (59.5, False)}


def test_the_measured_choice_reads_no_design_that_only_inherits_its_fresh_accounts(tmp_path):
    pick = _crash_proof()
    fresh = [
        {
            **_row(f"fresh {tag}", 0.0, 0.0, stage="fresh", fresh=tag),
            "meta": {"design": pick["name"], "fresh": tag},
            "entry_metrics": {"max_dd": 59.2},
        }
        for tag in probe.FRESH
    ]
    # A forecast-stage lever on the pick: better on the history, never
    # started fresh itself.
    lever = {**_row("forecast b60 chronos dftilt", 0.141, 24.2, stage="forecast")}
    lever["meta"]["design"] = pick["name"]
    out = _results(tmp_path, [pick, lever, *fresh])
    assert probe.chosen(out, ("budget", "forecast"))[60]["name"] == lever["name"]
    assert probe.chosen(out, ("budget", "refine"))[60]["name"] == pick["name"]
