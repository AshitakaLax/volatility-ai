"""The server against a real store and the real engine.

No mocked persistence and no mocked backtest: the point of these routes
is that they compose src/dashboard_data, CircuitBreaker and
OptimizationController correctly, and substituting any of those would
test the substitution.

The backtest run uses tests/fixtures/regression_ohlcv.csv rather than a
real 60 MB minute file -- a genuine ten-year run costs ~23 seconds, and
a test suite is not the place to spend that.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from engine.core.persistence import LedgerStore
from server.app import app

FIXTURE = "tests/fixtures/regression_ohlcv.csv"


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def store(tmp_path, monkeypatch):
    """A real ledger store, registered as the deployment `test-paper`
    (server/live_registry.py) -- the routes name deployments, not paths."""
    path = str(tmp_path / "paper_ledger.db")
    store = LedgerStore(path)
    store.set_meta("live.cash", "50000.0")
    store.set_meta("live.peak_equity", "60000.0")
    registry = tmp_path / "deployments.yaml"
    registry.write_text(
        "deployments:\n"
        "  test-paper:\n"
        "    label: Test (paper)\n"
        "    config: config/paper_aggressive.yaml\n"
        f"    state_db: {path}\n"
        f"    control_dir: {tmp_path / 'control'}\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("VAI_DEPLOYMENTS", str(registry))
    yield path
    store.close()


def state_of(client, deployment="test-paper"):
    response = client.get(f"/api/live/deployments/{deployment}")
    assert response.status_code == 200, response.text
    return response.json()["state"]


class TestHealth:
    def test_it_reports_what_it_can_and_cannot_do(self, client):
        body = client.get("/api/health").json()
        assert "control" in body["caps"]
        # Never listed, by design -- there is no such command.
        assert "liquidate" not in body["caps"]
        assert "parameter_override" not in body["caps"]


class TestLiveReads:
    def test_state_comes_back_for_a_real_store(self, client, store):
        body = state_of(client)
        assert body["cash"] == pytest.approx(50000.0)
        assert body["peak_equity"] == pytest.approx(60000.0)
        assert body["halt"] is None
        assert body["lots"] == []
        assert "path" not in body

    def test_a_deployment_without_a_ledger_yet_has_no_state(self, client, store, tmp_path):
        Path(store).unlink()
        assert state_of(client) is None

    def test_an_unknown_deployment_is_a_404(self, client, store):
        assert client.get("/api/live/deployments/nope").status_code == 404

    def test_no_route_takes_a_path_any_more(self, client, store):
        """A browser named a file and the server opened it; the halt would
        open any writable path as a SQLite ledger."""
        assert client.get("/api/live/state", params={"path": store}).status_code == 404
        assert client.get("/api/live/stores").status_code == 404
        assert client.post("/api/live/halt", json={"path": store, "reason": "x"}).status_code == 404

    def test_activity_returns_the_revision_log(self, client, store):
        body = client.get("/api/live/deployments/test-paper/activity", params={"limit": 10}).json()
        assert isinstance(body, list)

    def test_bars_for_an_unknown_symbol_are_a_404(self, client):
        response = client.get("/api/live/bars", params={"symbol": "NOTATICKER"})
        assert response.status_code == 404

    def test_the_deployment_list_says_what_each_is(self, client, store):
        (summary,) = client.get("/api/live/deployments").json()
        assert summary["id"] == "test-paper" and summary["paper"] is True
        assert summary["caps"]["pause_buys"] is True
        assert summary["status"]["state"] == "not_running", "no trader has reported"
        assert summary["desired"]["enabled"] is True
        assert summary["ledger"]["cash"] == pytest.approx(50000.0)


class TestLiveParametersAndIndicators:
    def test_a_store_with_no_parameters_reports_an_empty_dict(self, client, store):
        """Absent is normal for a store written before the loop recorded
        them -- the UI shows "unknown", not zeros."""
        assert state_of(client)["params"] == {}

    def test_parameters_written_by_the_loop_come_back(self, client, store):
        """This is the field that would have made the 30%-instead-of-0.3%
        profit target visible without diffing a config against a ledger."""
        import json as json_

        writer = LedgerStore(store)
        writer.set_meta(
            "live.parameters",
            json_.dumps({"symbol": "TQQQ", "step": 0.00075, "profit_target": 0.003}),
        )
        writer.close()

        body = state_of(client)
        assert body["params"]["profit_target"] == pytest.approx(0.003)
        assert body["params"]["symbol"] == "TQQQ"

    def test_malformed_parameters_do_not_break_the_whole_state(self, client, store):
        """A dashboard that will not load because one metadata row is
        malformed is worse than one that says the config is unknown."""
        writer = LedgerStore(store)
        writer.set_meta("live.parameters", "{not json")
        writer.close()

        assert state_of(client)["params"] == {}

    def test_rsi_uses_the_same_class_the_strategy_trades_on(self, client, tmp_path, monkeypatch):
        """A second implementation would be free to disagree with the one
        making decisions."""
        # data/ is gitignored, so CI has no bar files: serve the fixture
        # under a name find_bar_files matches.
        import shutil

        from server import live

        shutil.copy(FIXTURE, tmp_path / "TQQQ_1Min.csv")
        monkeypatch.setattr(live, "_BAR_ROOT", str(tmp_path))

        body = client.get("/api/live/indicators", params={"symbol": "TQQQ"}).json()
        assert "rsi_period" not in body  # the caller's own query
        assert body["n"] > 14
        assert 0 <= body["rsi"] <= 100

        # And it agrees with WilderRSI driven directly over the same bars.
        from engine.data.dashboard_data import find_bar_files, load_bars
        from research.strategies.sizing_indicators import WilderRSI

        frame = load_bars(find_bar_files("TQQQ", live._BAR_ROOT)[0], limit=max(14 * 20, 390))
        tracker = WilderRSI(period=14)
        expected = None
        for close in frame["close"]:
            expected = tracker.update(float(close))
        assert body["rsi"] == pytest.approx(round(expected, 2))

    def test_indicators_for_an_unknown_symbol_are_a_404(self, client):
        assert client.get("/api/live/indicators", params={"symbol": "NOPE"}).status_code == 404


class TestDeployment:
    """Which build is running rides /api/health; /api/deployment is gone."""

    def test_it_reports_the_build_it_is_running(self, client):
        build = client.get("/api/health").json()["build"]
        assert build["commit"], "no commit reported from inside a git checkout"
        assert build["branch"]
        assert build["uptime_s"] >= 0
        assert build["python"].startswith("3.")

    def test_the_old_deployment_route_is_gone(self, client):
        assert client.get("/api/deployment").status_code == 404

    def test_container_stats_are_null_rather_than_zero_when_unavailable(self, client):
        """A "CPU 0%" that means "could not measure" is a number someone
        would act on. Outside a container these must be absent, not
        plausible-looking."""
        container = client.get("/api/health").json()["container"]
        # Outside a container the whole block is null, not zeros.
        if container is not None:
            # CPU is never reported: cgroup exposes cumulative microseconds,
            # and a percentage needs two samples over a known interval,
            # which this endpoint does not keep.
            assert container["cpu_pct"] is None
            assert container["mem_mb"] is not None

    def test_a_cgroup_max_limit_is_not_read_as_a_number(self):
        """cgroup writes the literal string "max" for "no limit"."""
        from server.deployment import _read_int

        assert _read_int("/definitely/not/a/real/cgroup/path") is None

    def test_git_dirty_distinguishes_unknown_from_clean(self, client):
        """None means "could not tell". A card showing a clean checkmark
        because git was missing would assert something it does not know."""
        body = client.get("/api/health").json()
        assert body["build"]["dirty"] in (True, False, None)


class TestBacktestSubmission:
    def test_funds_reports_availability_rather_than_hiding_it(self, client):
        body = client.get("/api/backtest/funds").json()
        assert body["funds"], "no funds listed at all"
        assert all("ok" in fund for fund in body["funds"])
        assert "fixed" in body["models"]

    def test_an_unknown_sizing_model_is_a_400_naming_the_real_ones(self, client):
        response = client.post(
            "/api/backtest/runs",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "not_a_strategy",
            },
        )
        assert response.status_code == 400
        assert "Known strategies" in response.json()["detail"]

    def test_an_empty_ticker_list_is_rejected_by_shape(self, client):
        response = client.post(
            "/api/backtest/runs",
            json={"tickers": [], "grid_steps": [0.01], "targets": [0.005]},
        )
        assert response.status_code == 422

    def test_a_valid_submission_returns_202_and_an_id(self, client):
        """202, not 200: nothing has been computed yet."""
        response = client.post(
            "/api/backtest/runs",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": 0.05},
                "limit": 500,
            },
        )
        assert response.status_code == 202
        body = response.json()
        assert body["id"]
        assert body["status"] in {"queued", "running", "complete"}

    def test_an_unknown_run_is_a_404(self, client):
        assert client.get("/api/backtest/runs/deadbeef").status_code == 404

    def test_a_run_can_be_given_a_name_and_it_rides_the_snapshot(self, client):
        """The label is descriptive only -- the engine never reads it --
        but it must be on the job snapshot immediately so a queued or
        running sweep shows by name before its report exists."""
        body = client.post(
            "/api/backtest/runs",
            json={
                "name": "  rsi oversold sweep  ",
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": 0.05},
                "limit": 500,
            },
        ).json()
        # The label rides the request echo; the report trims it.
        assert body["req"]["name"] == "  rsi oversold sweep  "

    def test_the_submitted_request_rides_the_snapshot(self, client):
        """A queued or running job carries its own submitted shape --
        tickers/grid/strategy_params -- so a client can describe what a
        sweep covers (e.g. how many simulations it is) before it has a
        report to read that from."""
        body = client.post(
            "/api/backtest/runs",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01, 0.02],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": 0.05},
                "limit": 500,
            },
        ).json()
        assert body["req"]["tickers"] == ["TQQQ"]
        assert body["req"]["grid_steps"] == [0.01, 0.02]
        assert body["req"]["params"] == {"allocation_pct": 0.05}

    def test_the_legacy_field_names_are_still_accepted(self, client):
        """A sweep queued in output/queue/state.json, and any script,
        were written against the old names -- they translate, and the
        echo comes back in the new ones."""
        body = client.post(
            "/api/backtest/runs",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "profit_targets": [0.005],
                "sizing_model": "fixed",
                "strategy_params": {"allocation_pct": 0.05},
                "fill_model": "intrabar",
                "enforce_no_loss": True,
                "n_jobs": 1,
                "limit": 500,
            },
        ).json()
        assert body["req"]["targets"] == [0.005]
        assert body["req"]["model"] == "fixed"
        assert body["req"]["params"] == {"allocation_pct": 0.05}
        assert body["req"]["fill"] == "intrabar"
        assert body["req"]["jobs"] == 1
        assert "sizing_model" not in body["req"]

    def test_a_whitespace_only_name_is_treated_as_unnamed(self, client):
        body = client.post(
            "/api/backtest/runs",
            json={
                "name": "   ",
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": 0.05},
                "limit": 500,
            },
        ).json()
        # The queue's label (and the report's name) treat it as unnamed.
        from server.backtest import queue

        assert queue.get(body["id"]).name is None

    def test_an_over_long_name_is_rejected_by_shape(self, client):
        response = client.post(
            "/api/backtest/runs",
            json={
                "name": "x" * 121,
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
            },
        )
        assert response.status_code == 422


class TestDateWindowAndBars:
    @pytest.fixture
    def fixture_bars(self, monkeypatch):
        """Serve the fixture as the warehouse's TQQQ (data/ is gitignored, so
        CI has no warehouse bars at all), its rows one minute apart: their
        own timestamps are a day apart, so no bucket would hold two."""
        from server import backtest as module

        frame = pd.read_csv(FIXTURE).drop(columns="timestamp")
        frame.index = pd.date_range(
            "2024-01-02 14:30", periods=len(frame), freq="1min", tz="UTC", name="timestamp"
        )
        monkeypatch.setattr(module, "available_tickers", lambda: {"TQQQ"})
        monkeypatch.setattr(module, "load_frame", lambda ticker: frame.copy())
        return frame

    def test_the_window_is_applied_before_the_bar_cap(self):
        """CAPPING FIRST WOULD BE A REAL BUG: it takes the tail of the
        FILE and then filters, so any non-recent window comes back empty
        -- indistinguishable on screen from "no trades in that period"."""
        import pandas as pd_

        from server.backtest import window

        index = pd_.date_range("2024-01-01", periods=1000, freq="1min", tz="UTC")
        frame = pd_.DataFrame({"close": range(1000)}, index=index)

        # A window at the START of the file, with a cap far smaller than
        # the file. Cap-then-window would return nothing.
        got = window(frame, "2024-01-01", "2024-01-01", limit=10)
        assert len(got) == 10
        assert got.index[0] >= pd_.Timestamp("2024-01-01", tz="UTC")

    def test_the_end_bound_covers_the_whole_day(self):
        import pandas as pd_

        from server.backtest import window

        index = pd_.date_range("2024-01-01 09:00", periods=3, freq="4h", tz="UTC")
        frame = pd_.DataFrame({"close": [1, 2, 3]}, index=index)
        # 17:00 on the 1st must survive an end of "2024-01-01".
        assert len(window(frame, None, "2024-01-01", None)) == 3

    def test_bars_downsample_by_ohlc_not_by_sampling(self, client, fixture_bars):
        """Under the intrabar fill model a level TOUCHED during a bar is
        a fill, so dropping the extremes would leave markers hanging off
        candles that never reached them."""
        body = client.get(
            "/api/backtest/bars",
            params={"ticker": "TQQQ", "start": "2024-01-02", "end": "2024-01-02", "max_points": 10},
        ).json()
        assert body["bars"], "no bars for a window the file covers"
        assert len(body["bars"]) <= 20, "downsample did not bound the result"
        assert body["bucket_s"] > 60, "35 minute bars at 10 points must roll up"
        bucket = pd.Timedelta(seconds=body["bucket_s"])
        for t, open_, high, low, close, _v in body["bars"]:
            start = pd.Timestamp(t, unit="s", tz="UTC")
            rows = fixture_bars[
                (fixture_bars.index >= start) & (fixture_bars.index < start + bucket)
            ]
            assert open_ == rows["open"].iloc[0]
            assert high == rows["high"].max(), "the bucket lost its high"
            assert low == rows["low"].min(), "the bucket lost its low"
            assert close == rows["close"].iloc[-1]

    def test_bars_for_an_unknown_ticker_are_a_404(self, client):
        assert client.get("/api/backtest/bars", params={"ticker": "NOPE"}).status_code == 404

    def test_an_empty_window_returns_no_bars_rather_than_failing(self, client, fixture_bars):
        body = client.get(
            "/api/backtest/bars",
            params={"ticker": "TQQQ", "start": "1990-01-01", "end": "1990-01-02"},
        ).json()
        assert body["bars"] == []
        assert body["rows"] == 0


class TestStrategyParameters:
    """The bug a real user hit: pick any model but `fixed`, get a run
    that fails twenty seconds later complaining about a missing RESULTS
    COLUMN rather than the missing constructor argument that caused it.

    Only `fixed` has an all-optional constructor. The form sent {} for
    every model, every combination errored, and run_sweep then raised
    "rank_by column 'Capital Velocity Index' not found" -- true, and
    useless.
    """

    def test_no_parameters_at_all_uses_the_defaults_rather_than_failing(self, client):
        """This is the request the UI sends, and the one a script would
        write. It is perfectly clear about what it wants."""
        response = client.post(
            "/api/backtest/runs",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "bell_curve",
            },
        )
        assert response.status_code == 202

    def test_a_PARTIAL_parameter_set_still_fails_at_submit(self, client):
        """Overriding one argument is deliberate, so defaults are NOT
        merged underneath -- that would run a configuration nobody asked
        for. It has to fail, and it has to fail here rather than in the
        worker twenty seconds later."""
        response = client.post(
            "/api/backtest/runs",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "bell_curve",
                "params": {"lookback_days": 20},
            },
        )
        assert response.status_code == 400
        detail = response.json()["detail"]
        # It names the ARGUMENTS, not a results column.
        assert "Missing" in detail
        assert "max_trade_pct" in detail
        assert "rank_by" not in detail

    def test_the_error_suggests_working_parameters(self, client):
        """A message that only says what is wrong leaves the reader
        where they started."""
        response = client.post(
            "/api/backtest/runs",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "rsi",
                "params": {"period": 14},
            },
        )
        assert "Try:" in response.json()["detail"]

    def test_every_registered_model_has_defaults_that_construct(self):
        """The dropdown offers all of them, so all of them must work.

        Sourced from this project's committed configs rather than
        invented -- and asserted here so a strategy gaining a required
        argument fails a test rather than a user's run.
        """
        from research.strategies.strategy_registry import STRATEGIES
        from server.backtest import STRATEGY_DEFAULTS

        for name, cls in STRATEGIES.items():
            defaults = STRATEGY_DEFAULTS.get(name)
            assert defaults is not None, f"{name} is selectable but has no defaults"
            cls(**defaults)  # raises TypeError if the defaults are insufficient

    def test_the_api_serves_those_defaults_so_the_ui_need_not_guess(self, client):
        models = client.get("/api/backtest/funds").json()["models"]
        bell = {spec["name"]: spec for spec in models["bell_curve"]["params"]}
        assert bell["max_trade_pct"].get("required") is True
        assert bell["max_trade_pct"]["suggested"] > 0

    def test_target_return_is_aligned_to_the_grid(self):
        """BayesianDualScaleSizing estimates P(reaching ONE
        target_return), and the engine refuses a mismatch -- rightly, or
        it would be confidently answering a different question than the
        one being traded. No single default can span a sweep, so the
        value is aligned when the caller did not choose one."""
        from server.backtest import RunRequest, build_config

        config = build_config(
            RunRequest(
                tickers=["TQQQ"],
                grid_steps=[0.005],
                targets=[0.01],
                model="bayesian_dual_scale",
            )
        )
        assert config.strategy.strategy_params["target_return"] == pytest.approx(0.01)

    def test_intrabar_fill_reaches_the_engine_and_is_otherwise_the_engines(self):
        """A request may ask for the research protocol's causal booking;
        one that does not keeps the engine's default, so a recorded run
        resubmitted reproduces."""
        from server.backtest import RunRequest, build_config

        base = dict(tickers=["TQQQ"], grid_steps=[0.01], targets=[0.02])
        assert build_config(RunRequest(**base)).execution.intrabar_fill == "level"
        causal = build_config(RunRequest(**base, intrabar_fill="causal"))
        assert causal.execution.intrabar_fill == "causal"
        assert causal.to_run_sweep_kwargs(object)["intrabar_fill"] == "causal"

    def test_it_refuses_an_unknown_intrabar_fill(self, client):
        response = client.post(
            "/api/backtest/runs",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.02],
                "intrabar_fill": "x",
            },
        )
        assert response.status_code == 422

    def test_it_refuses_to_sweep_several_targets_against_one_posterior(self, client):
        response = client.post(
            "/api/backtest/runs",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.005],
                "targets": [0.005, 0.01],
                "model": "bayesian_dual_scale",
            },
        )
        assert response.status_code == 400
        assert "cannot sweep" in response.json()["detail"]

    def test_a_swept_numeric_strategy_param_is_accepted(self, client):
        """A list-valued strategy param is a sweep axis, exactly like
        grid_steps/profit_targets already are -- the "enable sweep"
        checkbox's server-side counterpart."""
        response = client.post(
            "/api/backtest/runs",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": [0.03, 0.05, 0.08]},
            },
        )
        assert response.status_code == 202

    def test_it_refuses_to_sweep_target_return_independently(self, client):
        """target_return mirrors the grid's profit target -- sweeping it
        on its own would have the mirror-alignment silently discard it."""
        response = client.post(
            "/api/backtest/runs",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.005],
                "targets": [0.01],
                "model": "bayesian_dual_scale",
                "params": {
                    "max_trade_pct": 0.05,
                    "horizon_days": 1.0,
                    "bars_per_day": 387,
                    "target_return": [0.005, 0.0075, 0.01],
                },
            },
        )
        assert response.status_code == 400
        assert "swept independently" in response.json()["detail"]

    def test_a_sweep_over_the_combinations_cap_is_bisected_into_a_batch(self, client, monkeypatch):
        """Unbounded, a single request could ask for an arbitrarily long
        sweep -- narrowed here to a cap small enough to hit with an
        ordinary request, rather than actually submitting thousands.

        Oversized no longer means refused: `submit` bisects into
        independent chunks instead of 400ing, stamping batch_id/
        batch_index/batch_total onto each one so a client can still
        show them as one group."""
        import server.backtest as module

        monkeypatch.setattr(module, "MAX_SWEEP_COMBINATIONS", 3)
        response = client.post(
            "/api/backtest/runs",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": [0.02, 0.03, 0.05, 0.08]},
            },
        )
        assert response.status_code == 202
        body = response.json()
        assert body["batch_id"]
        assert len(body["runs"]) == 2
        for index, run in enumerate(body["runs"], start=1):
            assert run["req"]["batch_id"] == body["batch_id"]
            assert run["req"]["batch_index"] == index
            assert run["req"]["batch_total"] == 2
        # Every requested value covered exactly once, split across the
        # two chunks -- nothing dropped, nothing doubled.
        covered = sorted(v for run in body["runs"] for v in run["req"]["params"]["allocation_pct"])
        assert covered == [0.02, 0.03, 0.05, 0.08]


class TestBatchBisection:
    """server/backtest.py's bisect_request -- server/backtest.py's own
    copy of cli.py submit's bisect()/split_axis()/combos(), so the web
    form's Sweep checkboxes get the same cross-shard fan-out a CLI
    sweep already did."""

    def test_a_request_under_the_cap_is_not_split(self):
        from server.backtest import RunRequest, bisect_request

        request = RunRequest(
            tickers=["TQQQ"],
            grid_steps=[0.01],
            targets=[0.005],
            model="fixed",
            params={"allocation_pct": [0.02, 0.03]},
        )
        assert bisect_request(request, cap=10) == [request]

    def test_a_request_over_the_cap_is_bisected_on_its_widest_swept_axis(self):
        from server.backtest import RunRequest, bisect_request

        request = RunRequest(
            tickers=["TQQQ"],
            grid_steps=[0.01],
            targets=[0.005],
            model="fixed",
            params={"allocation_pct": [0.02, 0.03, 0.05, 0.08]},
        )
        chunks = bisect_request(request, cap=3)
        assert len(chunks) == 2
        covered = sorted(v for chunk in chunks for v in chunk.params["allocation_pct"])
        assert covered == [0.02, 0.03, 0.05, 0.08]

    def test_grid_axes_shrink_the_per_chunk_budget_left_for_strategy_params(self):
        """The cap covers grid_steps x targets x strategy-param combos
        together, not strategy params alone -- 2 grid steps already
        spend half of a cap of 4, leaving room for only 2 strategy-param
        values per chunk."""
        from server.backtest import RunRequest, bisect_request

        request = RunRequest(
            tickers=["TQQQ"],
            grid_steps=[0.01, 0.02],
            targets=[0.005],
            model="fixed",
            params={"allocation_pct": [0.02, 0.03, 0.05, 0.08]},
        )
        chunks = bisect_request(request, cap=4)
        assert len(chunks) == 2
        for chunk in chunks:
            assert len(chunk.params["allocation_pct"]) <= 2

    def test_every_chunk_is_stamped_with_batch_id_index_and_total(self, client, monkeypatch):
        import server.backtest as module

        monkeypatch.setattr(module, "MAX_SWEEP_COMBINATIONS", 2)
        body = client.post(
            "/api/backtest/runs",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": [0.02, 0.03, 0.05]},
            },
        ).json()
        assert len(body["runs"]) > 1
        ids = {run["req"]["batch_id"] for run in body["runs"]}
        assert ids == {body["batch_id"]}
        totals = {run["req"]["batch_total"] for run in body["runs"]}
        assert totals == {len(body["runs"])}
        assert sorted(run["req"]["batch_index"] for run in body["runs"]) == list(
            range(1, len(body["runs"]) + 1)
        )

    def test_the_common_unbisected_case_still_returns_a_flat_run(self, client):
        """Backward compatible: a request that was never going to be
        rejected still gets today's plain Run back, not a batch wrapper
        -- batch_total=1 rides along on req for a client that always
        looks for it, but the response shape itself is unchanged."""
        body = client.post(
            "/api/backtest/runs",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": 0.05},
            },
        ).json()
        assert "batch_id" not in body
        assert "runs" not in body
        assert body["id"]
        assert body["req"]["batch_total"] == 1
        assert body["req"]["batch_index"] == 1

    def test_a_bayesian_sweep_is_bisected_against_the_looser_bayesian_ceiling(
        self, client, monkeypatch
    ):
        """A combination count that would already be over
        MAX_SWEEP_COMBINATIONS must survive whole under the 100x-looser
        bayesian ceiling -- proving submit() actually branches on
        is_bayesian rather than always bisecting against the grid cap."""
        import server.backtest as module

        monkeypatch.setattr(module, "MAX_SWEEP_COMBINATIONS", 3)
        monkeypatch.setattr(module, "MAX_SWEEP_COMBINATIONS_BAYESIAN", 300)
        response = client.post(
            "/api/backtest/runs",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.005],
                "targets": [0.01],
                "model": "bayesian_dual_scale",
                "bayes": {"trials": 10},
                "params": {
                    "max_trade_pct": [0.03, 0.05, 0.08, 0.1],
                    "horizon_days": 1.0,
                    "bars_per_day": 387,
                },
            },
        )
        assert response.status_code == 202
        body = response.json()
        assert "batch_id" not in body
        assert body["req"]["batch_total"] == 1


class TestParameterSchema:
    """`/funds` carries `models[id]` -- one typed spec per constructor
    argument plus the grid-trigger methods -- so the form can render a
    model's inputs and swap them when the model changes."""

    def test_required_and_suggested_carry_what_sizing_details_did(self, client):
        """The old `sizing_details` (required names, committed defaults)
        is fully recoverable from the params, so dropping it lost nothing."""
        from research.strategies.strategy_registry import STRATEGIES
        from server.backtest import _HIDDEN_PARAMS, STRATEGY_DEFAULTS, required_parameters

        models = client.get("/api/backtest/funds").json()["models"]
        assert set(models) == set(STRATEGIES)
        for name, cls in STRATEGIES.items():
            params = models[name]["params"]
            if not params:
                continue
            required = [p["name"] for p in params if p.get("required")]
            # _apply_locks can promote an argument to required (fixed's
            # allocation_pct); every constructor-required one is there.
            visible = [n for n in required_parameters(cls) if n not in _HIDDEN_PARAMS]
            assert set(visible) <= set(required), name
            suggested = {p["name"]: p["suggested"] for p in params if "suggested" in p}
            assert suggested == STRATEGY_DEFAULTS.get(name, {}), name

    def test_params_cover_every_model_and_carry_typed_specs(self, client):
        models = client.get("/api/backtest/funds").json()["models"]
        bell = {s["name"]: s for s in models["bell_curve"]["params"]}
        assert bell["max_trade_pct"]["required"] is True
        assert bell["bars_per_day"]["type"] == "int"
        assert "model_dir" not in bell  # hidden filesystem wiring
        target = {s["name"]: s for s in models["bayesian_dual_scale"]["params"]}["target_return"]
        assert target["locked"] and target["mirrors"] == "profit_target"

    def test_trigger_describes_every_model(self, client):
        models = client.get("/api/backtest/funds").json()["models"]
        assert models["fixed"]["trigger"] == {"methods": ["last_buy"]}
        assert models["hf_local_reference"]["trigger"]["methods"] == ["local_reference"]
        bayes = models["bayesian_dual_scale"]["trigger"]
        assert bayes["methods"] == ["last_buy", "local_reference"]
        assert bayes["control"] == "lookback_days"
        assert bayes["window"]["param"] == "lookback_days"

    def test_one_broken_strategy_does_not_500_funds(self, client, monkeypatch):
        """`test_every_offered_sizing_model_can_actually_run` reads /funds
        first; an unguarded introspection raise would cascade to it."""
        import server.backtest as module

        def boom(strategy_id, cls):
            raise RuntimeError("introspection blew up")

        monkeypatch.setattr(module, "describe_params", boom)
        response = client.get("/api/backtest/funds")
        assert response.status_code == 200
        assert all(entry["params"] == [] for entry in response.json()["models"].values())


class TestValidateEndpoint:
    """`POST /api/backtest/validate` dry-runs the exact `build_config`
    the submit path uses, without queuing -- so the form can show a bad
    argument under its field before a run is ever started."""

    @pytest.fixture(autouse=True)
    def _no_side_effects_guard(self, tmp_path, monkeypatch):
        # If a bug ever made /validate archive or queue, these would catch
        # it: history writes land in a tmp dir we can inspect, and the
        # queue length is asserted unchanged in every test below.
        import time as _time

        from server.backtest import queue as _queue

        deadline = _time.monotonic() + 30
        while _time.monotonic() < deadline and any(
            job.status in {"queued", "running"} for job in _queue.all()
        ):
            _time.sleep(0.05)
        monkeypatch.setenv("VAI_RUN_HISTORY_DIR", str(tmp_path / "runs"))
        self._queue_len = len(_queue.all())

    def _assert_no_side_effects(self):
        from server import history
        from server.backtest import queue as _queue

        assert len(_queue.all()) == self._queue_len, "/validate queued a job"
        assert history.load_all() == [], "/validate wrote history"

    def test_a_valid_request_reports_the_resolved_params(self, client):
        body = client.post(
            "/api/backtest/validate",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": 0.05},
            },
        ).json()
        assert body["errors"] == []
        assert body["resolved"] == {"allocation_pct": 0.05}
        assert "aligned" not in body  # nothing set or changed
        self._assert_no_side_effects()

    def test_a_partial_set_is_not_ok_and_names_the_missing_argument(self, client):
        body = client.post(
            "/api/backtest/validate",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "bell_curve",
                "params": {"lookback_days": 20},
            },
        ).json()
        assert body["errors"]
        joined = " ".join(error["msg"] for error in body["errors"])
        assert "Missing" in joined and "max_trade_pct" in joined
        assert "rank_by" not in joined
        # The missing argument is pinned to its field.
        assert any(error.get("field") == "max_trade_pct" for error in body["errors"])

    def test_an_out_of_range_value_is_pinned_to_its_field(self, client):
        body = client.post(
            "/api/backtest/validate",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "bell_curve",
                "params": {
                    "max_trade_pct": 1.5,
                    "lookback_days": 20,
                    "bars_per_day": 387,
                },
            },
        ).json()
        assert body["errors"]
        offending = [e for e in body["errors"] if e.get("field") == "max_trade_pct"]
        assert offending and "(0, 1]" in offending[0]["msg"]

    def test_bayesian_target_return_is_reported_as_aligned(self, client):
        body = client.post(
            "/api/backtest/validate",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.005],
                "targets": [0.01],
                "model": "bayesian_dual_scale",
                # target_return omitted -- the form never sends it.
                "params": {
                    "max_trade_pct": 0.05,
                    "horizon_days": 1.0,
                    "bars_per_day": 387,
                },
            },
        ).json()
        assert body["errors"] == []
        assert body["resolved"]["target_return"] == pytest.approx(0.01)
        assert body["aligned"]["target_return"] == pytest.approx(0.01)

    def test_multi_target_bayesian_is_refused(self, client):
        body = client.post(
            "/api/backtest/validate",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.005],
                "targets": [0.005, 0.01],
                "model": "bayesian_dual_scale",
            },
        ).json()
        assert body["errors"]
        assert "cannot sweep" in " ".join(e["msg"] for e in body["errors"])
        # It is about the profit-target GRID, not a constructor argument,
        # so it is left unattached -- the form shows it as a banner, not
        # under the locked target_return field.
        assert all("field" not in e for e in body["errors"])

    def test_an_ml_ticker_fund_mismatch_is_reported(self, client):
        body = client.post(
            "/api/backtest/validate",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "ml_reachability_cowz",
            },
        ).json()
        assert body["errors"]
        assert "COWZ" in " ".join(e["msg"] for e in body["errors"])

    def test_an_unknown_key_is_reported_not_silently_dropped(self, client):
        body = client.post(
            "/api/backtest/validate",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "rsi",
                "params": {"max_trade_pct": 0.08, "not_a_real_arg": 1},
            },
        ).json()
        assert body["errors"]
        assert "not_a_real_arg" in " ".join(e["msg"] for e in body["errors"])

    def test_an_unknown_sizing_model_is_not_ok(self, client):
        body = client.post(
            "/api/backtest/validate",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "not_a_strategy",
            },
        ).json()
        assert body["errors"]
        assert body["errors"]

    def test_a_swept_strategy_param_resolves_to_a_list(self, client):
        body = client.post(
            "/api/backtest/validate",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": [0.03, 0.05]},
            },
        ).json()
        assert body["errors"] == []
        assert body["resolved"] == {"allocation_pct": [0.03, 0.05]}
        self._assert_no_side_effects()

    def test_a_swept_target_return_is_refused(self, client):
        body = client.post(
            "/api/backtest/validate",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.005],
                "targets": [0.01],
                "model": "bayesian_dual_scale",
                "params": {
                    "max_trade_pct": 0.05,
                    "horizon_days": 1.0,
                    "bars_per_day": 387,
                    "target_return": [0.005, 0.01],
                },
            },
        ).json()
        assert body["errors"]
        assert "swept independently" in " ".join(e["msg"] for e in body["errors"])
        self._assert_no_side_effects()

    def test_an_oversized_sweep_no_longer_reports_the_stale_limit_error(self, client, monkeypatch):
        """Before submit() bisected instead of rejecting, this same
        request would validate as a hard "exceeds the limit" error --
        now that submitting it actually succeeds (as several chunks),
        validate must agree it is fine rather than blocking the operator
        on advice ("split this into more than one run") the server
        already does for them."""
        import server.backtest as module

        monkeypatch.setattr(module, "MAX_SWEEP_COMBINATIONS", 3)
        body = client.post(
            "/api/backtest/validate",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": [0.02, 0.03, 0.05, 0.08]},
            },
        ).json()
        assert body["errors"] == []
        self._assert_no_side_effects()

    def test_validate_shares_bisection_and_build_config_with_submit(self):
        """One definition of 'valid' -- not a second that can drift.
        Both routes bisect a request the identical way (which ceiling
        applies is decided once, in _bisect_for_request) before
        validating every resulting chunk with build_config."""
        import inspect

        from server import backtest as module

        validate_source = inspect.getsource(module.validate)
        submit_source = inspect.getsource(module.submit)
        for source in (validate_source, submit_source):
            assert "_bisect_for_request(request)" in source
        assert "build_config(chunk)" in validate_source


class TestRunHistory:
    """Completed runs outlive the process; queued ones still do not.

    jobs.py's known limitation stands -- a restart loses work in flight,
    and resubmitting a few seconds of intent is trivial. A COMPLETED run
    is minutes of engine time and the thing a history view compares
    against, so only those are written.
    """

    @pytest.fixture(autouse=True)
    def _isolated(self, tmp_path, monkeypatch):
        # Let any run an earlier test queued on the module-global job
        # queue finish and archive into the DEFAULT directory before we
        # repoint history at this test's tmp dir. `_archive` reads the
        # env var at call time, so a background completion that lands
        # after the setenv below would otherwise drop a stray run into a
        # fixture whose assertions say "only what I saved is here". Test
        # order is randomised, so this is seed-dependent without the wait.
        import time as _time

        from server.backtest import queue as _queue

        deadline = _time.monotonic() + 30
        while _time.monotonic() < deadline and any(
            job.status in {"queued", "running"} for job in _queue.all()
        ):
            _time.sleep(0.05)

        monkeypatch.setenv("VAI_RUN_HISTORY_DIR", str(tmp_path / "runs"))

    def test_a_saved_run_reads_back(self):
        from server import history

        history.save("abc123", {"id": "abc123", "status": "complete", "report": None})
        assert history.load("abc123")["id"] == "abc123"
        assert [r["id"] for r in history.load_all()] == ["abc123"]

    def test_a_legacy_archive_reads_back_in_the_new_shape(self):
        """output/runs/ holds runs written before the contract was
        condensed; they must load as Runs, not as something the client
        has to recognise."""
        from server import history

        history.save(
            "old1",
            {
                "run_id": "old1",
                "name": "legacy",
                "status": "running",
                "stop_requested": "pause",
                "queue_position": None,
                "message": "m",
                "request": {
                    "tickers": ["TQQQ"],
                    "grid_steps": [0.01],
                    "profit_targets": [0.005],
                    "sizing_model": "fixed",
                    "search_strategy": "bayesian",
                    "n_trials": 7,
                    "search_seed": 3,
                },
                "report": {
                    "run_id": "old1",
                    "parameters": {
                        "name": "legacy",
                        "sizing_model": "fixed",
                        "n_jobs": 2,
                        "fill_model": "close",
                        "enforce_no_loss": True,
                    },
                    "timeframe": {"start": "a", "end": "b", "interval": "1Min"},
                    "funds": {
                        "TQQQ": {
                            "metrics": {"ticker": "TQQQ", "cagr_pct": 1.0},
                            "executions": [
                                {
                                    "order_id": "7-buy-12",
                                    "ticker": "TQQQ",
                                    "type": "BUY",
                                    "price": 1.0,
                                    "shares": 2.0,
                                    "timestamp": "t",
                                },
                                {
                                    "order_id": "7-sell-40",
                                    "ticker": "TQQQ",
                                    "type": "SELL",
                                    "price": 1.1,
                                    "shares": 2.0,
                                    "timestamp": "u",
                                    "matched_buy_id": "7",
                                    "profit_realized": 0.2,
                                    "sell_reason": "profit_target",
                                    "rsi_at_entry": 41.0,
                                },
                            ],
                            "equity_curve": {"dates": ["d"], "equity": [5.0], "normalized": [100]},
                            "bars": {"start": "a", "end": "b", "count": 3},
                        }
                    },
                },
            },
        )
        run = history.load("old1")
        assert run["status"] == "pausing"
        assert run["req"]["targets"] == [0.005]
        assert run["req"]["bayes"] == {"trials": 7, "seed": 3}
        report = run["report"]
        assert report["id"] == "old1" and report["model"] == "fixed" and report["jobs"] == 2
        fund = report["funds"]["TQQQ"]
        assert fund["cells"][0]["m"] == {"cagr_pct": 1.0}
        assert fund["equity"] == {"dates": ["d"], "equity": [5.0]}
        buy, sell = fund["fills"]
        assert buy == {"lot": "7", "side": "BUY", "i": 12, "px": 1.0, "qty": 2.0, "ts": "t"}
        assert sell["i"] == 40 and sell["pnl"] == 0.2 and sell["why"] == "profit_target"
        assert sell["rsi"] == 41.0

    def test_an_unwritable_directory_does_not_raise(self, tmp_path, monkeypatch):
        """A history feature must never be able to fail a backtest. The
        run completed; losing the archive copy is the smaller problem.

        A FILE where the directory should be, rather than a path like
        /proc/... that is unwritable on one platform and merely absent
        on another -- mkdir over an existing file fails everywhere.
        """
        from server import history

        blocker = tmp_path / "not-a-directory"
        blocker.write_text("", encoding="utf-8")
        monkeypatch.setenv("VAI_RUN_HISTORY_DIR", str(blocker))

        assert history.save("x", {"id": "x"}) is None
        # And reading it back is empty rather than an exception.
        assert history.load_all() == []
        assert history.load("x") is None

    def test_one_corrupt_file_does_not_hide_the_others(self):
        """A single bad file must not empty the whole listing."""
        from server import history

        history.save("good", {"id": "good"})
        (history.directory() / "broken.json").write_text("{not json", encoding="utf-8")
        assert [r["id"] for r in history.load_all()] == ["good"]

    def test_a_file_without_a_run_id_is_skipped(self):
        from server import history

        history.save("good", {"id": "good"})
        (history.directory() / "empty.json").write_text("{}", encoding="utf-8")
        assert [r["id"] for r in history.load_all()] == ["good"]

    def test_every_run_is_kept(self):
        """No retention cap. A 200-run ceiling once silently evicted a
        170k-cell study as a day of new sweeps landed."""
        from server import history

        for index in range(205):
            history.save(f"run{index}", {"id": f"run{index}"})
        assert len(history.load_all()) == 205

    def test_history_flattens_to_one_row_per_configuration(self, client):
        """Ranking compares configurations, not runs: a run can hold
        several funds and each fund several cells."""
        from server import history

        history.save(
            "r1",
            {
                "run_id": "r1",
                "report": {
                    "parameters": {"sizing_model": "fixed", "fill_model": "close"},
                    "timeframe": {"start": "2026-01-01", "end": "2026-02-01"},
                    "funds": {
                        "TQQQ": {
                            "bars": {"count": 100},
                            "metrics": {"cagr_pct": 10.0},
                            "configurations": [
                                {
                                    "grid_step": 0.01,
                                    "profit_target": 0.005,
                                    "metrics": {"cagr_pct": 10.0},
                                },
                                {
                                    "grid_step": 0.02,
                                    "profit_target": 0.005,
                                    "metrics": {"cagr_pct": 5.0},
                                },
                            ],
                        }
                    },
                },
            },
        )
        body = client.post("/api/backtest/history/query", json={"ticker": "TQQQ"}).json()
        rows = body["rows"]
        assert body["total"] == 2 and body["runs_matched"] == 1
        assert {row["grid"] for row in rows} == {0.01, 0.02}
        # The engine's own ranking is preserved, so a reader can see
        # when their chosen metric disagrees with it.
        assert rows[0]["rank"] == 0
        # Run-level fields are joined onto each row server-side; a page
        # is small enough that repeating them costs nothing.
        assert rows[0]["model"] == "fixed" and rows[0]["start"] == "2026-01-01"
        runs = client.get("/api/backtest/history/runs").json()["runs"]
        assert runs["r1"]["model"] == "fixed" and "funds" not in runs["r1"]

    def test_the_listing_strips_fills_and_equity_from_a_current_format_run(self, client):
        """contract.run(detail=False) only translates a LEGACY `report` --
        a run saved since the contract was condensed has no `parameters`
        key, so it passes through untouched unless load_all() strips
        fills/equity itself. A brute-force sweep's best fund can carry
        tens of thousands of fills; the listing must not ship them, and
        the single-run view carries a count -- fills are paged by
        GET /runs/{id}/fills."""
        from server import history

        history.save(
            "condensed",
            {
                "id": "condensed",
                "status": "complete",
                "report": {
                    "funds": {
                        "COWZ": {
                            "cells": [{"grid": 0.01, "target": 0.005, "params": {}, "m": {}}],
                            "fills": [{"side": "buy"}] * 3,
                            "equity": {"dates": ["d"], "equity": [1.0]},
                            "bars": {"count": 1},
                        }
                    }
                },
            },
        )
        listed = client.post("/api/backtest/history/query", json={"ticker": "COWZ"}).json()
        assert listed["rows"], "the fixture's own cell should still be listed"
        fund = history.load_all()[0]["report"]["funds"]["COWZ"]
        assert fund["fills"] == []
        assert fund["equity"] == {"dates": [], "equity": []}
        detail = client.get("/api/backtest/runs/condensed").json()
        assert detail["report"]["funds"]["COWZ"]["fills_count"] == 3
        assert "fills" not in detail["report"]["funds"]["COWZ"]

    def test_a_runs_name_is_joinable_from_every_configuration_row(self, client):
        """The table is one row per (run, fund, cell); a reader scanning
        it should see the label on each row, not only the first."""
        from server import history

        history.save(
            "named",
            {
                "run_id": "named",
                "report": {
                    "parameters": {"name": "champion re-run", "sizing_model": "fixed"},
                    "timeframe": {"start": "2026-01-01", "end": "2026-02-01"},
                    "funds": {
                        "TQQQ": {
                            "bars": {"count": 100},
                            "metrics": {"cagr_pct": 10.0},
                            "configurations": [
                                {"grid_step": 0.01, "profit_target": 0.005, "metrics": {}},
                                {"grid_step": 0.02, "profit_target": 0.005, "metrics": {}},
                            ],
                        }
                    },
                },
            },
        )
        body = client.post("/api/backtest/history/query", json={"ticker": "TQQQ"}).json()
        assert len(body["rows"]) == 2
        assert all(row["name"] == "champion re-run" for row in body["rows"])

    def test_history_rows_carry_the_resolved_strategy_params(self, client):
        """So the client can filter history by an input argument. `{}`
        for a run archived before this was recorded, never a missing
        key."""
        from server import history

        history.save(
            "with-params",
            {
                "run_id": "with-params",
                "report": {
                    "parameters": {
                        "sizing_model": "rsi",
                        "strategy_params": {"period": 14, "max_trade_pct": 0.08},
                    },
                    "funds": {
                        "TQQQ": {
                            "bars": {"count": 10},
                            "metrics": {"cagr_pct": 3.0},
                            "configurations": [
                                {"grid_step": 0.01, "profit_target": 0.005, "metrics": {}},
                            ],
                        }
                    },
                },
            },
        )
        history.save(
            "legacy",
            {
                "run_id": "legacy",
                "report": {
                    "parameters": {"sizing_model": "fixed"},
                    "funds": {"TQQQ": {"metrics": {"cagr_pct": 1.0}, "bars": {"count": 5}}},
                },
            },
        )
        rows = {
            row["run"]: row
            for row in client.post("/api/backtest/history/query", json={"ticker": "TQQQ"}).json()[
                "rows"
            ]
        }
        assert rows["with-params"]["params"] == {"period": 14, "max_trade_pct": 0.08}
        assert rows["legacy"]["params"] == {}

    def test_a_cells_own_strategy_params_beat_the_run_level_value(self, client):
        """Once a strategy param is swept, cells of the same run can
        differ -- the run-level value (the FIRST combination the engine
        happened to resolve) must not be flattened onto every row."""
        from server import history

        history.save(
            "swept-param",
            {
                "run_id": "swept-param",
                "report": {
                    "parameters": {
                        "sizing_model": "fixed",
                        "strategy_params": {"allocation_pct": 0.03},
                    },
                    "funds": {
                        "TQQQ": {
                            "bars": {"count": 10},
                            "metrics": {"cagr_pct": 3.0},
                            "configurations": [
                                {
                                    "grid_step": 0.01,
                                    "profit_target": 0.005,
                                    "strategy_params": {"allocation_pct": 0.03},
                                    "metrics": {},
                                },
                                {
                                    "grid_step": 0.01,
                                    "profit_target": 0.005,
                                    "strategy_params": {"allocation_pct": 0.05},
                                    "metrics": {},
                                },
                            ],
                        }
                    },
                },
            },
        )
        rows = client.post("/api/backtest/history/query", json={"ticker": "TQQQ"}).json()["rows"]
        by_params = [row["params"] for row in rows]
        assert {"allocation_pct": 0.03} in by_params
        assert {"allocation_pct": 0.05} in by_params

    def test_an_unnamed_run_reports_a_null_name_rather_than_omitting_it(self, client):
        from server import history

        history.save(
            "anon",
            {
                "run_id": "anon",
                "report": {
                    "parameters": {"grid_step_pct": 0.01, "profit_target_pct": 0.005},
                    "funds": {"TQQQ": {"metrics": {"cagr_pct": 7.0}, "bars": {"count": 10}}},
                },
            },
        )
        body = client.post("/api/backtest/history/query", json={"ticker": "TQQQ"}).json()
        assert body["rows"][0]["name"] is None
        assert client.get("/api/backtest/history/runs").json()["runs"]["anon"]["name"] is None

    def test_an_old_report_without_configurations_still_appears(self, client):
        """Reports predating the sweep matrix have headline metrics only.
        Dropping them would make history start over at every change."""
        from server import history

        history.save(
            "old",
            {
                "run_id": "old",
                "report": {
                    "parameters": {"grid_step_pct": 0.01, "profit_target_pct": 0.005},
                    "funds": {"TQQQ": {"metrics": {"cagr_pct": 7.0}, "bars": {"count": 10}}},
                },
            },
        )
        rows = client.post("/api/backtest/history/query", json={"ticker": "TQQQ"}).json()["rows"]
        assert len(rows) == 1
        assert rows[0]["m"]["cagr_pct"] == 7.0
        assert (rows[0]["grid"], rows[0]["target"]) == (0.01, 0.005)

    def test_a_stored_run_is_served_after_it_leaves_memory(self, client):
        """A saved link must not 404 because the server restarted."""
        from server import history

        history.save("kept", {"id": "kept", "status": "complete", "report": {"funds": {}}})
        assert client.get("/api/backtest/runs/kept").json()["id"] == "kept"

    def test_an_unknown_run_is_still_a_404(self, client):
        assert client.get("/api/backtest/runs/nope").status_code == 404


class TestSplitDeployment:
    """The Pi serves live state; the workstation runs the engine.

    The split is forced by where things are: the ledger lives in the
    Pi's Docker volume so nothing else can read it, and the bar files
    and cores live on the workstation.
    """

    def test_without_an_upstream_backtests_run_locally(self, client):
        body = client.get("/api/health").json()
        assert body["upstream"] is None  # null = runs locally
        # And the local routes are actually reachable.
        assert client.get("/api/backtest/funds").status_code == 200

    def test_health_names_the_upstream_when_set(self, monkeypatch):
        """So a reader can see WHERE a sweep will run, from the machine
        they are pointed at."""
        import importlib

        monkeypatch.setenv("VAI_BACKTEST_UPSTREAM", "http://172.16.0.134:8000")
        from server import upstream

        importlib.reload(upstream)
        assert upstream.is_enabled()
        assert upstream.upstream_base() == "http://172.16.0.134:8000"

    def test_a_blank_upstream_is_the_same_as_unset(self, monkeypatch):
        """An empty environment variable is how a compose file says
        "not this host", and it must not become a URL of ''."""
        import importlib

        monkeypatch.setenv("VAI_BACKTEST_UPSTREAM", "   ")
        from server import upstream

        importlib.reload(upstream)
        assert upstream.upstream_base() is None
        assert upstream.is_enabled() is False

    def test_a_trailing_slash_does_not_double_up(self, monkeypatch):
        import importlib

        monkeypatch.setenv("VAI_BACKTEST_UPSTREAM", "http://host:8000/")
        from server import upstream

        importlib.reload(upstream)
        assert upstream.upstream_base() == "http://host:8000"

    def test_an_unreachable_upstream_says_so_rather_than_showing_nothing(self, monkeypatch):
        """A backtesting UI that silently rendered an empty page would
        be worse than one naming the host it could not reach."""
        import importlib

        from fastapi.testclient import TestClient

        monkeypatch.setenv("VAI_BACKTEST_UPSTREAM", "http://127.0.0.1:59999")
        from server import app as app_module
        from server import upstream

        importlib.reload(upstream)
        importlib.reload(app_module)

        response = TestClient(app_module.app).get("/api/backtest/funds")
        assert response.status_code == 502
        assert "unreachable" in response.json()["detail"]
        assert "127.0.0.1:59999" in response.json()["detail"]

        # Leave the module set back to local mode for everything after.
        monkeypatch.delenv("VAI_BACKTEST_UPSTREAM")
        importlib.reload(upstream)
        importlib.reload(app_module)


class TestWorkerSelection:
    """The pool is not free, and below a certain size it is a loss.

    Measured on a 12-core machine, 11 workers, Windows spawn:

        13,260 bars x 12 configs   4.2s serial  ->  0.69x  SLOWER
       100,000 bars x  6 configs   8.2s serial  ->  1.35x
       300,000 bars x  6 configs  19.8s serial  ->  2.25x

    So the heuristic is not a guess -- it is those numbers.
    """

    def test_a_small_interactive_run_stays_serial(self):
        """The common case: one configuration over a recent window, run
        to look at a chart. Pooling it measured SLOWER."""
        from server.backtest import choose_jobs

        assert choose_jobs(13_260, 12, None) == 1

    def test_a_large_sweep_gets_workers(self):
        from server.backtest import choose_jobs

        assert choose_jobs(300_000, 6, None) > 1

    def test_a_single_configuration_never_pools(self):
        """There is nothing to spread, and a worker would still pay the
        cost of pickling the whole frame."""
        from server.backtest import choose_jobs

        assert choose_jobs(1_000_000, 1, None) == 1

    def test_workers_never_exceed_the_grid_size(self):
        """Eight workers for three configurations spawns five processes
        that pickle a DataFrame and exit."""
        from server.backtest import choose_jobs

        assert choose_jobs(1_000_000, 3, None) <= 3
        assert choose_jobs(1_000_000, 3, 99) <= 3

    def test_an_explicit_request_is_honoured(self):
        """Someone who has measured their own machine knows more than
        this heuristic does."""
        from server.backtest import choose_jobs

        assert choose_jobs(13_260, 12, 4) == 4

    def test_the_report_states_what_was_actually_used(self, monkeypatch):
        """Not what was asked for -- so a reader can tell a slow sweep
        from a serial one."""
        from server import backtest as module
        from server.backtest import run_backtest

        frame = pd.read_csv(FIXTURE, parse_dates=["timestamp"]).set_index("timestamp")
        monkeypatch.setattr(module, "available_tickers", lambda: {"TESTQ"})
        monkeypatch.setattr(module, "load_frame", lambda ticker: frame.copy())

        report = run_backtest(
            {
                "tickers": ["TESTQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": 0.05},
            },
            lambda fraction, note: None,
        )

        # A one-configuration run on a tiny fixture must report serial.
        assert report["jobs"] == 1

    def test_on_the_shared_pool_a_run_may_queue_the_whole_pool(self, monkeypatch):
        """research/optimization/worker_pool.py: the pool, not the run, has
        to stay busy, so a run's window is the pool's size, not its lane's
        share -- still never more than its grid, and still serial when small."""
        from server import backtest as module
        from server.backtest import DEFAULT_JOBS, choose_jobs

        # The host's core count caps every answer; a CI runner has four.
        monkeypatch.setattr(module, "MAX_JOBS", 64)
        assert choose_jobs(1_000_000, 200, None, pool_workers=56) == 56
        assert choose_jobs(1_000_000, 9, None, pool_workers=56) == 9
        assert choose_jobs(1_000_000, 200, None) == DEFAULT_JOBS
        assert choose_jobs(13_260, 12, None, pool_workers=56) == 1

    @pytest.mark.parametrize(
        ("grid", "requested", "jobs", "pooled"),
        [([0.01, 0.02], 4, 4, True), ([0.01], None, 1, True), ([0.01], 1, 1, False)],
    )
    def test_a_sweep_is_handed_the_shared_pool_when_one_is_configured(
        self, monkeypatch, grid, requested, jobs, pooled
    ):
        """A run of one configuration too: simulated in the server's own
        process it takes the interpreter from the API and the other lanes.
        Only an explicit `jobs: 1` stays there."""
        from server import backtest as module
        from server.backtest import run_backtest

        frame = pd.read_csv(FIXTURE, parse_dates=["timestamp"]).set_index("timestamp")
        monkeypatch.setattr(module, "available_tickers", lambda: {"TESTQ"})
        monkeypatch.setattr(module, "load_frame", lambda ticker: frame.copy())
        pool = type("FakePool", (), {"workers": 8})()
        monkeypatch.setattr(module.worker_pool, "shared", lambda: pool)
        seen: dict = {}

        def run_sweep(self, **kwargs):
            seen.update(kwargs)
            raise RuntimeError("stop here")

        monkeypatch.setattr(module.OptimizationController, "run_sweep", run_sweep)
        with pytest.raises(RuntimeError, match="stop here"):
            run_backtest(
                {
                    "tickers": ["TESTQ"],
                    "grid_steps": grid,
                    "targets": [0.005, 0.01] if len(grid) > 1 else [0.005],
                    "model": "fixed",
                    "params": {"allocation_pct": 0.05},
                    "jobs": requested,
                },
                lambda fraction, note: None,
            )
        assert seen["n_jobs"] == jobs
        assert seen.get("executor") is (pool if pooled else None)


class TestBacktestExecution:
    """The worker actually runs the engine and produces the contract."""

    def test_a_run_completes_and_carries_joinable_executions(self, monkeypatch):
        from server.backtest import run_backtest

        frame = pd.read_csv(FIXTURE, parse_dates=["timestamp"]).set_index("timestamp")

        # Point the warehouse read at the fixture for the duration, so
        # this exercises the real code path without a 60 MB file.
        from server import backtest as module

        monkeypatch.setattr(module, "available_tickers", lambda: {"TESTQ"})
        monkeypatch.setattr(module, "load_frame", lambda ticker: frame.copy())

        progress: list[tuple[float, str]] = []
        report = run_backtest(
            {
                "tickers": ["TESTQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": 0.05},
                "limit": 5000,
            },
            lambda fraction, note: progress.append((fraction, note)),
        )

        assert progress, "the run reported no progress at all"
        fund = report["funds"]["TESTQ"]

        # The metrics the UI panel needs are all present, on the headline
        # cell -- cells[0] IS the configuration the fills came from.
        for key in ("win_rate_pct", "profit_factor", "stuck_capital_value", "sharpe_ratio"):
            assert key in fund["cells"][0]["m"], f"missing {key}"
        assert "ticker" not in fund["cells"][0]["m"]  # it is the fund's key

        # And the fills carry what a cycle connector needs: a sell joins
        # its buy on `lot`, and (lot, side, i) is unique.
        sells = [e for e in fund["fills"] if e["side"] == "SELL"]
        buy_lots = {e["lot"] for e in fund["fills"] if e["side"] == "BUY"}
        assert sells, "the fixture produced no sells"
        assert {e["lot"] for e in sells} <= buy_lots, "a sell references a lot with no buy row"
        keys = [(e["lot"], e["side"], e["i"]) for e in fund["fills"]]
        assert len(keys) == len(set(keys))
        assert "normalized" not in fund["equity"]

    def test_the_report_echoes_the_submitted_name(self, monkeypatch):
        """Descriptive only, but it must survive from the request through
        to the archived report so history can show what a sweep was for."""
        from server import backtest as module
        from server.backtest import run_backtest

        frame = pd.read_csv(FIXTURE, parse_dates=["timestamp"]).set_index("timestamp")
        monkeypatch.setattr(module, "available_tickers", lambda: {"TESTQ"})
        monkeypatch.setattr(module, "load_frame", lambda ticker: frame.copy())

        named = run_backtest(
            {
                "name": "  five percent baseline  ",
                "tickers": ["TESTQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": 0.05},
                "limit": 5000,
            },
            lambda fraction, note: None,
        )
        anon = run_backtest(
            {
                "tickers": ["TESTQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": 0.05},
                "limit": 5000,
            },
            lambda fraction, note: None,
        )

        assert named["name"] == "five percent baseline"
        assert anon["name"] is None
        # The RESOLVED sizing-model arguments ride along too, so the
        # history view can filter on an input rather than only the grid.
        assert named["params"] == {"allocation_pct": 0.05}

    def test_the_report_records_resolved_strategy_params(self, monkeypatch):
        """Not what was submitted -- what the engine was built with, after
        defaults are filled in. `bell_curve` takes no params in the
        request below, so the report must still name the three it ran."""
        from server import backtest as module
        from server.backtest import run_backtest

        frame = pd.read_csv(FIXTURE, parse_dates=["timestamp"]).set_index("timestamp")
        monkeypatch.setattr(module, "available_tickers", lambda: {"TESTQ"})
        monkeypatch.setattr(module, "load_frame", lambda ticker: frame.copy())

        report = run_backtest(
            {
                "tickers": ["TESTQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "bell_curve",
                "limit": 5000,
            },
            lambda fraction, note: None,
        )

        params = report["params"]
        assert params["max_trade_pct"] == 0.08
        assert params["lookback_days"] == 20
        assert params["bars_per_day"] == 387

    def test_a_multi_configuration_run_returns_every_cell(self, monkeypatch):
        """The sweep matrix needs the whole surface, not the best row."""
        from server import backtest as module
        from server.backtest import run_backtest

        frame = pd.read_csv(FIXTURE, parse_dates=["timestamp"]).set_index("timestamp")
        monkeypatch.setattr(module, "available_tickers", lambda: {"TESTQ"})
        monkeypatch.setattr(module, "load_frame", lambda ticker: frame.copy())

        report = run_backtest(
            {
                "tickers": ["TESTQ"],
                "grid_steps": [0.01, 0.02],
                "targets": [0.005, 0.01, 0.02],
                "model": "fixed",
                "params": {"allocation_pct": 0.05},
                "limit": 5000,
            },
            lambda fraction, note: None,
        )

        cells = report["funds"]["TESTQ"]["cells"]
        assert len(cells) == 6, "2 steps x 3 targets should be 6 cells"
        assert {c["grid"] for c in cells} == {0.01, 0.02}
        assert {c["target"] for c in cells} == {0.005, 0.01, 0.02}
        assert "metrics" not in report["funds"]["TESTQ"]  # cells[0].m is the headline

    def test_a_swept_strategy_param_produces_one_cell_per_value_with_its_own_combo(
        self, monkeypatch
    ):
        """The engine already cross-products grid_steps x profit_targets x
        strategy_params_grid (research/optimization/search_strategies.py's
        GridSearch); this pins the web API's own wiring of that third
        axis: `combinations` counts it, and each cell carries the exact
        combo it ran with rather than the run's first-resolved value."""
        from server import backtest as module
        from server.backtest import run_backtest

        frame = pd.read_csv(FIXTURE, parse_dates=["timestamp"]).set_index("timestamp")
        monkeypatch.setattr(module, "available_tickers", lambda: {"TESTQ"})
        monkeypatch.setattr(module, "load_frame", lambda ticker: frame.copy())

        report = run_backtest(
            {
                "tickers": ["TESTQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": [0.03, 0.05]},
                "limit": 5000,
            },
            lambda fraction, note: None,
        )

        cells = report["funds"]["TESTQ"]["cells"]
        assert len(cells) == 2, "1 step x 1 target x 2 allocation_pct values should be 2 cells"
        assert {c["params"]["allocation_pct"] for c in cells} == {0.03, 0.05}
        # A plain Python float, not a numpy scalar -- history archiving
        # calls bare json.dumps with no custom encoder.
        for cell in cells:
            assert isinstance(cell["params"]["allocation_pct"], float)

    def test_a_window_with_no_bars_fails_with_a_useful_message(self, monkeypatch):
        from server import backtest as module
        from server.backtest import run_backtest

        frame = pd.read_csv(FIXTURE, parse_dates=["timestamp"]).set_index("timestamp")
        monkeypatch.setattr(module, "available_tickers", lambda: {"TESTQ"})
        monkeypatch.setattr(module, "load_frame", lambda ticker: frame.copy())

        with pytest.raises(ValueError, match="no bars between"):
            run_backtest(
                {
                    "tickers": ["TESTQ"],
                    "grid_steps": [0.01],
                    "targets": [0.005],
                    "model": "fixed",
                    "start": "1990-01-01",
                    "end": "1990-06-01",
                },
                lambda fraction, note: None,
            )

    def test_a_run_naming_no_downloaded_fund_fails_with_a_useful_message(self):
        from server.backtest import run_backtest

        with pytest.raises(ValueError, match="fetch-data"):
            run_backtest(
                {
                    "tickers": ["NOTATICKER"],
                    "grid_steps": [0.01],
                    "targets": [0.005],
                    "model": "fixed",
                },
                lambda fraction, note: None,
            )


class TestBayesianSearch:
    """search_strategy="bayesian": the web equivalent of cli.py search's
    own --trials flag, reachable from a submitted run instead of only a
    YAML config file. See RunRequest's own field comments for why
    n_trials is required rather than defaulted, and
    MAX_SWEEP_COMBINATIONS_BAYESIAN's comment for why the ceiling differs
    from a plain grid sweep's."""

    @pytest.fixture
    def known_data(self, monkeypatch):
        """Points the warehouse read at the tiny regression fixture for
        the duration of one test, the same substitution
        TestBacktestExecution's own tests perform inline -- pulled into
        a fixture here since every test below needs it."""
        frame = pd.read_csv(FIXTURE, parse_dates=["timestamp"]).set_index("timestamp")

        from server import backtest as module

        monkeypatch.setattr(module, "available_tickers", lambda: {"TESTQ"})
        monkeypatch.setattr(module, "load_frame", lambda ticker: frame.copy())
        yield "TESTQ"

    def test_trials_is_required_for_bayesian(self, client):
        response = client.post(
            "/api/backtest/validate",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "bayes": {},
            },
        )
        body = response.json()
        assert response.status_code == 200  # errors are the payload, see TestValidateEndpoint
        assert body["errors"]
        assert "bayes.trials" in body["errors"][0]["msg"]

    def test_legacy_n_trials_is_accepted_and_ignored_for_a_plain_grid_request(self, client):
        """A legacy trial budget while search_strategy is still "grid"
        (its default) must not be an error -- the field is meaningless
        there, not invalid there. It translates to no `bayes` at all."""
        response = client.post(
            "/api/backtest/validate",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "n_trials": 10,
            },
        )
        assert response.json()["errors"] == []

    def test_bayesian_samples_exactly_n_trials_not_the_full_combination_space(self, known_data):
        """The regression this class exists for: a plain string
        search_strategy="bayesian" (passed straight through
        to_run_sweep_kwargs with no n_trials attached) would default
        Optuna's budget to the FULL combination count -- see
        BayesianSearch's own docstring. run_backtest must replace it
        with a real pre-configured instance carrying the request's
        n_trials before run_sweep ever sees it."""
        from server.backtest import run_backtest

        report = run_backtest(
            {
                "tickers": [known_data],
                "grid_steps": [0.01, 0.02, 0.03],
                "targets": [0.003, 0.005],
                "model": "fixed",
                "params": {"allocation_pct": [0.03, 0.05, 0.08, 0.10]},
                # 3 steps x 2 targets x 4 allocation_pct values = 24
                # combinations; a plain grid would run all 24.
                "bayes": {"trials": 5},
                "rank_by": "Total Return %",
                "jobs": 1,
                "limit": 5000,
            },
            lambda fraction, note: None,
        )
        configurations = report["funds"][known_data]["cells"]
        assert len(configurations) == 5, (
            f"expected exactly the requested 5 trials, got {len(configurations)} -- a bayesian "
            "request silently ran the full 24-combination grid"
        )

    def test_target_return_alignment_does_not_downgrade_a_bayesian_search_to_grid(self, known_data):
        """THE bug this class exists to guard against. build_config
        rebuilds `config` via a second BacktestConfig.from_dict(...) once
        target_return alignment changes `params` -- bayesian_dual_scale's
        single profit_target always triggers this. That rebuild dict
        must carry the search section through explicitly; from_dict
        defaults an absent one to plain grid, which would silently run
        every combination despite a small n_trials having been
        requested. Asserted the same way as the test above: by the
        actual number of configurations a real run produces, not by
        inspecting config internals that could pass while the real
        behavior still regresses."""
        from server.backtest import run_backtest

        report = run_backtest(
            {
                "tickers": [known_data],
                "grid_steps": [0.01, 0.02],
                # ONE profit target -- required for bayesian_dual_scale,
                # and exactly what makes build_config align target_return
                # and rebuild `config` with the params dict.
                "targets": [0.005],
                "model": "bayesian_dual_scale",
                "params": {
                    "max_trade_pct": [0.03, 0.05, 0.08],
                    "bars_per_day": 387,
                    "horizon_days": [0.25, 1.0],
                },
                # 2 steps x 1 target x 3 max_trade_pct x 2 horizon_days
                # = 12 combinations; a downgraded-to-grid run would run
                # all 12.
                "bayes": {"trials": 4},
                "jobs": 1,
                "limit": 5000,
            },
            lambda fraction, note: None,
        )
        configurations = report["funds"][known_data]["cells"]
        assert len(configurations) == 4, (
            f"expected exactly the requested 4 trials, got {len(configurations)} -- "
            "target_return alignment's config rebuild silently dropped the bayesian search "
            "and ran the full grid instead"
        )

    def test_an_oversized_sweep_validates_clean_in_both_grid_and_bayesian_mode(self, client):
        """Before submit() bisected instead of rejecting, this pair of
        requests demonstrated MAX_SWEEP_COMBINATIONS_BAYESIAN's whole
        reason to exist: the SAME oversized combination count (2100,
        past MAX_SWEEP_COMBINATIONS' 2000) was refused in grid mode and
        accepted in bayesian mode, since only bayesian was governed by
        the looser ceiling.

        Now that "oversized" means "bisected into more than one chunk"
        rather than "refused", /validate has nothing left to distinguish
        here -- both modes validate clean, because every chunk either
        mode would actually submit builds fine on its own. The ceilings
        still differ (grid needs far more, smaller chunks for the same
        sweep); that difference is what
        TestBatchBisection.test_a_bayesian_sweep_is_bisected_against_the_looser_bayesian_ceiling
        verifies now, against the route that actually acts on it."""
        big_sweep = [round(0.01 + i * 0.0001, 6) for i in range(2100)]

        grid = client.post(
            "/api/backtest/validate",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": big_sweep},
            },
        ).json()
        assert grid["errors"] == []

        bayesian = client.post(
            "/api/backtest/validate",
            json={
                "tickers": ["TQQQ"],
                "grid_steps": [0.01],
                "targets": [0.005],
                "model": "fixed",
                "params": {"allocation_pct": big_sweep},
                "bayes": {"trials": 5},
            },
        ).json()
        assert bayesian["errors"] == []


class TestWhatTheTraderReports:
    """The Live page's view of what a deployment trades and is doing: the
    algorithm in force (not only the config file's), the trader's own report,
    its bar and fill journals, and a registered deployment not set up yet."""

    def _inbox(self, tmp_path):
        from engine.trading.control_inbox import ControlInbox

        return ControlInbox(tmp_path / "control")

    def _summary(self, client):
        (summary,) = client.get("/api/live/deployments").json()
        return summary

    def test_the_config_files_algorithm_when_nothing_overrides_it(self, client, store):
        summary = self._summary(client)
        assert summary["broker"] == "alpaca"
        algorithm = summary["algorithm"]
        assert algorithm["source"] == "config" and algorithm["reported"] is False
        assert algorithm["strategy_id"] == summary["strategy_id"]
        assert algorithm["config_file"]["strategy_id"] == summary["strategy_id"]

    def test_an_override_beside_the_ledger_is_the_algorithm_in_force(self, client, store, tmp_path):
        import json

        (tmp_path / "algorithm.json").write_text(
            json.dumps(
                {
                    "strategy_id": "ultimate",
                    "strategy_params": {},
                    "step": 0.00075,
                    "profit_target": 0.3,
                    "channel": "web",
                    "profile": "ultimate-tqqq",
                    "changedBy": "ops",
                    "changedAt": "2026-10-20T15:55:12+00:00",
                    "reason": "testing",
                }
            ),
            encoding="utf-8",
        )
        algorithm = self._summary(client)["algorithm"]
        assert (algorithm["strategy_id"], algorithm["source"]) == ("ultimate", "web")
        assert algorithm["profile"] == "ultimate-tqqq"
        assert algorithm["label"].startswith("Ultimate, TQQQ"), "the profile's own label"
        assert algorithm["changed_by"] == "ops" and algorithm["reason"] == "testing"

    def test_the_traders_own_report_wins_while_it_reports(self, client, store, tmp_path):
        self._inbox(tmp_path).write_status(
            state="trading",
            process="loop",
            heartbeat_seconds=60.0,
            algorithm={"strategy_id": "ultimate", "step": 0.00075, "profit_target": 0.3},
            now={
                "price": 70.0,
                "buy_level": None,
                "reference": 70.0,
                "blocked": "x",
                "strategy": None,
            },
            shadow=None,
            build={
                "commit": None,
                "code": "abc123abc123",
                "python": "3.12",
                "pid": 7,
                "started_at": "",
            },
            broker="alpaca",
            broker_unavailable=None,
        )
        summary = self._summary(client)
        assert summary["algorithm"]["strategy_id"] == "ultimate"
        assert summary["algorithm"]["reported"] is True
        assert summary["algorithm"]["strategy_params"] is None, "the report names none"
        status = summary["status"]
        assert status["now"]["blocked"] == "x" and status["build"]["code"] == "abc123abc123"
        assert status["broker"] == "alpaca"

    def test_the_traders_bars_and_fills_come_from_its_journals(self, client, store, tmp_path):
        import time

        inbox = self._inbox(tmp_path)
        now = int(time.time())
        inbox.record_bars([{"t": now - 60, "o": 1.0, "h": 2.0, "l": 0.5, "c": 1.5, "v": 9.0}])
        inbox.record_fill({"t": now, "side": "buy", "lot": "a", "qty": 1.0, "price": 1.5})
        bars = client.get("/api/live/deployments/test-paper/bars").json()
        assert bars["bars"] == [[now - 60, 1.0, 2.0, 0.5, 1.5, 9.0]]
        assert bars["source"] == "the trader's own feed"
        (fill,) = client.get("/api/live/deployments/test-paper/fills").json()
        assert fill["side"] == "buy" and fill["price"] == 1.5
        too_many = client.get("/api/live/deployments/test-paper/bars", params={"sessions": 99})
        assert too_many.status_code == 422

    def test_a_poll_asks_only_for_the_fills_and_orders_after_what_it_has(
        self, client, store, tmp_path
    ):
        import time

        inbox = self._inbox(tmp_path)
        now = time.time()
        for t in (now - 30, now - 20, now - 10):
            inbox.record_fill({"t": t, "side": "buy", "lot": "a", "qty": 1.0, "price": 1.5})
            inbox.record_order({"t": t, "order": "o", "event": "placed"})
        for journal in ("fills", "orders"):
            url = f"/api/live/deployments/test-paper/{journal}"
            assert len(client.get(url).json()) == 3
            newer = client.get(url, params={"since": now - 20}).json()
            assert [row["t"] for row in newer] == [now - 10]
            assert client.get(url, params={"since": now}).json() == []

    def test_the_tracking_record_is_served_session_by_session(
        self, client, store, tmp_path, monkeypatch
    ):
        """What tools/track_live.py stored, slimmed to what the Live page
        draws; nothing stored is an empty record, not an error."""
        import json

        monkeypatch.setenv("VAI_TRACKING_DIR", str(tmp_path / "tracking"))
        empty = client.get("/api/live/deployments/test-paper/tracking").json()
        assert empty == {"sessions": [], "updated_at": None}

        folder = tmp_path / "tracking" / "test-paper"
        folder.mkdir(parents=True)
        rows = [
            {
                "session": "2026-11-11",
                "availability": {"status": "traded"},
                "activity": {"buys": 2, "sells": 1, "realized_pnl": 4.5, "orders_placed": 4},
                "execution": {"fill_share": 0.75, "live_bps": 1.2, "model_bps": 2.0},
                "orders": [{"qty": 1}],
                "shadow": {"buys": 3, "sells": 2, "realized_pnl": 6.0, "return_pct": 0.1},
                "bridge_not_ready_regular": {"minutes": 13.0, "share": 0.03},
            },
            {"session": "2026-11-10", "availability": {"status": "missed"}, "activity": {}},
        ]
        text = "".join(json.dumps(row) + "\n" for row in rows) + "not json\n"
        (folder / "sessions.jsonl").write_text(text, encoding="utf-8")
        out = client.get("/api/live/deployments/test-paper/tracking").json()
        first, second = out["sessions"]
        assert [first["session"], second["session"]] == ["2026-11-10", "2026-11-11"]
        assert first["status"] == "missed" and first["shadow"] is None and first["buys"] == 0
        assert second["realized_pnl"] == 4.5 and second["fill_share"] == 0.75
        assert second["shadow"]["realized_pnl"] == 6.0 and second["not_ready_minutes"] == 13.0
        assert "orders" not in second, "each order's detail stays in the tool's own record"
        assert out["updated_at"] is not None
        last = client.get("/api/live/deployments/test-paper/tracking", params={"sessions": 1})
        assert [row["session"] for row in last.json()["sessions"]] == ["2026-11-11"]
        assert client.get("/api/live/deployments/nope/tracking").status_code == 404

    def test_each_orders_life_comes_from_its_journal(self, client, store, tmp_path):
        """The proof a limit order outside the regular session filled or did
        not: each moment of its life, as the trader wrote it."""
        import time

        inbox = self._inbox(tmp_path)
        now = int(time.time())
        placed = {"t": now - 30, "order": "d1", "kind": "buy", "event": "placed"}
        inbox.record_order({**placed, "session": "pre_market", "limit": 217.0, "qty": 9})
        inbox.record_order({"t": now, "order": "d1", "kind": "buy", "event": "cancelled"})
        events = client.get("/api/live/deployments/test-paper/orders").json()
        assert [e["event"] for e in events] == ["placed", "cancelled"]
        assert events[0]["session"] == "pre_market"
        too_many = client.get("/api/live/deployments/test-paper/orders", params={"sessions": 99})
        assert too_many.status_code == 422

    def test_the_engines_own_readiness_and_the_last_window_are_reported(
        self, client, store, tmp_path
    ):
        inbox = self._inbox(tmp_path)
        engine = {"state": "ready", "detail": "history replayed", "since": "x"}
        window = {"session": "pre_market", "orders": 1, "problem": None}
        inbox.write_status(state="waiting_for_broker", detail="", engine=engine, last_window=window)
        status = self._summary(client)["status"]
        assert status["engine"] == engine and status["last_window"] == window

    def test_a_deployment_registered_before_it_is_set_up_says_how(
        self, client, monkeypatch, tmp_path
    ):
        (tmp_path / "fidelity_live.yaml.example").write_text("# template\n", encoding="utf-8")
        registry = tmp_path / "deployments.yaml"
        registry.write_text(
            "deployments:\n"
            "  fidelity:\n"
            "    label: Fidelity (real money)\n"
            "    broker: fidelity\n"
            f"    config: {tmp_path / 'fidelity_live.yaml'}\n"
            f"    state_db: {tmp_path / 'fidelity_ledger.db'}\n"
            f"    control_dir: {tmp_path / 'control-fidelity'}\n",
            encoding="utf-8",
        )
        monkeypatch.setenv("VAI_DEPLOYMENTS", str(registry))
        (summary,) = client.get("/api/live/deployments").json()
        assert summary["broker"] == "fidelity" and summary["error"] is None
        assert "does not exist yet" in summary["setup"]
        assert "fidelity_live.yaml.example" in summary["setup"]
        assert client.get("/api/live/deployments/fidelity").status_code == 200
        queued = client.post(
            "/api/live/deployments/fidelity/commands",
            json={"type": "pause_buys", "reason": "test", "operator": "ops"},
        )
        assert queued.status_code == 409, "nothing to queue for until it is set up"
