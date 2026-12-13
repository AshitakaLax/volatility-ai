"""tools/probe_forecast_window.py's session statistics (--daily, the live
profile's evidence): each session's return is its close against the previous
close, the first against the starting cash; idle cash's yield is a flat
session, not a won one; and several runs are one distribution, each run's
sessions carrying its weight."""

from __future__ import annotations

import pytest

from tools.probe_forecast_window import CASH, FLAT, session_returns, session_stats


def test_a_session_is_its_close_against_the_previous_one():
    r = session_returns([CASH * 1.01, CASH * 1.01 * 0.98, CASH * 1.01 * 0.98])
    assert list(r) == pytest.approx([0.01, -0.02, 0.0])


def test_cash_yield_alone_is_a_flat_session():
    a_day_of_yield = 1.04 ** (1 / 252)  # 0.0156%
    assert a_day_of_yield - 1 < FLAT
    st = session_stats([([CASH * a_day_of_yield, CASH * 1.01], 1.0, 4)])
    assert st["flat"] == pytest.approx(50.0) and st["up"] == pytest.approx(50.0)
    assert st["fills"] == pytest.approx(2.0)  # 4 fills over 2 sessions


def test_runs_are_weighted_and_extremes_are_the_worst_run():
    up = [CASH * 1.02, CASH * 1.02 * 1.02]  # two +2% sessions
    down = [CASH * 0.9]  # one -10% session, its whole drawdown
    st = session_stats([(up, 3.0, 0), (down, 1.0, 0)])
    assert st["sessions"] == 3
    # Each run's sessions share its weight: 3/4 on the two up sessions, 1/4 on the down one.
    assert st["up"] == pytest.approx(75.0) and st["down"] == pytest.approx(25.0)
    assert st["mean"] == pytest.approx(100 * (0.75 * 0.02 + 0.25 * -0.10))
    assert st["total"] == pytest.approx(100 * (0.75 * (1.02**2 - 1) + 0.25 * -0.10))
    assert st["worst"] == pytest.approx(-10.0) and st["best"] == pytest.approx(2.0)
    assert st["max_dd_worst"] == pytest.approx(10.0)
    assert st["max_dd_mean"] == pytest.approx(2.5)  # weighted: 3/4 x 0 + 1/4 x 10
    assert st["losing_streak"] == 1
