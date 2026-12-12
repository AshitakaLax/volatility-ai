"""tools/build_forecast_paths.py: the window is the report's 95 sessions; a
branch's daily path hits every anchor exactly; a branch's draws are the ones
inside the ranges the report gives it, and a seed is reproducible."""

from __future__ import annotations

import math

import numpy as np

from tools.build_forecast_paths import (
    BRANCHES,
    NDX_DEC11,
    NDX_RECORD,
    daily_path,
    fits,
    seed_for,
    sessions,
    ticker,
)


def test_the_window_is_the_reports_95_sessions():
    days = sessions()
    assert len(days) == 95
    assert str(days[0].date()) == "2026-12-14" and str(days[-1].date()) == "2027-04-30"
    assert not {"2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26"} & {
        str(d.date()) for d in days
    }


def test_the_branch_weights_are_the_reports():
    assert math.isclose(sum(b.weight for b in BRANCHES.values()), 1.0)
    assert ticker("BULL") == "FTQQQ_BULL_2027"


def test_a_path_hits_every_anchor_exactly():
    for branch in BRANCHES.values():
        path = daily_path(branch, 123)
        for session, pct, _ in branch.anchors[1:]:
            assert math.expm1(path["cum"].iloc[session - 1]) * 100 == np.float64(pct).round(10) or (
                abs(math.expm1(path["cum"].iloc[session - 1]) * 100 - pct) < 1e-9
            )


def test_a_branchs_draws_stay_inside_its_ranges_and_are_reproducible():
    for branch in BRANCHES.values():
        seed = seed_for(branch)
        assert seed == seed_for(branch)
        path = daily_path(branch, seed)
        assert fits(branch, path)
        pct = np.expm1(path["cum"].to_numpy()) * 100
        ndx = NDX_DEC11 * (1 + pct / 100)
        assert branch.end[0] <= pct[-1] <= branch.end[1]
        if branch.bear_close is not None:
            assert bool((ndx <= 0.8 * NDX_RECORD).any()) == branch.bear_close
        if branch.record is not None:
            assert bool((ndx >= NDX_RECORD).any()) == branch.record
