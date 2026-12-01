"""
The session's scheduled events, and what an FOMC or megacap-earnings
session does to the forecast.

--------------------------------------------------------------------
WHAT IS ON THE CALENDAR (session_events)

  FOMC decision          engine/data/fomc_calendar.py; the statement at
                         14:00 ET, the press conference at 14:30
  earnings reaction      the session that trades a megacap's after-close
                         release (engine/data/earnings_calendar.py: the
                         committed list, then the EDGAR rows
                         tools/refresh_external.py writes to
                         data/external/earnings_reaction_days.csv at 20:45
                         and 07:30 ET, which also name the companies)
  CPI, jobs, PPI, PCE    engine/data/macro_calendar.py, all at 08:30 ET

Each is in the risk report's catalyst shape, so the report's
next_day_catalysts carries them and the overlay mapping reads them
(research/risk_overlay/mapping.py: the catalyst component, and a blackout
around a timed high-impact one -- in enforce mode only).

--------------------------------------------------------------------
TQQQ HAS NO EARNINGS OF ITS OWN -- ITS INDEX DOES

A fund's "earnings" are its index's: the nine megacaps the engine's
calendar follows carry about half the Nasdaq-100. That calendar's own
measurement on ten years of TQQQ minute bars: intraday volatility 11% higher
on a reaction session (Welch t = 2.89), 34% on an FOMC day; the reporting
company gaps 3.5-8.2% on average at that open. So a scheduled event is a
known-in-advance fact about the session that changes how wide its outcome
is -- and the forecast's engines do not see it: Chronos-2 is given only
calendar columns and close-known series, and the historical baseline is the
same distribution every day.

--------------------------------------------------------------------
THE EVENT FACTOR (event_factor)

Measured on every run, from the history the forecast already holds (the
last 1,260 sessions of the fund's daily log returns, the baseline's own
window), never from a constant typed here:

  1. Each past session is labelled fomc, earnings (a reaction session that
     was not an FOMC day) or none. These are scheduled facts, public before
     the session, so labelling history with them reads no future.
  2. Each class's dispersion -- the mean absolute deviation of its returns
     from the window's median -- over the whole window's: the class's raw
     ratio. not_fomc (every session but an FOMC day) is measured the same
     way, for sessions whose FOMC status is known and earnings status is not.
  3. Shrunk toward 1 by its sample: ratio = 1 + (raw - 1) x n / (n + 30), so
     30 sessions count for half; under 8 sessions, 1. Clipped to [0.5, 2.5].
  4. Each forecast session's daily quantiles are scaled about their median
     by its class's ratio. The median does not move: an event says the day
     is wider, not which way it goes.

Which class a forecast session is in:

  the target session   fomc; else earnings or none when its earnings status
                       is known (the committed list's span, or the EDGAR file
                       written after the previous close); else not_fomc
  every later session  fomc or not_fomc -- the next megacap release dates are
                       not known here (EDGAR gives releases, not a schedule),
                       so a later session keeps the unconditional mix of
                       earnings and quiet days
  past a calendar's end  unknown: ratio 1

So a quiet day narrows a little and a reaction session widens; the 1-day
horizon moves most, the long ones hardly. The ratios, their samples and the
target session's multiplier travel in the run's diagnostics and on the page.
The macro releases are on the calendar and in the catalysts but are not in
the factor: their calendar starts in December 2026, so there is no history
to measure them on.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from datetime import time as clock_time
from pathlib import Path
from typing import Any

import numpy as np

from engine.core.risk_report import regular_bounds
from engine.core.trading_calendar import EASTERN, previous_session
from engine.data import macro_calendar
from engine.data.earnings_calendar import (
    EARNINGS_REACTION_DATES,
    MEGA_CAP_SYMBOLS,
    reaction_file,
)
from engine.data.fomc_calendar import FOMC_DECISION_DATES, is_fomc_day

FOMC_STATEMENT = clock_time(14, 0)
REGULAR_OPEN = clock_time(9, 30)
LIST_ENDS = max(EARNINGS_REACTION_DATES)
FOMC_ENDS = max(FOMC_DECISION_DATES)
# An after-close release is on EDGAR within minutes; a refresh of the
# reaction file an hour after the previous close has seen it.
EDGAR_SETTLES = timedelta(hours=1)

# The event factor (module docstring).
PRIOR_SESSIONS = 30.0
MIN_SESSIONS = 8
RATIO_BOUNDS = (0.5, 2.5)
WINDOW = 1260
CLASSES = ("fomc", "earnings", "none", "not_fomc")


def _utc(session: date, at: clock_time) -> datetime:
    return datetime.combine(session, at, tzinfo=EASTERN).astimezone(UTC)


def _iso(moment: datetime | None) -> str | None:
    if moment is None:
        return None
    return moment.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


# --------------------------------------------------------------------
# What is known of megacap earnings


@dataclass(frozen=True)
class EarningsKnown:
    """The megacap earnings reaction sessions this run can know: the engine's
    committed list, and the EDGAR rows of the reaction file (with the
    companies each names) and when that file was last written."""

    reactions: Mapping[date, tuple[str, ...]] = field(default_factory=dict)
    refreshed_at: datetime | None = None

    @classmethod
    def read(cls, path: Path | str | None = None) -> EarningsKnown:
        """data/external/earnings_reaction_days.csv (VAI_EXTERNAL_DIR's), or
        nothing when it is missing or unreadable: the list then stands alone."""
        where = Path(path) if path is not None else reaction_file()
        try:
            text = where.read_text(encoding="utf-8")
            written = datetime.fromtimestamp(where.stat().st_mtime, UTC)
        except OSError:
            return cls()
        rows: dict[date, tuple[str, ...]] = {}
        for line in text.splitlines()[1:]:
            day_text, _, symbols = line.partition(",")
            try:
                day = date.fromisoformat(day_text.strip())
            except ValueError:
                continue
            names = tuple(s for s in symbols.split() if s in MEGA_CAP_SYMBOLS)
            if names and day.weekday() < 5:
                rows[day] = names
        return cls(reactions=rows, refreshed_at=written)

    def dates(self) -> frozenset[date]:
        return EARNINGS_REACTION_DATES | frozenset(self.reactions)

    def is_reaction(self, day: date) -> bool:
        return day in EARNINGS_REACTION_DATES or day in self.reactions

    def known_for(self, session: date) -> bool:
        """Whether `session`'s earnings status is known: inside the committed
        list, flagged by the file, or the file was written after the previous
        session's close had settled on EDGAR."""
        if session <= LIST_ENDS or session in self.reactions:
            return True
        if self.refreshed_at is None:
            return False
        settled = regular_bounds(previous_session(session))[1] + EDGAR_SETTLES
        return self.refreshed_at >= settled

    def symbols(self, day: date) -> tuple[str, ...]:
        return self.reactions.get(day, ())


# --------------------------------------------------------------------
# The session's events


@dataclass(frozen=True)
class ScheduledEvent:
    """One scheduled event on one session, in the report's catalyst shape."""

    kind: str
    event: str
    impact: str
    session: date
    at: datetime | None
    source: str
    detail: str | None = None

    def catalyst(self) -> dict[str, Any]:
        """As the report's next_day_catalysts carries it."""
        entry: dict[str, Any] = {"event": self.event, "impact": self.impact}
        if self.at is not None:
            entry["time_utc"] = _iso(self.at)
        return entry

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "event": self.event,
            "impact": self.impact,
            "session": self.session.isoformat(),
            "time_utc": _iso(self.at),
            "time_et": self.at.astimezone(EASTERN).strftime("%H:%M") if self.at else None,
            "source": self.source,
            "detail": self.detail,
        }


def _order(event: ScheduledEvent) -> tuple[datetime, bool, str]:
    # An earnings reaction has no time of its own: its move is the open.
    at = event.at or _utc(event.session, REGULAR_OPEN)
    return at, event.impact != "high", event.event


def session_events(session: date, earnings: EarningsKnown | None = None) -> list[ScheduledEvent]:
    """What is scheduled for `session`, in the order of the day."""
    earnings = earnings if earnings is not None else EarningsKnown.read()
    found: list[ScheduledEvent] = []
    if is_fomc_day(session):
        found.append(
            ScheduledEvent(
                kind="fomc",
                event="FOMC rate decision and statement",
                impact="high",
                session=session,
                at=_utc(session, FOMC_STATEMENT),
                source="Federal Reserve meeting schedule (engine/data/fomc_calendar.py)",
                detail="statement 14:00 ET, press conference 14:30 ET",
            )
        )
    if earnings.is_reaction(session):
        names = earnings.symbols(session)
        found.append(
            ScheduledEvent(
                kind="earnings",
                event="Megacap earnings reaction" + (f": {', '.join(names)}" if names else ""),
                impact="high",
                session=session,
                at=None,
                source=(
                    "SEC EDGAR 8-K filings (data/external/earnings_reaction_days.csv)"
                    if names
                    else "engine earnings calendar (engine/data/earnings_calendar.py)"
                ),
                detail=(
                    f"{' and '.join(names) if len(names) < 3 else ', '.join(names)} "
                    "reported after the previous close; the move lands at the open"
                    if names
                    else "a Nasdaq-100 megacap reported; the move lands at the open"
                ),
            )
        )
    for release in macro_calendar.releases_on(session):
        found.append(
            ScheduledEvent(
                kind=release.key,
                event=release.event,
                impact=release.impact,
                session=session,
                at=_utc(session, release.at_eastern),
                source=f"{release.agency} release schedule (engine/data/macro_calendar.py)",
                detail="before the open: the move lands in the opening print",
            )
        )
    return sorted(found, key=_order)


def unknown_kinds(session: date, earnings: EarningsKnown | None = None) -> list[str]:
    """The kinds of event no calendar here can rule in or out for `session`:
    "earnings" (almost always, past the next session: EDGAR names a reaction
    session only the evening before), "fomc" past its list, "macro" outside
    the CPI / jobs / PPI / PCE list. An empty day is "nothing scheduled" only
    when this is empty."""
    earnings = earnings if earnings is not None else EarningsKnown.read()
    found = []
    if not earnings.known_for(session):
        found.append("earnings")
    if session > FOMC_ENDS:
        found.append("fomc")
    if not macro_calendar.covers(session):
        found.append("macro")
    return found


def calendar_notes(session: date, earnings: EarningsKnown | None = None) -> list[str]:
    """Where a calendar cannot speak for `session`: an empty list there would
    otherwise read as nothing scheduled."""
    earnings = earnings if earnings is not None else EarningsKnown.read()
    notes: list[str] = []
    if not macro_calendar.covers(session):
        notes.append(
            "The CPI, jobs, PPI and PCE calendar covers "
            f"{macro_calendar.MACRO_CALENDAR_STARTS} to {macro_calendar.MACRO_CALENDAR_ENDS}; "
            f"releases on {session} are not listed (engine/data/macro_calendar.py)."
        )
    if session > FOMC_ENDS:
        notes.append(
            f"The FOMC calendar ends {FOMC_ENDS}; a decision on {session} would not be listed."
        )
    if not earnings.known_for(session):
        notes.append(
            f"Megacap earnings after {LIST_ENDS} come from the EDGAR refresh "
            "(earnings_reaction_days.csv), which has not run since the "
            f"{previous_session(session)} close: a reaction session on {session} "
            "would not be listed."
        )
    return notes


# --------------------------------------------------------------------
# The event factor


@dataclass(frozen=True)
class ClassScale:
    """One class's measured dispersion against the window's."""

    sessions: int
    raw_ratio: float | None
    ratio: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "sessions": self.sessions,
            "raw_ratio": None if self.raw_ratio is None else round(self.raw_ratio, 4),
            "ratio": round(self.ratio, 4),
        }


def history_label(day: date, earnings_dates: frozenset[date]) -> str:
    if is_fomc_day(day):
        return "fomc"
    return "earnings" if day in earnings_dates else "none"


def shrunk(raw: float, sessions: int) -> float:
    if sessions < MIN_SESSIONS:
        return 1.0
    low, high = RATIO_BOUNDS
    return float(np.clip(1.0 + (raw - 1.0) * sessions / (sessions + PRIOR_SESSIONS), low, high))


def measure(
    days: Sequence[date], returns_pct: Sequence[float], earnings_dates: frozenset[date]
) -> dict[str, ClassScale]:
    """Each class's dispersion ratio over the last WINDOW sessions."""
    values = np.asarray(returns_pct, dtype=np.float64)[-WINDOW:]
    days = list(days)[-WINDOW:]
    if len(days) != len(values):
        raise ValueError("one label is needed for each return")
    finite = np.isfinite(values)
    values = values[finite]
    labels = np.asarray(
        [history_label(d, earnings_dates) for d, ok in zip(days, finite, strict=True) if ok]
    )
    if values.size == 0:
        return {name: ClassScale(0, None, 1.0) for name in CLASSES}
    center = float(np.median(values))
    spread = np.abs(values - center)
    overall = float(np.mean(spread))
    masks = {
        "fomc": labels == "fomc",
        "earnings": labels == "earnings",
        "none": labels == "none",
        "not_fomc": labels != "fomc",
    }
    scales: dict[str, ClassScale] = {}
    for name in CLASSES:
        mask = masks[name]
        count = int(mask.sum())
        if count == 0 or overall <= 0:
            scales[name] = ClassScale(count, None, 1.0)
            continue
        raw = float(np.mean(spread[mask])) / overall
        scales[name] = ClassScale(count, raw, shrunk(raw, count))
    return scales


def forecast_label(day: date, earnings: EarningsKnown) -> str | None:
    """A forecast session's class (module docstring); None when unknown."""
    fomc_known = day <= FOMC_ENDS
    if fomc_known and is_fomc_day(day):
        return "fomc"
    if earnings.known_for(day):
        if earnings.is_reaction(day):
            return "earnings"
        if fomc_known:
            return "none"
    return "not_fomc" if fomc_known else None


@dataclass(frozen=True)
class EventFactor:
    """The measured ratios and what they make of each forecast session."""

    scales: Mapping[str, ClassScale]
    sessions: tuple[date, ...]
    labels: tuple[str | None, ...]
    multipliers: np.ndarray
    window_sessions: int

    def apply(self, daily_quantiles_pct: np.ndarray) -> np.ndarray:
        """The daily quantiles (steps x 9) scaled about each step's median."""
        values = np.asarray(daily_quantiles_pct, dtype=np.float64)
        steps = min(len(values), len(self.multipliers))
        out = values.copy()
        median = values[:steps, values.shape[1] // 2 : values.shape[1] // 2 + 1]
        out[:steps] = median + (values[:steps] - median) * self.multipliers[:steps, None]
        return np.maximum.accumulate(out, axis=1)

    def to_dict(self) -> dict[str, Any]:
        target = self.labels[0] if self.labels else None
        return {
            "window_sessions": self.window_sessions,
            "classes": {name: scale.to_dict() for name, scale in self.scales.items()},
            "target_label": target,
            "target_multiplier": round(float(self.multipliers[0]), 4)
            if len(self.multipliers)
            else 1.0,
            "fomc_sessions_ahead": [
                day.isoformat()
                for day, label in zip(self.sessions, self.labels, strict=True)
                if label == "fomc"
            ],
            "unknown_from": next(
                (
                    day.isoformat()
                    for day, label in zip(self.sessions, self.labels, strict=True)
                    if label is None
                ),
                None,
            ),
        }


def event_factor(
    history_days: Sequence[date],
    history_returns_pct: Sequence[float],
    forecast_sessions: Sequence[date],
    earnings: EarningsKnown | None = None,
) -> EventFactor:
    """The factor for a forecast whose first session is forecast_sessions[0]."""
    earnings = earnings if earnings is not None else EarningsKnown.read()
    scales = measure(history_days, history_returns_pct, earnings.dates())
    labels = tuple(forecast_label(day, earnings) for day in forecast_sessions)
    multipliers = np.asarray(
        [scales[label].ratio if label is not None else 1.0 for label in labels], dtype=np.float64
    )
    return EventFactor(
        scales=scales,
        sessions=tuple(forecast_sessions),
        labels=labels,
        multipliers=multipliers,
        window_sessions=min(WINDOW, len(history_returns_pct)),
    )


__all__ = [
    "CLASSES",
    "ClassScale",
    "EarningsKnown",
    "EventFactor",
    "ScheduledEvent",
    "calendar_notes",
    "event_factor",
    "forecast_label",
    "history_label",
    "measure",
    "session_events",
    "shrunk",
    "unknown_kinds",
]
