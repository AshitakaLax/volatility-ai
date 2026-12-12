"""tools/export_ui_data.py: fund_metrics reads a missing figure as zero;
year_end_closes gives buy-and-hold by calendar year."""

from __future__ import annotations

import itertools
import math

import pandas as pd
import pytest

from research.analysis.performance_analyzer import annual_returns
from tools.export_ui_data import fund_metrics, year_end_closes


def test_a_missing_count_reads_as_zero_rather_than_raising():
    """A summary frame holds NaN where a row lacks a column, and int(NaN)
    raises: on 2026-10-21 that failed two whole runs at their last step,
    after every configuration had finished."""
    metrics = fund_metrics(
        {
            "Total Return %": 1.5,
            "Max Consecutive Losses": math.nan,
            "Trade Count": None,
            "Closed Trade Count": 7.0,
            "Open Trade Count": math.inf,
        }
    )
    assert metrics["max_consecutive_losses"] == 0
    assert metrics["total_trades"] == 0
    assert metrics["closed_trades"] == 7
    assert metrics["open_trades"] == 0
    assert metrics["signal_exits"] == 0, "absent altogether, as before"


def test_year_end_closes_give_the_engines_annual_returns_on_price():
    """The first bar's close, then each year's last: the client's hold
    return per year is the engine's annual_returns applied to price."""
    index = pd.to_datetime(
        [
            "2020-03-02 15:00",
            "2020-12-31 20:00",
            "2021-01-04 15:00",
            "2021-12-30 21:00",
            "2022-02-01 15:00",
        ],
        utc=True,
    )
    close = pd.Series([10.0, 15.0, 14.0, 18.0, 9.0], index=index)
    hold = year_end_closes(close)
    assert hold == {
        "dates": ["2020-03-02", "2020-12-31", "2021-12-30", "2022-02-01"],
        "close": [10.0, 15.0, 18.0, 9.0],
    }
    prices = hold["close"]
    client = [(b / a - 1) * 100 for a, b in itertools.pairwise(prices)]
    assert client == pytest.approx(list(annual_returns(close)))


def test_year_end_closes_of_nothing_is_empty():
    assert year_end_closes(pd.Series([], dtype=float)) == {"dates": [], "close": []}
