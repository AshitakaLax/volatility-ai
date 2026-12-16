"""bridge/algorithm_feed.py: what each deployment trades now, relayed to a
phone as the status's `algorithm` part.

A fake fetch answers GET /api/live/deployments/{id} the way server/live.py
serves it (snake_case). The clock is injected and refresh() is called
directly: nothing waits on time or a thread.
"""

from __future__ import annotations

import json

import pytest

from engine.trading.control_inbox import ControlInbox
from fidelity_gateway.bridge.algorithm_feed import (
    AlgorithmFeed,
    algorithm_part,
    reported_part,
    short_name,
    strategy_words,
)
from fidelity_gateway.bridge.forecast_feed import FeedError
from fidelity_gateway.bridge.notifications import EVENT_KINDS, Notifications
from fidelity_gateway.bridge.trader_notifier import TraderWatch, WatchedDeployment

T0 = 1_796_162_400.0  # 2026-12-01 22:00 UTC
BASE = "http://127.0.0.1:8000"
LABEL = (
    "Forecast Window, TQQQ (Dec 14 2026 - Apr 30 2027, the Dec 12 forecast's branches; most profit)"
)

# server/live.py's deployment view of paper-ultimate between sessions on
# 2026-12-15: the Live page's switch to the Forecast Window's paper trial.
SERVED = {
    "strategy_id": "forecast_window",
    "strategy_params": {"window_from": "2026-12-14"},
    "step": 0.002,
    "profit_target": 0.2,
    "summary": "buys each 0.2% dip, sells each lot at +20%",
    "source": "web",
    "profile": None,
    "label": LABEL,
    "changed_by": "someone",
    "changed_at": "2026-12-15T06:43:05.273519+00:00",
    "reason": "Paper trial of forecast-window-tqqq-61f9cf-0",
    "reported": False,
    "config_file": {"strategy_id": "ultimate"},
}


class Web:
    """The web server's deployment routes, failing on demand."""

    def __init__(self, algorithm=SERVED) -> None:
        self.algorithm = algorithm
        self.down = False
        self.asked: list[str] = []

    def __call__(self, url: str):
        self.asked.append(url)
        if self.down:
            raise FeedError("no answer (connection refused)")
        return {"id": url.rsplit("/", 1)[-1], "algorithm": self.algorithm}


class Clock:
    def __init__(self, t: float = T0) -> None:
        self.t = t

    def __call__(self) -> float:
        return self.t


def feed(web, clock=None) -> AlgorithmFeed:
    return AlgorithmFeed(BASE, ["paper-ultimate"], get=web, clock=clock or Clock())


def test_the_name_is_the_labels_head_or_the_strategy_in_words():
    assert short_name(LABEL, "forecast_window") == "Forecast Window, TQQQ"
    assert short_name("hf_entry_gated on RSP (backtest 027b10806eda)", "x") == (
        "hf_entry_gated on RSP"
    )
    assert short_name(None, "hf_entry_gated") == "HF Entry Gated"
    assert short_name(None, "ultimate_rsp") == "Ultimate RSP"
    assert strategy_words("daily_harvest") == "Daily Harvest"
    assert short_name(None, None) is None


def test_the_part_is_the_apps_vector():
    """algorithm-part-v1.json, which the app's AlgorithmTest.kt reads: the two
    sides agree on the part's shape only through it."""
    from fidelity_gateway.tests.bridge_support import NOTIFY_VECTORS

    path = NOTIFY_VECTORS / "algorithm-part-v1.json"
    if not path.exists():
        pytest.skip(f"the app's vectors are not checked out at {path}")
    algorithms = feed(Web())
    algorithms.refresh()
    assert algorithms.part("paper-ultimate") == json.loads(path.read_text("utf-8"))["algorithm"]


def test_who_switched_it_is_not_relayed():
    part = algorithm_part(SERVED)
    assert "changedBy" not in part and "someone" not in json.dumps(part)


def test_it_asks_the_deployments_own_route():
    web = Web()
    feed(web).refresh()
    assert web.asked == [f"{BASE}/api/live/deployments/paper-ultimate"]


def test_a_failed_refresh_keeps_what_was_read_and_says_since_when():
    web, clock = Web(), Clock()
    algorithms = feed(web, clock)
    algorithms.refresh()
    web.down = True
    clock.t += 60
    algorithms.refresh()
    part = algorithms.part("paper-ultimate")
    assert part["name"] == "Forecast Window, TQQQ"
    assert "did not give" in part["error"] and part["errorSince"] == "2026-12-01T22:01:00Z"
    clock.t += 60
    algorithms.refresh()
    assert algorithms.part("paper-ultimate")["errorSince"] == "2026-12-01T22:01:00Z"
    web.down = False
    algorithms.refresh()
    assert algorithms.part("paper-ultimate")["error"] is None


def test_nothing_read_yet_is_none():
    web = Web()
    web.down = True
    algorithms = feed(web)
    algorithms.refresh()
    assert algorithms.part("paper-ultimate") is None
    assert algorithms.part("elsewhere") is None


def test_an_answer_naming_no_strategy_is_no_part():
    assert algorithm_part({"label": "x"}) is None
    assert algorithm_part(None) is None
    assert algorithm_part({**SERVED, "source": "somewhere"})["source"] is None


def test_the_traders_own_report_names_what_it_trades():
    """status.json's `algorithm` while a session runs: what is shown before
    the web server has been read."""
    status = {
        "algorithm": {
            "strategy_id": "forecast_window",
            "summary": "buys each 0.2% dip, sells each lot at +20%",
            "step": 0.002,
            "profit_target": 0.2,
            "override": {
                "changedAt": "2026-12-15T06:43:05+00:00",
                "changedBy": "someone",
                "channel": "web",
                "profile": None,
                "reason": "Paper trial of forecast-window-tqqq-61f9cf-0",
            },
        }
    }
    part = reported_part(status)
    assert part["name"] == "Forecast Window" and part["source"] == "web"
    assert part["reported"] is True and part["label"] is None
    assert part["reason"] == "Paper trial of forecast-window-tqqq-61f9cf-0"
    plain = reported_part({"algorithm": {"strategy_id": "ultimate", "summary": "s"}})
    assert plain["source"] == "config" and plain["changedAt"] is None
    assert reported_part({}) is None and reported_part(None) is None


# -- in the status a phone is sent -----------------------------------------------------


def _watch(tmp_path, clock, algorithm):
    deployment = WatchedDeployment(
        id="paper-ultimate",
        label="Ultimate (paper)",
        broker="alpaca",
        paper=True,
        symbol="TQQQ",
        control_dir=tmp_path / "control",
    )
    hub = Notifications(tuple(EVENT_KINDS), stream="s1", clock=clock)
    return hub, TraderWatch(deployment, hub, book=lambda *a, **k: None, algorithm=algorithm)


def test_a_deployment_relays_its_algorithm_as_a_status_part(tmp_path):
    clock = Clock()
    inbox = ControlInbox(tmp_path / "control", clock=clock)
    inbox.write_status(state="closed", process="supervisor", heartbeat_seconds=60.0)
    algorithms = feed(Web(), clock)
    algorithms.refresh()
    hub, watch = _watch(tmp_path, clock, lambda: algorithms.part("paper-ultimate"))
    watch.poll(clock())
    assert hub.status["algorithm"]["name"] == "Forecast Window, TQQQ"
    sent: list[dict] = []
    hub.subscribe(lambda kind, payload: sent.append(payload) if kind == "status" else None)
    clock.t += 2
    watch.poll(clock())
    assert sent == []  # the same algorithm: nothing to resend


def test_before_the_web_server_is_read_the_traders_report_stands_in(tmp_path):
    clock = Clock()
    inbox = ControlInbox(tmp_path / "control", clock=clock)
    inbox.write_status(
        state="trading",
        process="loop",
        heartbeat_seconds=60.0,
        algorithm={"strategy_id": "forecast_window", "summary": "s"},
    )
    hub, watch = _watch(tmp_path, clock, lambda: None)
    watch.poll(clock())
    assert hub.status["algorithm"]["name"] == "Forecast Window"
    assert hub.status["algorithm"]["reported"] is True


def test_without_an_algorithm_feed_the_status_has_no_algorithm(tmp_path):
    clock = Clock()
    hub, watch = _watch(tmp_path, clock, None)
    watch.poll(clock())
    assert "algorithm" not in hub.status
