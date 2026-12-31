"""tools/queue_ultimate_blend.py queues runs the server takes, one per name."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import queue_ultimate_blend as tool

from server.backtest import RunRequest, build_config


def test_names_are_unique_and_fit_the_field():
    names = [body["name"] for body in tool.plan(["books", "final", "library"])]
    assert len(names) == len(set(names))  # already_handled skips by name
    assert max(map(len, names)) <= 120


def test_every_window_is_five_years_and_the_real_fund_starts_in_2016():
    assert (tool.SIMULATED, 2000) in tool.windows() and (tool.REAL, 2022) in tool.windows()
    assert (tool.REAL, 2015) not in tool.windows()
    body = next(b for b in tool.plan(["books"]) if b["name"].endswith("| STQQQ 2007-2011"))
    assert (body["start"], body["end"]) == ("2007-01-01", "2011-12-31")


def test_the_server_builds_the_study_s_fills_and_every_sell_as_a_row():
    seen = set()
    for body in tool.plan(["books", "final"]):
        algorithm = body["name"].rsplit(" | ", 1)[0]
        if algorithm in seen:
            continue
        seen.add(algorithm)
        config = build_config(RunRequest(**body))
        assert config.execution.intrabar_fill == "causal"
        assert config.execution.cash_yield_pct == 0.0
        if model_sells := body["params"].get("sell"):
            assert tool.configurations(body) == (
                len(model_sells) if isinstance(model_sells, list) else 1
            )
    assert len(seen) == 17 + len(tool.FINAL)


def test_the_library_round_leaves_out_what_cannot_be_measured():
    names = " ".join(body["name"] for body in tool.plan(["library"]))
    assert "ml_" not in names and "rk168" not in names and "rk300_fracdiff" in names
    sells = {
        sell["id"]
        for body in tool.plan(["library"])
        if "bayesian_dual_scale x" in body["name"]
        for sell in body["params"]["sell"]
    }
    assert "fixed_target" in sells and "vol_scaled_target" not in sells
