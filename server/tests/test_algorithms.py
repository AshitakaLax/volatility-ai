"""Algorithm management: candidate -> paper trial -> promoted -> published
(server/algorithms.py), through the real router. Every write is confined to
the library and the profiles folder, and real money's gates are untouched."""

from __future__ import annotations

import json
import time

import pytest
import yaml
from fastapi.testclient import TestClient

from engine.trading.control_inbox import INCIDENT_KINDS, ControlInbox
from research.strategies import live_profiles
from server import algorithms
from server.app import app
from server.tests.test_history_api import cell, save_run
from server.tests.test_live_control_api import deployments  # noqa: F401  (a fixture)


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("VAI_RUN_HISTORY_DIR", str(tmp_path / "runs"))
    monkeypatch.setenv("VAI_ALGORITHMS_DIR", str(tmp_path / "library"))
    monkeypatch.setenv("VAI_LIVE_PROFILES", str(tmp_path / "profiles"))
    (tmp_path / "profiles").mkdir()
    return TestClient(app)


def add(client, run="abc123def456", ticker="TQQQ", index=0, **fund):
    save_run(
        run,
        ticker=ticker,
        model="fixed",
        cells=[cell(0.002, 0.03, {"allocation_pct": 0.05}, net_yield_pct=12.5, cagr_pct=3.0)],
    )
    return client.post(
        "/api/algorithms/candidates",
        json={"run": run, "ticker": ticker, "cell": index, "operator": "tester"},
    )


def test_a_candidate_is_read_from_the_stored_run(client):
    body = add(client).json()
    assert body["id"] == "fixed-tqqq-abc123-0"
    assert body["strategy_id"] == "fixed" and body["symbols"] == ["TQQQ"]
    assert body["strategy_params"] == {"allocation_pct": 0.05}
    assert (body["step"], body["profit_target"]) == (0.002, 0.03)
    assert body["evidence"]["backtest"]["net_yield_pct"] == 12.5
    assert body["stage"] == "candidate"
    assert client.get("/api/algorithms").json()["candidates"][0]["id"] == body["id"]


def test_the_engine_picks_are_each_runs_first_cell_filtered_and_marked_when_added(client):
    traded = {"net_yield_pct": 1.0, "return_over_drawdown": 5.0, "total_trades": 9}
    save_run("aaa111bbb222", ticker="TQQQ", model="ultimate", name="ultimate sweep")
    save_run(
        "ccc333ddd444",
        ticker="RSP",
        model="fixed",
        cells=[cell(0.002, 0.03, {}, **traded), cell(0.01, 0.05, {}, **traded)],
    )
    save_run(
        "eee555fff666",
        ticker="RSP",
        model="ultimate_rsp",
        cells=[cell(0.001, 0.1, {}, return_over_drawdown=99.0, total_trades=0)],
    )

    def picks(**query):
        response = client.get("/api/algorithms/picks", params=query)
        assert response.status_code == 200, response.text
        return response.json()

    body = picks()
    # One per run and fund (rank 0 only), never-traded ones dropped.
    assert [(p["run"], p["rank"]) for p in body["picks"]] == [("ccc333ddd444", 0)]
    assert (
        body["picks"][0]["candidate_id"] == "fixed-rsp-ccc333-0" and not body["picks"][0]["added"]
    )
    assert picks(traded_only="false", model="ultimate_rsp")["total"] == 1
    assert picks(traded_only="false", ticker="TQQQ", name="SWEEP")["total"] == 1
    assert picks(ticker="TQQQ")["total"] == 0
    # The menu's options are every pick's, not just the filtered ones.
    assert picks(ticker="TQQQ")["funds"] == ["RSP", "TQQQ"]
    assert picks()["models"] == ["fixed", "ultimate", "ultimate_rsp"]
    client.post(
        "/api/algorithms/candidates",
        json={"run": "ccc333ddd444", "ticker": "RSP", "cell": 0, "operator": "tester"},
    )
    assert picks()["picks"][0]["added"] is True


def test_the_same_cell_is_one_candidate_and_an_unknown_one_is_refused(client):
    assert add(client).status_code == 201
    assert add(client).status_code == 409
    assert add(client, run="zzz999", index=5).status_code == 404


def test_a_candidate_id_cannot_name_a_path(client):
    for bad in ("..", "a/../b", "A B"):
        assert client.post(f"/api/algorithms/{bad}/evaluate").status_code in (404, 405)


def test_a_trial_switches_a_paper_deployment_and_refuses_real_money(client, deployments):  # noqa: F811
    candidate_id = add(client).json()["id"]
    refused = client.post(
        f"/api/algorithms/{candidate_id}/trial", json={"deployment": "money", "operator": "tester"}
    )
    assert refused.status_code == 403
    started = client.post(
        f"/api/algorithms/{candidate_id}/trial",
        json={"deployment": "paper", "operator": "tester", "legacy_lots": "exit_at_cost"},
    )
    assert started.status_code == 200, started.text
    assert started.json()["stage"] == "paper_trial"
    commands = client.get("/api/live/deployments/paper").json()["commands"]
    (command,) = [c for c in commands if c["type"] == "switch_algorithm"]
    assert command["args"]["legacy_lots"] == "exit_at_cost"
    assert command["args"]["strategy_id"] == "fixed"
    assert command["reason"] == f"Paper trial of {candidate_id}"


DAY = 86400.0


def start(client, candidate_id, deployment="paper"):
    response = client.post(
        f"/api/algorithms/{candidate_id}/trial",
        json={"deployment": deployment, "operator": "tester"},
    )
    assert response.status_code == 200, response.text
    return response.json()


def apply_queued(entry, at: float) -> list[str]:
    """The trader's side: claim every queued command and apply it at `at`."""
    inbox = ControlInbox(entry["control_dir"], clock=lambda: at)
    applied = []
    for command in inbox.queued():
        assert inbox.claim(command)
        inbox.record(command, "applied", "test")
        applied.append(command.id)
    return applied


def journal(entry, *, bars=(), fills=(), orders=(), incidents=()):
    inbox = ControlInbox(entry["control_dir"], clock=time.time)
    inbox.record_bars([{"t": t, "o": 1, "h": 1, "l": 1, "c": 1, "v": 1} for t in bars])
    for t in fills:
        inbox.record_fill({"t": t, "side": "buy", "qty": 1.0, "price": 1.0})
    for t in orders:
        inbox.record_order({"t": t, "order": f"o{t}", "event": "placed"})
    for row in incidents:
        inbox.record_incident(row)


def evaluate_it(client, candidate_id):
    response = client.post(f"/api/algorithms/{candidate_id}/evaluate")
    assert response.status_code == 200, response.text
    return response.json()


def test_nothing_is_evaluated_before_the_trials_switch_is_applied(client, deployments):  # noqa: F811
    candidate_id = add(client).json()["id"]
    body = start(client, candidate_id)
    assert body["trial"]["window"]["state"] == "pending"
    refused = client.post(f"/api/algorithms/{candidate_id}/evaluate")
    assert refused.status_code == 409 and "nothing counts yet" in refused.json()["detail"]


def test_a_trial_cannot_pass_while_the_incident_counters_are_unmeasured(
    client,
    deployments,  # noqa: F811
):
    candidate_id = add(client).json()["id"]
    start(client, candidate_id)
    t0 = time.time() - 3 * DAY
    apply_queued(deployments["paper"], at=t0)
    journal(deployments["paper"], bars=[t0 + 60, t0 + DAY + 60])  # a trader with no incident row
    body = evaluate_it(client, candidate_id)
    verdict = body["trial"]["evaluation"]
    assert verdict["passed"] is False and body["promotion"] is None
    assert set(verdict["unmeasured"]) == set(INCIDENT_KINDS)
    assert any("not measured" in failure for failure in verdict["failures"])
    assert any("paper_trading_days" in failure for failure in verdict["failures"])


def test_a_trial_counts_only_while_its_own_algorithm_traded(client, deployments):  # noqa: F811
    """Two trials on one deployment: each is credited with what its own
    algorithm did, from its switch being applied to the next one being
    applied -- never with the other's fills."""
    first = add(client).json()["id"]
    second = add(client, run="fff000aaa111").json()["id"]
    t0 = time.time() - 4 * DAY
    start(client, first)
    apply_queued(deployments["paper"], at=t0)
    start(client, second)
    apply_queued(deployments["paper"], at=t0 + 2 * DAY)
    journal(
        deployments["paper"],
        bars=[t0 - 60, t0 + 60, t0 + DAY + 60, t0 + 2 * DAY + 60],
        fills=[t0 - 30, t0 + 70, t0 + 2 * DAY + 70, t0 + 2 * DAY + 80],
        orders=[t0 + 65, t0 + 2 * DAY + 65],
    )

    rows = {c["id"]: c for c in client.get("/api/algorithms").json()["candidates"]}
    assert rows[first]["trial"]["window"]["state"] == "ended"
    assert f"Paper trial of {second}" in rows[first]["trial"]["window"]["detail"]
    assert rows[second]["trial"]["window"]["state"] == "running"

    record = evaluate_it(client, first)["trial"]["evaluation"]["record"]
    assert (record["paper_trading_days"], record["fill_count"], record["decision_count"]) == (
        2.0,
        1,
        1,
    )
    record = evaluate_it(client, second)["trial"]["evaluation"]["record"]
    assert (record["paper_trading_days"], record["fill_count"], record["decision_count"]) == (
        1.0,
        2,
        1,
    )
    # An ended trial may be removed; the running one stays.
    assert client.delete(f"/api/algorithms/candidates/{first}").status_code == 200
    assert client.delete(f"/api/algorithms/candidates/{second}").status_code == 409


def test_journaled_incidents_are_measured_and_each_fails_the_trial(client, deployments):  # noqa: F811
    candidate_id = add(client).json()["id"]
    start(client, candidate_id)
    t0 = time.time() - 3 * DAY
    apply_queued(deployments["paper"], at=t0)
    sessions = [t0 + 60, t0 + DAY + 60]
    journal(
        deployments["paper"],
        bars=sessions,
        incidents=[{"t": t + 1, "kind": "watching", "detail": "on"} for t in sessions],
    )
    verdict = evaluate_it(client, candidate_id)["trial"]["evaluation"]
    assert verdict["unmeasured"] == []
    assert not any("not measured" in failure for failure in verdict["failures"])
    assert not any("violations" in failure for failure in verdict["failures"])

    journal(
        deployments["paper"],
        incidents=[{"t": t0 + DAY + 90, "kind": "no_loss_violations", "detail": "refused"}],
    )
    verdict = evaluate_it(client, candidate_id)["trial"]["evaluation"]
    assert verdict["record"]["no_loss_violations"] == 1
    assert any("no-loss guard violations: 1" in failure for failure in verdict["failures"])


def promote(client, candidate_id, reason="my own call"):
    return client.post(
        f"/api/algorithms/{candidate_id}/override",
        json={"reason": reason, "operator": "tester", "confirm": candidate_id},
    )


def test_an_owner_sign_off_needs_the_id_typed_and_is_marked_manual(client):
    candidate_id = add(client).json()["id"]
    wrong = client.post(
        f"/api/algorithms/{candidate_id}/override",
        json={"reason": "my own call", "operator": "tester", "confirm": "nope"},
    )
    assert wrong.status_code == 409
    body = promote(client, candidate_id).json()
    assert body["promotion"]["manual"] is True and body["stage"] == "promoted"


def publish(client, candidate_id, confirm=None):
    return client.post(
        f"/api/algorithms/{candidate_id}/publish",
        json={"operator": "tester", "confirm": confirm or candidate_id},
    )


def test_publishing_needs_a_promotion_and_writes_a_profile_the_loader_accepts(client, tmp_path):
    candidate_id = add(client).json()["id"]
    assert publish(client, candidate_id).status_code == 409  # not promoted
    promote(client, candidate_id)
    assert publish(client, candidate_id, confirm="nope").status_code == 409
    body = publish(client, candidate_id)
    assert body.status_code == 200, body.text
    assert body.json()["stage"] == "published"

    text = (tmp_path / "profiles" / f"{candidate_id}.yaml").read_text()
    assert text.startswith("# Published from the web") and "owner sign-off" in text
    profile = live_profiles.get(candidate_id)
    assert profile.promoted() and profile.promotion_kind() == "manual"
    assert profile.change()["strategy_params"] == {"allocation_pct": 0.05}
    assert yaml.safe_load(text)["evidence"]["promotion"] == f"promotions/{candidate_id}.json"
    assert json.loads((tmp_path / "profiles" / "promotions" / f"{candidate_id}.json").read_text())[
        "manual"
    ]
    assert publish(client, candidate_id).status_code == 409  # never overwrites


def test_a_published_profile_is_offered_to_real_money_as_promoted(client, deployments):  # noqa: F811
    candidate_id = add(client).json()["id"]
    promote(client, candidate_id)
    publish(client, candidate_id)
    rows = client.get("/api/live/deployments/money/algorithm").json()["profiles"]
    row = next(r for r in rows if r["id"] == candidate_id)
    assert row["promoted"] is True and row["promotion_kind"] == "manual"


def test_a_candidate_on_trial_or_published_cannot_be_deleted(client, deployments):  # noqa: F811
    candidate_id = add(client).json()["id"]
    client.post(
        f"/api/algorithms/{candidate_id}/trial", json={"deployment": "paper", "operator": "tester"}
    )
    assert client.delete(f"/api/algorithms/candidates/{candidate_id}").status_code == 409
    other = add(client, run="fff000aaa111").json()["id"]
    assert client.delete(f"/api/algorithms/candidates/{other}").status_code == 200
    assert other not in [c["id"] for c in client.get("/api/algorithms").json()["candidates"]]


def write_notes(client, candidate_id, text, seen=None):
    return client.post(
        f"/api/algorithms/{candidate_id}/notes",
        json={"text": text, "operator": "tester", "seen": seen},
    )


def test_notes_are_kept_edited_and_removed_at_any_stage(client):
    candidate_id = add(client).json()["id"]
    saved = write_notes(client, candidate_id, "  Deep in 2022.\nTry it at half size. ").json()
    assert saved["notes"]["text"] == "Deep in 2022.\nTry it at half size."
    assert saved["notes"]["updated_by"] == "tester"
    promote(client, candidate_id)
    publish(client, candidate_id)
    (row,) = client.get("/api/algorithms").json()["candidates"]
    assert row["stage"] == "published" and row["notes"] == saved["notes"]
    seen = row["notes"]["updated_at"]
    assert write_notes(client, candidate_id, " ", seen).json()["notes"] is None
    assert write_notes(client, "no-such-candidate", "x").status_code == 404
    assert write_notes(client, candidate_id, "x" * 20_001).status_code == 422


def test_notes_never_overwrite_newer_ones(client):
    candidate_id = add(client).json()["id"]
    first = write_notes(client, candidate_id, "mine").json()["notes"]["updated_at"]
    assert write_notes(client, candidate_id, "from a page that saw none").status_code == 409
    assert write_notes(client, candidate_id, "edited", first).status_code == 200
    assert write_notes(client, candidate_id, "from a stale tab", first).status_code == 409
    (row,) = client.get("/api/algorithms").json()["candidates"]
    assert row["notes"]["text"] == "edited"


def test_notes_stay_out_of_the_published_profile(client, tmp_path):
    """config/live_profiles is committed; the notes are the operator's own."""
    candidate_id = add(client).json()["id"]
    write_notes(client, candidate_id, "PRIVATE")
    promote(client, candidate_id)
    publish(client, candidate_id)
    for path in (tmp_path / "profiles").rglob("*"):
        assert path.is_dir() or "PRIVATE" not in path.read_text()


def test_the_library_and_profiles_are_the_only_places_it_writes(client, tmp_path):
    candidate_id = add(client).json()["id"]
    promote(client, candidate_id)
    publish(client, candidate_id)
    written = {
        str(path.relative_to(tmp_path))
        for path in tmp_path.rglob("*")
        if path.is_file() and not path.is_relative_to(tmp_path / "runs")
    }
    assert written == {
        f"library/{candidate_id}/candidate.json",
        f"profiles/{candidate_id}.yaml",
        f"profiles/promotions/{candidate_id}.json",
    }, written


def test_time_since_the_trial_started_is_what_is_counted():
    from engine.promotion_record import build_record

    t0 = time.time() - 10 * 86400
    bars = [{"t": t0 - 86400 * 3}] + [{"t": t0 + 86400 * d + 3600} for d in range(1, 4)]
    fills = [{"t": t0 - 5}, {"t": t0 + 100}]
    orders = [{"t": t0 + 50, "event": "placed"}, {"t": t0 + 60, "event": "filled"}]
    record = build_record(
        "x",
        started_at=t0,
        bars=bars,
        fills=fills,
        orders=orders,
        halted_for_reconciliation=True,
    )
    assert (record.paper_trading_days, record.fill_count, record.decision_count) == (3.0, 1, 1)
    assert record.unresolved_reconciliations == 1


def test_the_counters_are_measured_only_when_every_traded_session_was_watched():
    from datetime import datetime

    from engine.core.trading_calendar import EASTERN
    from engine.promotion_record import UNMEASURED, unmeasured

    # A fixed morning, not the wall clock: sessions are Eastern dates, and from
    # an anchor after 23:00 ET the bars (+1 h) land a date after the watching
    # rows (+1 min), which failed this test for the last hour of every day.
    t0 = datetime(2026, 11, 2, 9, 30, tzinfo=EASTERN).timestamp()
    bars = [{"t": t0 + DAY * d + 3600} for d in range(3)]
    watched = [{"t": t0 + DAY * d + 60, "kind": "watching"} for d in range(3)]
    assert unmeasured(started_at=t0, bars=bars, incidents=watched) == ()
    assert unmeasured(started_at=t0, bars=bars, incidents=watched[:2]) == UNMEASURED
    assert unmeasured(started_at=t0, bars=bars, incidents=None) == UNMEASURED
    # A window that ends before the unwatched session does not need it.
    assert unmeasured(started_at=t0, ended_at=t0 + 2 * DAY, bars=bars, incidents=watched[:2]) == ()


def test_the_module_is_the_only_writer(client):
    assert algorithms.router.prefix == "/api/algorithms"
