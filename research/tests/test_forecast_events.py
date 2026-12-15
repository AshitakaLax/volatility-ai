"""research/forecast_generator/events.py: the session's scheduled events and
the measured FOMC / megacap-earnings factor. Offline: the reaction file is
written to a temp dir, and history is synthetic."""

from __future__ import annotations

import os
from datetime import UTC, date, datetime

import numpy as np
import pytest

from engine.core.trading_calendar import previous_session
from engine.data.earnings_calendar import EARNINGS_REACTION_DATES
from research.forecast_generator import events
from research.forecast_generator.events import (
    FOMC_ENDS,
    MIN_SESSIONS,
    EarningsKnown,
    calendar_notes,
    event_factor,
    forecast_label,
    measure,
    session_events,
    shrunk,
)
from research.forecast_generator.scenarios import QUANTILE_LEVELS

# Written against the earnings list as it ended on 2026-11-03 (conftest.py).
pytestmark = pytest.mark.usefixtures("earnings_list_through_2026_11_03")

NOTHING = EarningsKnown()


def sessions_through(last: date, count: int) -> list[date]:
    days = [last]
    while len(days) < count:
        days.append(previous_session(days[-1]))
    return days[::-1]


def fresh(reactions=None, at=datetime(2030, 1, 1, tzinfo=UTC)) -> EarningsKnown:
    """A reaction file written long after any session these tests ask about."""
    return EarningsKnown(reactions=reactions or {}, refreshed_at=at)


# --------------------------------------------------------------------
# What is on the calendar


def test_a_cpi_day_lists_the_release_before_the_open():
    (cpi,) = session_events(date(2026, 12, 10), fresh())
    entry = cpi.to_dict()
    assert entry["kind"] == "cpi"
    assert entry["event"] == "CPI inflation report (November 2026)"
    assert entry["impact"] == "high"
    assert entry["time_et"] == "08:30"
    assert entry["time_utc"] == "2026-12-10T13:30:00Z"
    assert cpi.catalyst() == {
        "event": "CPI inflation report (November 2026)",
        "impact": "high",
        "time_utc": "2026-12-10T13:30:00Z",
    }


def test_an_fomc_day_lists_the_statement_at_two():
    (fomc,) = session_events(date(2026, 12, 9), fresh())
    assert fomc.kind == "fomc"
    assert fomc.to_dict()["time_et"] == "14:00"
    assert fomc.impact == "high"
    assert "press conference" in fomc.detail


def test_a_reaction_session_names_the_companies_the_file_does():
    day = date(2027, 1, 28)
    events = session_events(day, fresh({day: ("MSFT", "META")}))
    earnings = next(e for e in events if e.kind == "earnings")
    assert earnings.event == "Megacap earnings reaction: MSFT, META"
    assert earnings.at is None
    assert earnings.catalyst() == {"event": earnings.event, "impact": "high"}
    assert "MSFT and META reported" in earnings.detail
    # 2027-01-28 is also a PCE day.
    assert [e.kind for e in events] == ["pce", "earnings"]


def test_a_committed_reaction_session_needs_no_file():
    (earnings,) = session_events(date(2026, 10, 22), NOTHING)
    assert earnings.kind == "earnings"
    assert earnings.event == "Megacap earnings reaction"
    assert "engine earnings calendar" in earnings.source


def test_the_day_is_in_the_order_it_happens():
    day = date(2027, 1, 27)  # an FOMC decision
    events = session_events(day, fresh({day: ("TSLA",)}))
    assert [e.kind for e in events] == ["earnings", "fomc"]


def test_a_quiet_day_lists_nothing():
    assert session_events(date(2026, 12, 8), fresh()) == []
    assert calendar_notes(date(2026, 12, 8), fresh()) == []


# --------------------------------------------------------------------
# Where a calendar cannot speak


def test_notes_say_when_a_calendar_has_run_out():
    notes = " ".join(calendar_notes(date(2028, 1, 4), fresh()))
    assert "FOMC calendar ends" in notes
    assert "CPI, jobs, PPI and PCE calendar covers" in notes


def test_without_a_fresh_reaction_file_the_session_is_unknown():
    session = date(2026, 12, 2)
    notes = calendar_notes(session, NOTHING)
    assert any("EDGAR refresh" in note for note in notes)
    stale = EarningsKnown(refreshed_at=datetime(2026, 11, 30, 12, 0, tzinfo=UTC))
    assert not stale.known_for(session)
    # Written at 20:45 ET the evening before: known.
    evening = EarningsKnown(refreshed_at=datetime(2026, 12, 2, 1, 45, tzinfo=UTC))
    assert evening.known_for(session)
    # Written at 16:30 ET, before an after-close 8-K is surely on EDGAR: not yet.
    early = EarningsKnown(refreshed_at=datetime(2026, 12, 1, 21, 30, tzinfo=UTC))
    assert not early.known_for(session)


def test_what_no_calendar_can_rule_out():
    from research.forecast_generator.events import unknown_kinds

    # Written the evening before Dec 2: that session is known, Dec 3 is not.
    known = EarningsKnown(refreshed_at=datetime(2026, 12, 2, 1, 45, tzinfo=UTC))
    assert unknown_kinds(date(2026, 12, 2), known) == []
    assert unknown_kinds(date(2026, 12, 3), known) == ["earnings"]
    assert unknown_kinds(date(2028, 1, 4), known) == ["earnings", "fomc", "macro"]
    assert unknown_kinds(date(2026, 10, 22), NOTHING) == ["macro"]


def test_inside_the_committed_list_earnings_are_always_known():
    assert NOTHING.known_for(events.LIST_ENDS)  # the module's, as the fixture pins it
    assert NOTHING.is_reaction(date(2026, 11, 3))


def test_the_reaction_file_is_read_for_megacaps_on_weekdays(tmp_path):
    path = tmp_path / "earnings_reaction_days.csv"
    path.write_text(
        "date,symbols\n"
        "2026-11-20,NVDA\n"
        "2026-11-21,AAPL\n"  # a Saturday
        "2026-11-24,ZZZZ\n"  # not a megacap
        "not-a-date,MSFT\n"
        "2026-12-01,MSFT ZZZZ\n",
        encoding="utf-8",
    )
    stamp = datetime(2026, 12, 1, 12, 30, tzinfo=UTC).timestamp()
    os.utime(path, (stamp, stamp))
    known = EarningsKnown.read(path)
    assert known.reactions == {date(2026, 11, 20): ("NVDA",), date(2026, 12, 1): ("MSFT",)}
    assert known.refreshed_at == datetime(2026, 12, 1, 12, 30, tzinfo=UTC)
    assert EarningsKnown.read(tmp_path / "missing.csv") == EarningsKnown()


# --------------------------------------------------------------------
# The factor


def wide_on(days, flagged, scale, seed=7):
    rng = np.random.default_rng(seed)
    values = rng.normal(0.0, 2.0, len(days))
    return np.where([d in flagged for d in days], values * scale, values)


def test_measure_finds_wider_reaction_sessions_and_narrower_quiet_ones():
    days = sessions_through(date(2026, 10, 30), 1260)
    returns = wide_on(days, EARNINGS_REACTION_DATES, 1.6)
    scales = measure(days, returns, EARNINGS_REACTION_DATES)
    earnings, none = scales["earnings"], scales["none"]
    assert earnings.sessions > 100
    assert earnings.raw_ratio > 1.3
    assert 1.0 < earnings.ratio < earnings.raw_ratio  # shrunk toward 1
    assert none.ratio < 1.0
    assert scales["not_fomc"].sessions == 1260 - scales["fomc"].sessions


def test_shrinkage_counts_thirty_sessions_as_half():
    assert shrunk(1.4, 30) == pytest.approx(1.2)
    assert shrunk(1.4, 3000) == pytest.approx(1.4, abs=0.01)
    assert shrunk(3.0, MIN_SESSIONS - 1) == 1.0
    assert shrunk(9.0, 10_000) == 2.5


def test_with_no_effect_the_ratios_stay_near_one():
    days = sessions_through(date(2026, 10, 30), 1260)
    scales = measure(days, wide_on(days, set(), 1.0), EARNINGS_REACTION_DATES)
    for name in ("earnings", "none", "not_fomc"):
        assert scales[name].ratio == pytest.approx(1.0, abs=0.12), name


def test_a_forecast_sessions_class():
    known = fresh({date(2026, 12, 3): ("AVGO",)})
    assert forecast_label(date(2026, 12, 9), known) == "fomc"
    assert forecast_label(date(2026, 12, 3), known) == "earnings"
    assert forecast_label(date(2026, 12, 4), known) == "none"
    # Earnings status unknown, FOMC status known.
    assert forecast_label(date(2026, 12, 4), NOTHING) == "not_fomc"
    # Past the FOMC calendar: unknown.
    after = date(2027, 12, 20)
    assert after > FOMC_ENDS
    assert forecast_label(after, NOTHING) is None


def test_the_target_session_is_scaled_by_its_class_and_later_ones_by_fomc_alone():
    days = sessions_through(date(2026, 11, 30), 1260)
    returns = wide_on(days, EARNINGS_REACTION_DATES, 1.6)
    ahead = [date(2026, 12, 1), date(2026, 12, 2), date(2026, 12, 9)]
    known = EarningsKnown(
        reactions={date(2026, 12, 1): ("MSFT",)},
        refreshed_at=datetime(2026, 12, 1, 12, 30, tzinfo=UTC),
    )
    factor = event_factor(days, returns, ahead, known)
    assert factor.labels == ("earnings", "not_fomc", "fomc")
    assert factor.multipliers[0] == pytest.approx(factor.scales["earnings"].ratio)
    assert factor.multipliers[0] > 1.0
    described = factor.to_dict()
    assert described["target_label"] == "earnings"
    assert described["fomc_sessions_ahead"] == ["2026-12-09"]
    assert described["unknown_from"] is None


def test_scaling_keeps_the_median_and_the_order():
    days = sessions_through(date(2026, 11, 30), 1260)
    factor = event_factor(
        days,
        wide_on(days, EARNINGS_REACTION_DATES, 1.6),
        [date(2026, 12, 1)],
        fresh({date(2026, 12, 1): ("NVDA",)}),
    )
    row = np.asarray([-4.0, -2.5, -1.4, -0.6, 0.1, 0.8, 1.6, 2.7, 4.2])
    daily = np.tile(row, (3, 1))
    scaled = factor.apply(daily)
    m = factor.multipliers[0]
    assert scaled.shape == daily.shape
    assert scaled[0, 4] == pytest.approx(0.1)
    assert scaled[0, 8] - scaled[0, 0] == pytest.approx((4.2 + 4.0) * m)
    assert np.all(np.diff(scaled, axis=1) >= 0)
    # Steps past the factor's sessions are left alone.
    assert np.array_equal(scaled[1:], daily[1:])
    assert len(QUANTILE_LEVELS) == daily.shape[1]
