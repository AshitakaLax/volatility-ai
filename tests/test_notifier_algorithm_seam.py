"""The trader notifier's `algorithm` part read from the web server's real
deployment route.

fidelity_gateway/bridge/algorithm_feed.py and server/live.py meet only over
HTTP and share no code: fidelity_gateway imports nothing from server/ or
research/. This is what notices the day the deployment view stops being what
the feed reads. A Live-page switch is queued through the real router and
applied the way the supervisor applies it between sessions, then the feed
fetches through the server's own TestClient.
"""

from __future__ import annotations

import pytest

from fidelity_gateway.bridge.algorithm_feed import AlgorithmFeed
from fidelity_gateway.bridge.forecast_feed import FeedError


@pytest.fixture
def served(deployments):
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient

    from server.app import app

    client = TestClient(app)

    def get(url: str):
        answer = client.get(url.removeprefix("http://testserver"))
        if answer.status_code != 200:
            raise FeedError(f"HTTP {answer.status_code}")
        return answer.json()

    return client, AlgorithmFeed("http://testserver", ["paper"], get=get)


@pytest.fixture
def deployments(tmp_path, monkeypatch):
    """One paper deployment whose config grants the Live page's switch, as
    server/tests/test_live_control_api.py registers it."""
    import yaml

    from engine.core.persistence import LedgerStore
    from server.tests.test_live_control_api import PAPER

    ledger = tmp_path / "paper.db"
    LedgerStore(str(ledger)).close()
    entries = {
        "paper": {
            "label": "Paper",
            "config": PAPER,
            "state_db": str(ledger),
            "control_dir": str(tmp_path / "control-paper"),
        }
    }
    registry = tmp_path / "deployments.yaml"
    registry.write_text(yaml.safe_dump({"deployments": entries}), encoding="utf-8")
    monkeypatch.setenv("VAI_DEPLOYMENTS", str(registry))
    return entries


def test_the_feed_names_the_configs_algorithm_then_the_live_pages_switch(served, deployments):
    from server.tests.test_live_control_api import send, trader_with_algorithms

    client, feed = served
    feed.refresh()
    before = feed.part("paper")
    assert before["error"] is None and before["source"] == "config"
    assert before["strategyId"] and before["name"] and before["summary"]
    assert before["changedAt"] is None and before["reported"] is False

    response = send(
        client,
        "paper",
        "switch_algorithm",
        args={
            "strategy_id": "fixed",
            "strategy_params": {"allocation_pct": 0.05},
            "step": 0.01,
            "profit_target": 0.005,
        },
        reason="a paper trial",
        timing="next_session",
    )
    assert response.status_code == 202, response.text
    trader_with_algorithms(deployments["paper"]).poll()

    feed.refresh()
    after = feed.part("paper")
    assert after["strategyId"] == "fixed" and after["name"] == "Fixed"
    assert after["source"] == "web" and after["reason"] == "a paper trial"
    assert after["changedAt"] and "tester" not in str(after)
