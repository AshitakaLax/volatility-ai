"""
Static calendar of the scheduled U.S. macro releases that move the
Nasdaq-100: CPI, PPI, the Employment Situation and the PCE price index.

--------------------------------------------------------------------
WHY STATIC, NOT AN INGESTION PIPELINE

Same rationale as fomc_calendar.py, which this module mirrors: the
agencies publish each year's release dates in the autumn before it, the
list is short, and a hand-verified, sourced list is the complete
implementation. docs/daily_risk_report_plan.md named the gap ("There is
no CPI, payrolls or UMich release calendar yet") and the proxy report
(research/risk_overlay/proxy.py) carries it as a known one.

--------------------------------------------------------------------
WHAT IS LISTED, AND WHY ONLY FORWARD

The forecast generator (research/forecast_generator/events.py) reads this
to say what is scheduled for the session a report is for, and to put the
release in the report's next_day_catalysts. Nothing here is a model input
and nothing measures history from it, so the list starts with the first
release after it was written (December 2026). A strategy that wanted to
size on release days would need the past dates too -- and the measurement
the FOMC and earnings calendars recorded before they were built.

Every release is at 08:30 Eastern, before the regular session: its move
lands in the open, not intraday.

  cpi    BLS Consumer Price Index                       high
  jobs   BLS Employment Situation (payrolls)            high
  ppi    BLS Producer Price Index                       medium
  pce    BEA Personal Income and Outlays (PCE prices)   medium

The impact grades are the report schema's (low / medium / high) and are
the conventional ranking of these releases for the index, not a
measurement here. CPI and payrolls are the two the market reprices the
rate path on; PPI and PCE mostly confirm what CPI already showed.

--------------------------------------------------------------------
PROVENANCE

Read on 2026-12-01 from the agencies' published schedules -- bls.gov's
"Schedule of Releases" pages for the CPI, PPI and Employment Situation
(and its 2027 Schedule of Selected Releases), and bea.gov's release
schedule for next year -- through web search, as this repository's
build network does not reach either host. Each of the four schedules was
confirmed by a second, separate search (BLS's series page against its
monthly calendar; BEA's schedule against its release listings), and the
December 2026 PCE date is the one the October 2026 release names as its
next. The 2026 lapse in appropriations moved releases in February 2026
only (bls.gov's revised-release-dates page). Every date below is checked
to be an NYSE session by engine/tests/test_macro_calendar.py.

--------------------------------------------------------------------
MAINTENANCE

The list covers 2026-12-01 to 2027-12-31 (MACRO_CALENDAR_STARTS/_ENDS). BLS posts the
next year's schedule each autumn; extending it is data entry against the
same pages. A session after the end is not "no release": the forecast
generator says the calendar has run out instead of listing nothing.
Agencies do move dates (a lapse in appropriations, a holiday); a moved
release is an edit here, recorded in CHANGELOG.md.

JOIN SEMANTICS: like fomc_calendar's, an exact match on the Eastern
calendar date of the session.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, time


@dataclass(frozen=True)
class ReleaseSeries:
    """One recurring release: what it is, who publishes it, when in the day."""

    key: str
    name: str
    agency: str
    at_eastern: time
    impact: str
    # release date -> the reference period it reports ("November 2026")
    dates: dict[date, str]


@dataclass(frozen=True)
class MacroRelease:
    """One release on one session."""

    key: str
    name: str
    agency: str
    reference_period: str
    session: date
    at_eastern: time
    impact: str

    @property
    def event(self) -> str:
        return f"{self.name} ({self.reference_period})"


def _months(rows: list[tuple[int, int, int, str]]) -> dict[date, str]:
    return {date(y, m, d): period for y, m, d, period in rows}


RELEASE_TIME = time(8, 30)

CPI = ReleaseSeries(
    key="cpi",
    name="CPI inflation report",
    agency="BLS",
    at_eastern=RELEASE_TIME,
    impact="high",
    dates=_months(
        [
            (2026, 12, 10, "November 2026"),
            (2027, 1, 13, "December 2026"),
            (2027, 2, 11, "January 2027"),
            (2027, 3, 10, "February 2027"),
            (2027, 4, 13, "March 2027"),
            (2027, 5, 12, "April 2027"),
            (2027, 6, 10, "May 2027"),
            (2027, 7, 14, "June 2027"),
            (2027, 8, 11, "July 2027"),
            (2027, 9, 14, "August 2027"),
            (2027, 10, 14, "September 2027"),
            (2027, 11, 10, "October 2027"),
            (2027, 12, 10, "November 2027"),
        ]
    ),
)

JOBS = ReleaseSeries(
    key="jobs",
    name="Employment Situation jobs report",
    agency="BLS",
    at_eastern=RELEASE_TIME,
    impact="high",
    dates=_months(
        [
            (2026, 12, 4, "November 2026"),
            (2027, 1, 8, "December 2026"),
            (2027, 2, 5, "January 2027"),
            (2027, 3, 5, "February 2027"),
            (2027, 4, 2, "March 2027"),
            (2027, 5, 7, "April 2027"),
            (2027, 6, 4, "May 2027"),
            (2027, 7, 2, "June 2027"),
            (2027, 8, 6, "July 2027"),
            (2027, 9, 3, "August 2027"),
            (2027, 10, 8, "September 2027"),
            (2027, 11, 5, "October 2027"),
            (2027, 12, 3, "November 2027"),
        ]
    ),
)

PPI = ReleaseSeries(
    key="ppi",
    name="PPI producer prices",
    agency="BLS",
    at_eastern=RELEASE_TIME,
    impact="medium",
    dates=_months(
        [
            (2026, 12, 15, "November 2026"),
            (2027, 1, 14, "December 2026"),
            (2027, 2, 12, "January 2027"),
            (2027, 3, 12, "February 2027"),
            (2027, 4, 14, "March 2027"),
            (2027, 5, 13, "April 2027"),
            (2027, 6, 11, "May 2027"),
            (2027, 7, 15, "June 2027"),
            (2027, 8, 10, "July 2027"),
            (2027, 9, 10, "August 2027"),
            (2027, 10, 15, "September 2027"),
            (2027, 11, 12, "October 2027"),
            (2027, 12, 15, "November 2027"),
        ]
    ),
)

PCE = ReleaseSeries(
    key="pce",
    name="PCE inflation, Personal Income and Outlays",
    agency="BEA",
    at_eastern=RELEASE_TIME,
    impact="medium",
    dates=_months(
        [
            (2026, 12, 23, "November 2026"),
            (2027, 1, 28, "December 2026"),
            (2027, 2, 25, "January 2027"),
            (2027, 3, 31, "February 2027"),
            (2027, 4, 29, "March 2027"),
            (2027, 5, 27, "April 2027"),
            (2027, 6, 25, "May 2027"),
            (2027, 7, 29, "June 2027"),
            (2027, 8, 25, "July 2027"),
            (2027, 9, 30, "August 2027"),
            (2027, 10, 28, "September 2027"),
            (2027, 11, 24, "October 2027"),
            (2027, 12, 22, "November 2027"),
        ]
    ),
)

SERIES: tuple[ReleaseSeries, ...] = (CPI, JOBS, PPI, PCE)

# From the day the schedules were read: every release of the four from then
# on is listed (the last before it, October's PCE, came on 2026-11-25).
MACRO_CALENDAR_STARTS = date(2026, 12, 1)
MACRO_CALENDAR_ENDS = date(2027, 12, 31)


def covers(session: date) -> bool:
    """Whether the list speaks for `session`: an empty answer from
    releases_on means "none scheduled" only inside this span."""
    return MACRO_CALENDAR_STARTS <= session <= MACRO_CALENDAR_ENDS


def releases_on(session: date) -> tuple[MacroRelease, ...]:
    """The releases scheduled for `session` (an Eastern calendar date),
    high impact first, then by name."""
    found = [
        MacroRelease(
            key=series.key,
            name=series.name,
            agency=series.agency,
            reference_period=series.dates[session],
            session=session,
            at_eastern=series.at_eastern,
            impact=series.impact,
        )
        for series in SERIES
        if session in series.dates
    ]
    return tuple(sorted(found, key=lambda r: (r.impact != "high", r.at_eastern, r.name)))


__all__ = [
    "CPI",
    "JOBS",
    "MACRO_CALENDAR_ENDS",
    "MACRO_CALENDAR_STARTS",
    "PCE",
    "PPI",
    "SERIES",
    "MacroRelease",
    "ReleaseSeries",
    "covers",
    "releases_on",
]
