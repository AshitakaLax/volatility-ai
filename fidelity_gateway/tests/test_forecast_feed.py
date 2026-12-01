"""bridge/forecast_feed.py: the web server's calendar and report in force,
relayed to a phone as the status's `forecast` part.

A fake fetch answers each route the way the server does (snake_case, as
server/forecast_generator.py and server/risk_forecasts.py serve them); the
root tests/test_notifier_forecast_seam.py runs the feed against the real
routes. The clock is injected and refresh() is called directly: nothing
waits on time or a thread.
"""

from __future__ import annotations

import pytest

from engine.core.exceptions import ConfigurationError
from fidelity_gateway.bridge.forecast_feed import (
    FeedError,
    ForecastFeed,
    calendar_part,
    kept_by,
    model_label,
    report_part,
    web_url,
)

T0 = 1_796_162_400.0  # 2026-12-01 22:00 UTC
SHA = "a" * 64
OTHER = "b" * 64
BASE = "http://127.0.0.1:8000"

CPI = {
    "kind": "cpi",
    "event": "CPI inflation report (November 2026)",
    "impact": "high",
    "session": "2026-12-10",
    "time_utc": "2026-12-10T13:30:00Z",
    "time_et": "08:30",
    "source": "BLS release schedule (engine/data/macro_calendar.py)",
    "detail": "before the open: the move lands in the opening print",
}


def status_answer(**calendar) -> dict:
    return {
        "can_generate": True,
        "target_session": "2026-12-02",
        "runs": [],
        "calendar": {
            "session": "2026-12-02",
            "events": [],
            "notes": [],
            "unknown": [],
            "ahead": [
                {"session": "2026-12-03", "events": [], "unknown": ["earnings"]},
                {"session": "2026-12-10", "events": [CPI], "unknown": ["earnings"]},
            ],
            **calendar,
        },
    }


def horizon(label: str, days: int, median: float, spread: float = 1.0, up: float = 0.52) -> dict:
    """A horizon's summary: the 1-day one's ranges, `spread` times as wide."""
    return {
        "label": label,
        "trading_days": days,
        "bin_width_pct": 1.5,
        "underflow_prob": 0.05,
        "overflow_prob": 0.05,
        "bins": [],
        "summary": {
            "mean_pct": median + 0.1,
            "median_pct": median,
            "std_pct": round(3.0 * spread, 2),
            "prob_positive": up,
            "expected_shortfall_5pct": round(-8.4 * spread, 2),
            "quantiles_pct": {
                "p01": round(-12.0 * spread, 2),
                "p05": round(-6.6 * spread, 2),
                "p25": round(-2.0 * spread, 2),
                "p75": round(2.1 * spread, 2),
                "p95": round(6.4 * spread, 2),
                "p99": round(9.0 * spread, 2),
            },
        },
    }


def whole(sha: str = SHA, session: str = "2026-12-02", **report) -> dict:
    return {
        "sha256": sha,
        "symbol": "TQQQ",
        "session": session,
        "newest": True,
        "report": {
            "schema_version": "1.2.0",
            "symbol": "TQQQ",
            "as_of": "2026-12-02T12:45:03Z",
            "target_session": session,
            "base_price": 52.13,
            "model": "amazon/chronos-2 zero-shot (direct 64-session quantiles; "
            "FOMC and megacap-earnings sessions scaled)",
            "prompt_version": "forecast-generator-v2",
            "execution_signals": {
                "data_quality": {
                    "confidence_score": 1.0,
                    "source_coverage": "mixed",
                    "missing_inputs": [],
                },
                "regime": "mean_reverting_range",
                "volatility_state": "normal",
                # Half the 1-day 90% range, as the generator makes it.
                "expected_1d_move_pct": 6.5,
                "skew_bias": "neutral",
                "overnight_gap_risk": "moderate",
                "next_day_catalysts": [
                    {"event": "Megacap earnings reaction: AVGO", "impact": "high"}
                ],
            },
            "horizons": {
                # Not in their order: the feed puts them in it.
                "next_year": horizon("Next Year (252D)", 252, 9.8, spread=6.2, up=0.58),
                "next_week": horizon("Next Week (5D)", 5, 0.4, spread=2.2, up=0.53),
                "tomorrow": horizon("Tomorrow (1D)", 1, 0.1),
                "next_quarter": horizon("Next Quarter (63D)", 63, 2.6, spread=4.4, up=0.55),
                "next_month": horizon("Next Month (21D)", 21, 1.0, spread=3.1, up=0.54),
            },
            **report,
        },
        "receipts": [
            {"received_at": "2026-12-02T12:45:09Z", "operator": "forecast service", "via": "check"}
        ],
        "inputs": {
            "snapshot": {
                "symbol": "TQQQ",
                "target_session": session,
                "overnight_futures_symbol": "NQ=F",
                "overnight_futures_change_pct": 0.42,
                "pre_market_change_pct": None,
                "vxn_level": 27.3,
                "vix_level": 18.9,
                "us_10y_yield_pct": 4.12,
            },
            "diagnostics": {
                "event_factor": {
                    "window_sessions": 1260,
                    "classes": {
                        "earnings": {"sessions": 130, "raw_ratio": 1.18, "ratio": 1.14},
                        "fomc": {"sessions": 40, "raw_ratio": 1.21, "ratio": 1.12},
                    },
                    "target_label": "earnings",
                    "target_multiplier": 1.14,
                }
            },
        },
    }


class FakeWeb:
    """The web server's three read routes, as canned answers; every URL asked."""

    def __init__(self) -> None:
        self.status = status_answer()
        self.rows = [{"sha256": SHA, "session": "2026-12-02", "newest": True}]
        self.upcoming = "2026-12-02"
        self.reports = {SHA: whole()}
        self.down: str | None = None
        self.asked: list[str] = []

    def __call__(self, url: str):
        self.asked.append(url)
        if self.down:
            raise FeedError(self.down)
        path = url.removeprefix(BASE)
        if path == "/api/forecast/status":
            return self.status
        if path.startswith("/api/live/risk-forecasts/reports?"):
            return {
                "symbol": "TQQQ",
                "symbols": ["TQQQ"],
                "upcoming_session": self.upcoming,
                "reports": self.rows,
            }
        if path.startswith("/api/live/risk-forecasts/report?sha256="):
            return self.reports[path.rsplit("=", 1)[1]]
        raise AssertionError(f"not a route the feed reads: {url}")


def feed(web: FakeWeb, symbols=("TQQQ",), clock=lambda: T0) -> ForecastFeed:
    return ForecastFeed(BASE, symbols, get=web, clock=clock)


def test_the_calendar_and_the_report_in_force_reach_the_part():
    web = FakeWeb()
    forecasts = feed(web)
    forecasts.refresh()
    part = forecasts.part("tqqq")
    assert part["symbol"] == "TQQQ" and part["session"] == "2026-12-02"
    assert part["error"] is None and part["errorSince"] is None
    calendar = part["calendar"]
    assert calendar["session"] == "2026-12-02" and calendar["events"] == []
    assert calendar["ahead"][1]["events"] == [
        {
            "kind": "cpi",
            "event": "CPI inflation report (November 2026)",
            "impact": "high",
            "timeEt": "08:30",
            "timeUtc": "2026-12-10T13:30:00Z",
            "detail": "before the open: the move lands in the opening print",
            "source": "BLS release schedule (engine/data/macro_calendar.py)",
        }
    ]
    assert calendar["ahead"][0]["unknown"] == ["earnings"]
    report = part["report"]
    assert report["sha256"] == SHA and report["session"] == "2026-12-02"
    assert report["model"] == "Chronos-2"
    assert report["keptBy"] == "kept by the forecast service"
    assert report["basePrice"] == 52.13 and report["expectedMove"] == 6.5
    assert (report["regime"], report["volatility"], report["gapRisk"], report["skew"]) == (
        "mean_reverting_range",
        "normal",
        "moderate",
        "neutral",
    )
    # Horizons in their own order, whatever order the report kept them in.
    assert [h["key"] for h in report["horizons"]] == [
        "tomorrow",
        "next_week",
        "next_month",
        "next_quarter",
        "next_year",
    ]
    assert report["horizons"][0] == {
        "key": "tomorrow",
        "label": "Tomorrow (1D)",
        "days": 1,
        "median": 0.1,
        "mean": pytest.approx(0.2),
        "p05": -6.6,
        "p25": -2.0,
        "p75": 2.1,
        "p95": 6.4,
        "probUp": 0.52,
        "es5": -8.4,
    }
    assert report["catalysts"] == [
        {"event": "Megacap earnings reaction: AVGO", "impact": "high", "timeUtc": None}
    ]
    assert report["factor"]["label"] == "earnings" and report["factor"]["multiplier"] == 1.14
    assert report["factor"]["classes"]["fomc"] == {"sessions": 40, "rawRatio": 1.21, "ratio": 1.12}
    # What was read, the overnight move first, named for its future; what was
    # not read is left out.
    assert report["readings"] == [
        {
            "field": "overnight_futures_change_pct",
            "label": "NQ=F since the close",
            "value": 0.42,
            "kind": "change",
        },
        {"field": "vxn_level", "label": "VXN", "value": 27.3, "kind": "level"},
        {"field": "vix_level", "label": "VIX", "value": 18.9, "kind": "level"},
        {"field": "us_10y_yield_pct", "label": "10-year yield", "value": 4.12, "kind": "percent"},
    ]


def test_no_report_for_the_coming_session_is_none_not_an_older_one():
    web = FakeWeb()
    web.rows = [{"sha256": OTHER, "session": "2026-12-01", "newest": True}]
    forecasts = feed(web)
    forecasts.refresh()
    part = forecasts.part("TQQQ")
    assert part["report"] is None
    assert part["session"] == "2026-12-02" and part["calendar"] is not None
    assert not any("sha256=" in url for url in web.asked)


def test_the_newest_report_for_the_session_is_the_one_in_force():
    web = FakeWeb()
    web.rows = [
        {"sha256": OTHER, "session": "2026-12-02", "newest": True},
        {"sha256": SHA, "session": "2026-12-02", "newest": False},
    ]
    web.reports[OTHER] = whole(OTHER)
    forecasts = feed(web)
    forecasts.refresh()
    assert forecasts.part("TQQQ")["report"]["sha256"] == OTHER


def test_a_report_is_read_whole_once_until_another_is_in_force():
    web = FakeWeb()
    forecasts = feed(web)
    forecasts.refresh()
    forecasts.refresh()
    assert sum("sha256=" in url for url in web.asked) == 1
    web.rows = [{"sha256": OTHER, "session": "2026-12-02", "newest": True}]
    web.reports[OTHER] = whole(OTHER)
    forecasts.refresh()
    assert forecasts.part("TQQQ")["report"]["sha256"] == OTHER
    assert sum("sha256=" in url for url in web.asked) == 2


def test_unchanged_answers_make_an_equal_part_so_no_status_is_resent():
    web = FakeWeb()
    now = [T0]
    forecasts = feed(web, clock=lambda: now[0])
    forecasts.refresh()
    first = forecasts.part("TQQQ")
    now[0] += 600
    forecasts.refresh()
    assert forecasts.part("TQQQ") == first


def test_a_web_server_that_does_not_answer_is_said_and_what_was_read_is_kept():
    web = FakeWeb()
    now = [T0]
    forecasts = feed(web, clock=lambda: now[0])
    forecasts.refresh()
    web.down = "no answer ([Errno 111] Connection refused)"
    now[0] += 60
    forecasts.refresh()
    part = forecasts.part("TQQQ")
    assert part["report"]["sha256"] == SHA and part["calendar"] is not None
    assert part["error"].startswith(f"The web server at {BASE} did not give the calendar")
    assert "Connection refused" in part["error"]
    assert part["errorSince"] == "2026-12-01T22:01:00Z"
    # Still failing a minute later: the same part, so nothing is resent.
    now[0] += 60
    forecasts.refresh()
    assert forecasts.part("TQQQ") == part
    # Back: the error is gone.
    web.down = None
    forecasts.refresh()
    back = forecasts.part("TQQQ")
    assert back["error"] is None and back["errorSince"] is None


def test_with_nothing_read_yet_a_failure_says_why():
    web = FakeWeb()
    web.down = "no answer (timed out)"
    forecasts = feed(web)
    forecasts.refresh()
    part = forecasts.part("TQQQ")
    assert part["calendar"] is None and part["report"] is None
    assert "timed out" in part["error"]


def test_any_error_a_fetch_raises_is_the_routes_failure():
    def broken(url: str):
        raise ValueError("Expecting value: line 1 column 1")

    forecasts = ForecastFeed(BASE, ["TQQQ"], get=broken, clock=lambda: T0)
    forecasts.refresh()
    assert "ValueError" in forecasts.part("TQQQ")["error"]


def test_each_fund_has_its_own_report_and_the_calendar_is_read_once():
    web = FakeWeb()
    forecasts = feed(web, symbols=("TQQQ", "UPRO", None, "TQQQ"))
    assert forecasts.symbols == ("TQQQ", "UPRO")
    forecasts.refresh()
    assert sum(url.endswith("/api/forecast/status") for url in web.asked) == 1
    assert any("symbol=UPRO" in url for url in web.asked)
    assert forecasts.part("UPRO") is not None
    assert forecasts.part("SPY") is None and forecasts.part(None) is None


def test_before_the_first_refresh_there_is_no_part():
    assert feed(FakeWeb()).part("TQQQ") is None


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        (None, "http://127.0.0.1:8000"),
        ("http://127.0.0.1:8000/", "http://127.0.0.1:8000"),
        ("https://forecasts.lan", "https://forecasts.lan"),
    ],
)
def test_the_web_url(given, expected):
    assert web_url(given) == expected


@pytest.mark.parametrize("bad", ["127.0.0.1:8000", "ftp://x", "http://x/api", "http://"])
def test_a_web_url_that_is_not_one_is_refused(bad):
    with pytest.raises(ConfigurationError):
        web_url(bad)


def test_the_models_name_as_the_web_page_gives_it():
    assert (
        model_label("historical-bootstrap baseline, no model (5-session ...)")
        == "Historical baseline"
    )
    assert model_label("amazon/chronos-2 zero-shot (direct ...)") == "Chronos-2"
    assert model_label("claude-opus research prompt (v3)") == "claude-opus research prompt"
    assert model_label(None) == "unnamed model"


def test_who_kept_it_as_the_web_page_says():
    assert (
        kept_by([{"via": "check", "operator": "forecast service"}])
        == "kept by the forecast service"
    )
    assert kept_by([{"via": "check", "operator": "levi"}]) == "kept by levi"
    assert kept_by([{"via": "check", "operator": None}]) == "kept from the page"
    assert kept_by([{"via": "import"}]) == "imported from a file"
    assert kept_by([{"via": "archive:paper-ultimate"}]) == "copied from paper-ultimate's archive"
    assert kept_by([]) is None


def test_a_calendar_the_server_could_not_read_keeps_its_note():
    part = calendar_part(
        {
            "session": None,
            "events": [],
            "notes": ["The calendar could not be read: OSError"],
            "ahead": [],
        }
    )
    assert part["session"] is None and part["notes"] == ["The calendar could not be read: OSError"]


def test_a_report_made_elsewhere_has_no_inputs_and_still_reads():
    answer = whole()
    answer["inputs"] = None
    answer["report"]["execution_signals"]["next_day_catalysts"] = [
        {"event": "FOMC statement", "impact": "high", "time_utc": "19:00"},
        {"impact": "low"},  # no event: left out
    ]
    part = report_part(answer)
    assert part["readings"] == [] and part["factor"] is None
    assert part["catalysts"] == [{"event": "FOMC statement", "impact": "high", "timeUtc": "19:00"}]


# -- the app's vector ------------------------------------------------------------------

JOBS = {
    **CPI,
    "kind": "jobs",
    "event": "Employment Situation jobs report (November 2026)",
    "session": "2026-12-04",
    "time_utc": "2026-12-04T13:30:00Z",
}
AVGO = {
    "kind": "earnings",
    "event": "Megacap earnings reaction: AVGO",
    "impact": "high",
    "session": "2026-12-04",
    "time_utc": None,
    "time_et": None,
    "source": "SEC EDGAR 8-K filings (data/external/earnings_reaction_days.csv)",
    "detail": "AVGO reported after the previous close; the move lands at the open",
}


def vector_web() -> FakeWeb:
    """Friday 2026-12-04, the jobs report and an AVGO reaction session: every
    shape a phone reads -- events today, a later day with nothing known, one
    with a release, a note, and a report with its factor and readings."""
    web = FakeWeb()
    web.upcoming = "2026-12-04"
    web.status = status_answer(
        session="2026-12-04",
        events=[JOBS, AVGO],
        notes=["The FOMC calendar ends 2027-12-08; a decision on 2027-12-20 would not be listed."],
        ahead=[
            {"session": "2026-12-07", "events": [], "unknown": ["earnings"]},
            {"session": "2026-12-10", "events": [CPI], "unknown": ["earnings"]},
        ],
    )
    web.rows = [{"sha256": SHA, "session": "2026-12-04", "newest": True}]
    web.reports = {SHA: whole(session="2026-12-04")}
    web.reports[SHA]["report"]["execution_signals"]["next_day_catalysts"] = [
        {"event": JOBS["event"], "impact": "high", "time_utc": JOBS["time_utc"]},
        {"event": AVGO["event"], "impact": "high"},
    ]
    return web


def test_the_part_is_the_apps_vector():
    """forecast-part-v1.json, which the app's ForecastTest.kt reads: the two
    sides agree on the part's shape only through it."""
    import json

    from fidelity_gateway.tests.bridge_support import NOTIFY_VECTORS

    path = NOTIFY_VECTORS / "forecast-part-v1.json"
    if not path.exists():
        pytest.skip(f"the app's vectors are not checked out at {path}")
    forecasts = feed(vector_web())
    forecasts.refresh()
    assert forecasts.part("TQQQ") == json.loads(path.read_text(encoding="utf-8"))["forecast"]
