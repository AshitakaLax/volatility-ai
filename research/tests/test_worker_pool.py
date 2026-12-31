"""research/optimization/worker_pool.py: one pool for every sweep, and each
worker's copy of the bars.

The rows a sweep produces on the shared pool must be the rows it produces
on its own, so the one real-pool test compares the two. The rest use a
fake pool, so a stop, a lost worker and the admission gate are exercised
without timing anything (tests never sleep).
"""

from __future__ import annotations

import concurrent.futures
import threading
from concurrent.futures.process import BrokenProcessPool
from pathlib import Path

import pandas as pd
import pytest

from research.optimization import worker_pool
from research.optimization.optimization_controller import OptimizationController
from research.optimization.search_strategies import GridSearch
from research.strategies.size_calculators import FixedPortfolioPercentage

GRID = dict(
    grid_steps=[0.005, 0.01, 0.015],
    profit_targets=[0.003, 0.008],
    strategy_class=FixedPortfolioPercentage,
    strategy_params_grid=[{"allocation_pct": a} for a in (0.02, 0.05)],
)


def _fixture() -> pd.DataFrame:
    df = pd.read_csv("tests/fixtures/regression_ohlcv.csv", parse_dates=["timestamp"])
    return df.set_index("timestamp")


def _sorted(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.sort_values(by=list(frame.columns)).reset_index(drop=True)


# -- free memory and admission -------------------------------------------------


def test_free_bytes_is_the_closer_of_the_host_and_the_cgroup(tmp_path: Path):
    meminfo = tmp_path / "meminfo"
    meminfo.write_text("MemTotal: 100 kB\nMemAvailable: 50 kB\n")
    cgroup = tmp_path / "cg"
    cgroup.mkdir()
    assert worker_pool.free_bytes(meminfo, cgroup) == 50 * 1024  # no cgroup files

    (cgroup / "memory.max").write_text("40000\n")
    (cgroup / "memory.stat").write_text("anon 30000\nfile 999999\n")
    # The page cache ("file") does not count against the limit.
    assert worker_pool.free_bytes(meminfo, cgroup) == 10000

    (cgroup / "memory.max").write_text("max\n")  # no limit
    assert worker_pool.free_bytes(meminfo, cgroup) == 50 * 1024


class _Counter:
    def __init__(self, value: int = 0) -> None:
        self.value = value
        self._lock = threading.Lock()

    def get_lock(self):
        return self._lock


def test_admit_starts_the_first_configuration_however_little_memory_is_free():
    running = _Counter(0)
    worker_pool.admit(running, min_free=100, free=lambda: 0, sleep=pytest.fail)
    assert running.value == 1


def test_admit_waits_for_memory_while_another_configuration_runs():
    running = _Counter(1)
    free = iter([10, 20, 150])
    slept: list[float] = []
    worker_pool.admit(running, min_free=100, free=lambda: next(free), sleep=slept.append, poll=3)
    assert slept == [3, 3] and running.value == 2


# -- datasets ------------------------------------------------------------------


def test_one_file_per_distinct_dataset_kept_while_any_sweep_holds_it(tmp_path: Path):
    store = worker_pool.DatasetStore(tmp_path)
    df = _fixture()
    a = store.publish(OptimizationController(historical_data=df))
    b = store.publish(OptimizationController(historical_data=df))
    c = store.publish(OptimizationController(historical_data=df.iloc[:-1]))
    assert a == b and a.key != c.key and store.holders(a.key) == 2
    store.release(a)
    assert Path(a.path).exists()
    store.release(b)
    store.release(c)
    assert not Path(a.path).exists() and not Path(c.path).exists()


def test_a_worker_loads_a_dataset_once_and_keeps_its_capacity(tmp_path: Path):
    store = worker_pool.DatasetStore(tmp_path)
    df = _fixture()
    a = store.publish(OptimizationController(historical_data=df))
    b = store.publish(OptimizationController(historical_data=df.iloc[:-1]))
    worker_pool._init_worker(None, 0.0, 1)
    first = worker_pool._cached_controller(a)
    assert worker_pool._cached_controller(a) is first
    worker_pool._cached_controller(b)
    assert list(worker_pool._controllers) == [b.key]  # capacity 1: a was let go
    assert worker_pool._cached_controller(a) is not first
    worker_pool._init_worker(None, 0.0, 1)


# -- a sweep on the shared pool ------------------------------------------------


def test_a_sweep_on_the_shared_pool_gives_the_rows_it_gives_on_its_own(tmp_path: Path):
    controller = OptimizationController(historical_data=_fixture())
    alone = controller.run_sweep(**GRID, n_jobs=1)
    pool = worker_pool.SharedPool(2, min_free_bytes=0, data_dir=tmp_path)
    try:
        shared = controller.run_sweep(**GRID, n_jobs=4, executor=pool)
        again = controller.run_sweep(**GRID, n_jobs=4, executor=pool)  # cached in the workers
    finally:
        pool.shutdown()
    pd.testing.assert_frame_equal(_sorted(alone), _sorted(shared))
    pd.testing.assert_frame_equal(_sorted(alone), _sorted(again))
    assert not list(tmp_path.glob("dataset-*"))  # released when the sweep ended


def test_one_job_still_runs_in_the_pool_it_was_given(tmp_path: Path):
    """A server's one-configuration run must not simulate in the server."""
    pool = _FakePool(tmp_path, lambda _i, _args: "run")
    controller = OptimizationController(historical_data=_fixture())
    rows = controller.run_sweep(**GRID, n_jobs=1, executor=pool)
    assert len(pool.submitted) == len(rows) == 12
    pd.testing.assert_frame_equal(_sorted(rows), _sorted(controller.run_sweep(**GRID, n_jobs=1)))


class _FakePool:
    """Runs a configuration in this process when `outcome` says so; leaves it
    pending ("pending") or breaks it ("broken") otherwise."""

    def __init__(self, tmp_path: Path, outcome) -> None:
        self.store = worker_pool.DatasetStore(tmp_path)
        self.executor = object()
        self.outcome = outcome
        self.submitted: list[concurrent.futures.Future] = []
        self.restarts: list[object] = []

    def submit(self, handle, fn, *args):
        future: concurrent.futures.Future = concurrent.futures.Future()
        future.executor = self.executor
        what = self.outcome(len(self.submitted), args)
        self.submitted.append(future)
        if what == "run":
            worker_pool._init_worker(None, 0.0, 1)
            future.set_result(worker_pool.run_with_dataset(handle, fn, *args))
        elif what == "broken":
            future.set_exception(BrokenProcessPool("a worker died"))
        return future

    def restart(self, broken=None):
        self.restarts.append(broken)
        self.executor = object()
        return self.executor


class _StopAfter(GridSearch):
    """A grid search that is told to stop after `n` suggestions, as
    server/backtest.py's _ResumableSearch is by a pause."""

    def __init__(self, n: int, *args) -> None:
        super().__init__(*args)
        self.left, self.stopped = n, False

    def suggest(self):
        if self.left == 0:
            self.stopped = True
            return None
        self.left -= 1
        return super().suggest()


def test_a_stop_cancels_the_configurations_still_queued(tmp_path: Path):
    pool = _FakePool(tmp_path, lambda i, _args: "run" if i == 0 else "pending")
    search = _StopAfter(3, GRID["grid_steps"], GRID["profit_targets"], GRID["strategy_params_grid"])
    controller = OptimizationController(historical_data=_fixture())
    rows = controller.run_sweep(**GRID, n_jobs=3, executor=pool, search_strategy=search)
    assert len(rows) == 1
    assert [f.cancelled() for f in pool.submitted] == [False, True, True]
    assert not list(tmp_path.glob("dataset-*"))


def test_a_configuration_lost_with_its_worker_is_run_again_once(tmp_path: Path):
    # The first two submissions break; their resubmissions run.
    pool = _FakePool(tmp_path, lambda i, _args: "broken" if i < 2 else "run")
    controller = OptimizationController(historical_data=_fixture())
    rows = controller.run_sweep(**GRID, n_jobs=2, executor=pool)
    assert len(rows) == 12 and "error" not in rows.columns
    assert len(pool.restarts) == 2


def test_a_configuration_lost_twice_is_an_error_row(tmp_path: Path):
    pool = _FakePool(tmp_path, lambda _i, args: "broken" if args[0] == 0.005 else "run")
    controller = OptimizationController(historical_data=_fixture())
    rows = controller.run_sweep(**GRID, n_jobs=2, executor=pool)
    assert len(rows) == 12
    lost = rows[rows["error"].notna()]
    assert len(lost) == 4 and (lost["Grid Step"] == 0.005).all()
    assert lost["error"].str.contains("died twice").all()
