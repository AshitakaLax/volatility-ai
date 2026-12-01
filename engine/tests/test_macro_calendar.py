"""engine/data/macro_calendar.py: the sourced release dates, and the lookup."""

from __future__ import annotations

from datetime import date, time

import pytest

from engine.core.trading_calendar import is_session
from engine.data.macro_calendar import (
    CPI,
    JOBS,
    MACRO_CALENDAR_ENDS,
    MACRO_CALENDAR_STARTS,
    PCE,
    PPI,
    SERIES,
    covers,
    releases_on,
)


@pytest.mark.parametrize("series", SERIES, ids=lambda s: s.key)
def test_every_release_is_on_a_session(series):
    not_sessions = [d for d in series.dates if not is_session(d)]
    assert not_sessions == []


@pytest.mark.parametrize("series", SERIES, ids=lambda s: s.key)
def test_one_release_a_month_through_the_list(series):
    months = [(d.year, d.month) for d in series.dates]
    assert len(months) == len(set(months)) == 13
    assert max(series.dates) <= MACRO_CALENDAR_ENDS


@pytest.mark.parametrize(
    ("series", "day", "period"),
    [
        (CPI, date(2026, 12, 10), "November 2026"),
        (CPI, date(2027, 4, 13), "March 2027"),
        (JOBS, date(2026, 12, 4), "November 2026"),
        (JOBS, date(2027, 10, 8), "September 2027"),
        (PPI, date(2026, 12, 15), "November 2026"),
        (PPI, date(2027, 8, 10), "July 2027"),
        (PCE, date(2026, 12, 23), "November 2026"),
        (PCE, date(2027, 12, 22), "November 2027"),
    ],
)
def test_sourced_dates(series, day, period):
    assert series.dates[day] == period


def test_every_release_is_before_the_open():
    assert {s.at_eastern for s in SERIES} == {time(8, 30)}


def test_releases_on_a_release_day():
    (release,) = releases_on(date(2026, 12, 10))
    assert release.key == "cpi"
    assert release.impact == "high"
    assert release.event == "CPI inflation report (November 2026)"


def test_releases_on_a_quiet_day_inside_the_list():
    assert releases_on(date(2026, 12, 8)) == ()
    assert covers(date(2026, 12, 8))


def test_the_list_says_where_it_stops():
    assert date(2026, 12, 1) == MACRO_CALENDAR_STARTS
    assert min(min(series.dates) for series in SERIES) >= MACRO_CALENDAR_STARTS
    assert covers(date(2026, 12, 1)) and releases_on(date(2026, 12, 1)) == ()
    assert not covers(date(2026, 11, 30))
    assert not covers(date(2028, 1, 4))


def test_high_impact_first_when_two_share_a_day():
    shared = {}
    for series in SERIES:
        for day in series.dates:
            shared.setdefault(day, []).append(series.key)
    days = [day for day, keys in shared.items() if len(keys) > 1]
    for day in days:
        impacts = [r.impact for r in releases_on(day)]
        assert impacts == sorted(impacts, key=lambda i: i != "high")
