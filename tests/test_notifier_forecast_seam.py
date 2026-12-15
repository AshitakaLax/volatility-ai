"""The trader notifier's forecast read from the web server's real routes.

fidelity_gateway/bridge/forecast_feed.py and the server's forecast routes
(server/forecast_generator.py, server/risk_forecasts.py) meet only over HTTP
and share no code: fidelity_gateway imports nothing from server/ or
research/. This is what notices the day the server's JSON stops being what
the feed reads. A report the real generator made is kept with its inputs, as
the forecast service keeps it, and the feed fetches through the server's own
TestClient, with the server's clock held on the evening before the session.
"""

from __future__ import annotations

from datetime import UTC, date, datetime

import pytest

from fidelity_gateway.bridge.forecast_feed import FeedError, ForecastFeed

# Written against the earnings list as it ended on 2026-11-03 (conftest.py).
pytestmark = pytest.mark.usefixtures("earnings_list_through_2026_11_03")

SESSION = date(2026, 12, 10)  # a CPI day
EVENING_BEFORE = datetime(2026, 12, 10, 3, 0, tzinfo=UTC)  # 22:00 ET on Dec 9


@pytest.fixture
def served(tmp_path, monkeypatch):
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient

    from research.forecast_generator.events import EarningsKnown
    from research.risk_overlay.forecasts import ForecastStore
    from research.tests.test_forecast_generator import run_for
    from server import forecast_generator, risk_forecasts
    from server.app import app

    monkeypatch.setenv("VAI_FORECAST_DB", str(tmp_path / "forecasts" / "risk_reports.db"))
    monkeypatch.setattr(forecast_generator, "_now", lambda: EVENING_BEFORE)
    monkeypatch.setattr(risk_forecasts, "_now", lambda: EVENING_BEFORE)
    made = run_for(
        SESSION,
        earnings=EarningsKnown(
            reactions={SESSION: ("AVGO",)}, refreshed_at=datetime(2030, 1, 1, tzinfo=UTC)
        ),
    )
    # Its id is the store's: a report is kept as the web page sends it
    # (forecasts.as_the_page_sends), so one report has one id however it came.
    stored = ForecastStore().record(
        made.report,
        via="check",
        operator="forecast service",
        inputs={
            "snapshot": made.snapshot,
            "diagnostics": made.diagnostics,
            "sources": made.sources,
        },
    )
    client = TestClient(app)

    def get(url: str):
        answer = client.get(url.removeprefix("http://testserver"))
        if answer.status_code != 200:
            raise FeedError(f"HTTP {answer.status_code}")
        return answer.json()

    return made, stored["sha256"], ForecastFeed("http://testserver", ["TQQQ"], get=get)


def test_the_feed_reads_the_calendar_and_the_report_in_force(served):
    made, sha, feed = served
    feed.refresh()
    part = feed.part("TQQQ")
    assert part["error"] is None
    assert part["session"] == "2026-12-10"

    calendar = part["calendar"]
    assert calendar["session"] == "2026-12-10"
    assert [(e["kind"], e["timeEt"]) for e in calendar["events"]] == [("cpi", "08:30")]
    assert len(calendar["ahead"]) == 4
    assert all("session" in day and "events" in day for day in calendar["ahead"])

    report = part["report"]
    assert report["sha256"] == sha
    assert report["session"] == "2026-12-10"
    assert report["model"] == "Historical baseline"
    assert report["keptBy"] == "kept by the forecast service"
    signals = made.report["execution_signals"]
    assert report["expectedMove"] == signals["expected_1d_move_pct"]
    assert report["gapRisk"] == signals["overnight_gap_risk"]
    assert [h["key"] for h in report["horizons"]] == [
        "tomorrow",
        "next_week",
        "next_month",
        "next_quarter",
        "next_year",
    ]
    tomorrow = made.report["horizons"]["tomorrow"]["summary"]
    assert report["horizons"][0]["median"] == tomorrow["median_pct"]
    assert report["horizons"][0]["p95"] == tomorrow["quantiles_pct"]["p95"]
    assert report["horizons"][0]["probUp"] == tomorrow["prob_positive"]
    assert {c["event"] for c in report["catalysts"]} == {
        "CPI inflation report (November 2026)",
        "Megacap earnings reaction: AVGO",
    }
    factor = made.diagnostics["event_factor"]
    assert report["factor"]["label"] == "earnings"
    assert report["factor"]["multiplier"] == factor["target_multiplier"]
    assert (
        report["factor"]["classes"]["earnings"]["sessions"]
        == factor["classes"]["earnings"]["sessions"]
    )
    fields = [reading["field"] for reading in report["readings"]]
    assert {"vxn_level", "vix_level", "us_10y_yield_pct"} <= set(fields)


def test_before_any_report_for_the_session_there_is_none(served, monkeypatch):
    from server import forecast_generator, risk_forecasts

    # The session after: the calendar moves on, and no report is kept for it.
    later = datetime(2026, 12, 11, 3, 0, tzinfo=UTC)
    monkeypatch.setattr(forecast_generator, "_now", lambda: later)
    monkeypatch.setattr(risk_forecasts, "_now", lambda: later)
    _, _, feed = served
    feed.refresh()
    part = feed.part("TQQQ")
    assert part["session"] == "2026-12-11" and part["report"] is None
    assert part["calendar"]["session"] == "2026-12-11"
