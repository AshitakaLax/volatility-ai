"""tools/sweep_composed.py's Monte Carlo grid is the backtest page's.

The page draws a random sweep with mulberry32 (web/src/lib/sweepStrategies.ts),
so the same seed typed there must give the points the tool queues. The
expected draws were printed by that function under Node.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import sweep_composed as tool


@pytest.mark.parametrize(
    ("seed", "draws"),
    [
        (20261210, [0.7671081519220024, 0.77589803468436, 0.11707454989664257]),
        (7, [0.011704753153026104, 0.06195825757458806, 0.97690763277933]),
    ],
)
def test_mulberry32_matches_the_page(seed, draws):
    draw = tool.mulberry32(seed)
    assert [draw() for _ in draws] == draws


def test_random_sweep_is_sorted_fractions_in_range():
    steps = tool.random_sweep(1.0, 4.5, 3, 20261237)
    assert steps == sorted(steps) and len(steps) == 3
    assert all(0.01 <= s < 0.045 for s in steps)


def test_plan_uses_the_monte_carlo_grid_for_every_pairing():
    grid = ([0.01, 0.02], [0.03])
    bodies = tool.plan(["STQQQ"], ["fixed"], ["fixed_target", "trailing"], grid=grid, campaign="mc")
    assert [b["name"] for b in bodies] == [
        "STQQQ mc -- fixed x fixed_target",
        "STQQQ mc -- fixed x trailing",
    ]
    assert all(b["grid_steps"] == [0.01, 0.02] and b["targets"] == [0.03] for b in bodies)
    assert all(b["tickers"] == ["STQQQ"] and b["model"] == "composed" for b in bodies)


def test_plan_asks_for_the_whole_history_and_the_window():
    (body,) = tool.plan(["STQQQ"], ["fixed"], ["trailing"], start="1999-03-10", end="2015-12-31")
    assert body["limit"] == tool.EVERYTHING
    assert (body["start"], body["end"]) == ("1999-03-10", "2015-12-31")
