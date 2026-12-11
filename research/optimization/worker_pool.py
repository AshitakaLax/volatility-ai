"""One process pool for every sweep a process runs, and each worker's copy of the bars.

WHY ONE POOL. The web server runs several sweeps at once (its local lanes,
server/jobs.py), and each used to start its own pool of
`(cores - 1) // lanes` workers. A sweep of 9 configurations on 7 workers
runs 7, then 2 while the other 5 sit idle until the slowest finishes --
hours on a 3.78M-bar fund. Measured on 2026-12-11: load 14 on 64 cores, and
the 20 idle workers of 42 held 47 GB (PSS) against 39 GB for the 22 busy
ones. One pool fed by every running sweep keeps a worker busy for as long
as any sweep has a configuration left.

WHY A FILE FOR THE BARS. A task used to carry the controller -- the whole
price frame -- so every configuration pickled it again (181 MB for STQQQ)
and each worker unpickled a fresh copy and rebuilt its per-bar caches
(Eastern dates, minutes since the open, event flags). Here a sweep writes
its controller once to a file named by the hash of its bytes
(`DatasetStore`); a task carries only that name, and each worker loads a
dataset once and keeps it, caches and all (`_cached_controller`). Two
sweeps over the same bars share one file and one copy per worker.

The simulation itself is unchanged: the worker calls the same
`_run_one_combination` with an equal controller (the caches are derived
from the bars alone), and returns the same row and SimulationResult.

HOW MEMORY IS KEPT IN BOUNDS.

- Workers start from a clean forkserver process, not by forking the
  server: a forked worker that outlives its sweep would keep the server's
  heap pages from the moment it was forked.
- After every configuration a worker collects garbage and hands freed
  heap back to the system (`malloc_trim`), so an idle worker holds its
  bars and little else.
- Before a configuration starts, the worker waits while the container (or
  host) has less than `min_free_bytes` free and another configuration is
  running (`admit`). One always runs, so the pool cannot wait on itself.
  The check is made at the start: a simulation's memory grows as it runs,
  so the floor is headroom, not a guarantee.

Configured by environment, read on first use (importing this starts
nothing):

    VAI_SWEEP_POOL_WORKERS     workers; unset or 0 = no shared pool
    VAI_SWEEP_MIN_FREE_GB      the admission floor (default 6)
    VAI_SWEEP_WORKER_DATASETS  datasets a worker keeps (default 1)
    VAI_SWEEP_DATA_DIR         where the dataset files go (default: temp dir)
"""

from __future__ import annotations

import concurrent.futures
import contextlib
import ctypes
import gc
import hashlib
import logging
import multiprocessing
import os
import pickle
import tempfile
import threading
import time
from collections import OrderedDict
from collections.abc import Callable
from concurrent.futures.process import BrokenProcessPool
from dataclasses import dataclass
from pathlib import Path
from typing import Any

logger = logging.getLogger("Optimizer")

POOL_WORKERS_ENV = "VAI_SWEEP_POOL_WORKERS"
MIN_FREE_ENV = "VAI_SWEEP_MIN_FREE_GB"
WORKER_DATASETS_ENV = "VAI_SWEEP_WORKER_DATASETS"
DATA_DIR_ENV = "VAI_SWEEP_DATA_DIR"
DEFAULT_MIN_FREE_GB = 6.0
ADMIT_POLL_SECONDS = 2.0
# Imported once in the forkserver, so a new worker starts with them loaded.
PRELOAD = ("research.optimization.optimization_controller",)


# -- free memory --------------------------------------------------------------


def _read(path: Path) -> str | None:
    try:
        return path.read_text()
    except OSError:
        return None


def free_bytes(
    meminfo: Path = Path("/proc/meminfo"), cgroup: Path = Path("/sys/fs/cgroup")
) -> float:
    """Bytes a new simulation could use: the host's MemAvailable, or less
    when this process's cgroup (v2) has a limit closer than that.

    The cgroup's use is its anonymous memory, not memory.current: the page
    cache that reading the warehouse fills is counted there and is given
    back under pressure. Unknown everywhere: infinity, so nothing waits.
    """
    free = float("inf")
    text = _read(meminfo)
    if text:
        for line in text.splitlines():
            if line.startswith("MemAvailable:"):
                free = float(line.split()[1]) * 1024
                break
    limit = (_read(cgroup / "memory.max") or "").strip()
    stat = _read(cgroup / "memory.stat")
    if limit.isdigit() and stat:
        anon = next(
            (float(line.split()[1]) for line in stat.splitlines() if line.startswith("anon ")),
            None,
        )
        if anon is not None:
            free = min(free, float(limit) - anon)
    return free


def admit(
    running: Any,
    min_free: float,
    free: Callable[[], float] = free_bytes,
    sleep: Callable[[float], None] = time.sleep,
    poll: float = ADMIT_POLL_SECONDS,
) -> None:
    """Count this worker in as running a configuration, once there is room.

    `running` is a shared multiprocessing Value. With nothing running the
    worker always starts, so a floor set too high slows the pool to one
    configuration at a time rather than stopping it.
    """
    while True:
        with running.get_lock():
            if running.value == 0 or free() >= min_free:
                running.value += 1
                return
        sleep(poll)


def _release(running: Any) -> None:
    with running.get_lock():
        running.value -= 1


def _trim() -> None:
    """Give freed heap back to the system (glibc only; a no-op elsewhere)."""
    gc.collect()
    with contextlib.suppress(Exception):
        ctypes.CDLL("libc.so.6").malloc_trim(0)


# -- datasets -----------------------------------------------------------------


@dataclass(frozen=True)
class DatasetHandle:
    """What a task carries instead of the controller: its file and hash."""

    key: str
    path: str


class DatasetStore:
    """The parent's side: one file per distinct controller, while any sweep
    holds it. Thread-safe -- each local lane is a thread."""

    def __init__(self, directory: Path) -> None:
        self.directory = Path(directory)
        self._refs: dict[str, int] = {}
        self._lock = threading.Lock()

    def publish(self, controller: Any) -> DatasetHandle:
        """Write `controller` (as pickled, so without its per-bar caches) to
        its file and count a holder in. Release with `release`."""
        data = pickle.dumps(controller, protocol=pickle.HIGHEST_PROTOCOL)
        key = hashlib.sha256(data).hexdigest()[:32]
        path = self.directory / f"dataset-{key}.pkl"
        with self._lock:
            if self._refs.get(key, 0) == 0 or not path.exists():
                self.directory.mkdir(parents=True, exist_ok=True)
                temp = path.with_suffix(f".{os.getpid()}.{threading.get_ident()}.tmp")
                temp.write_bytes(data)
                temp.replace(path)
            self._refs[key] = self._refs.get(key, 0) + 1
        return DatasetHandle(key=key, path=str(path))

    def release(self, handle: DatasetHandle) -> None:
        with self._lock:
            left = self._refs.get(handle.key, 0) - 1
            if left > 0:
                self._refs[handle.key] = left
                return
            self._refs.pop(handle.key, None)
            with contextlib.suppress(OSError):
                Path(handle.path).unlink()

    def holders(self, key: str) -> int:
        with self._lock:
            return self._refs.get(key, 0)


# The worker's side. Module globals, set by _init_worker in each worker.
_controllers: OrderedDict[str, Any] = OrderedDict()
_capacity = 1
_running: Any = None
_min_free = 0.0


def _init_worker(running: Any, min_free: float, capacity: int) -> None:
    global _running, _min_free, _capacity
    _running, _min_free, _capacity = running, min_free, max(1, capacity)
    _controllers.clear()


def _cached_controller(handle: DatasetHandle) -> Any:
    """This worker's copy of a dataset: loaded on first use, then kept --
    with the per-bar caches it builds -- until `_capacity` others push it out."""
    controller = _controllers.get(handle.key)
    if controller is not None:
        _controllers.move_to_end(handle.key)
        return controller
    while len(_controllers) >= _capacity:
        _controllers.popitem(last=False)
        _trim()
    with open(handle.path, "rb") as fh:
        controller = pickle.load(fh)
    _controllers[handle.key] = controller
    return controller


def run_with_dataset(handle: DatasetHandle, fn: Callable[..., Any], *args: Any) -> Any:
    """The task a worker runs: `fn(controller, *args)` with this worker's copy
    of the dataset, once there is memory to start it."""
    controller = _cached_controller(handle)
    if _running is not None:
        admit(_running, _min_free)
    try:
        return fn(controller, *args)
    finally:
        if _running is not None:
            _release(_running)
        _trim()


# -- the pool -----------------------------------------------------------------


class SharedPool:
    """A process pool any number of sweeps (threads) submit configurations to.

    A worker that dies -- the kernel's OOM killer, most likely -- breaks a
    ProcessPoolExecutor for every future in it. `restart` replaces the
    broken executor once, however many sweeps notice at the same time, so
    each can resubmit what it lost.
    """

    def __init__(
        self,
        workers: int,
        min_free_bytes: float,
        worker_datasets: int = 1,
        data_dir: Path | None = None,
        context: str = "forkserver",
    ) -> None:
        self.workers = workers
        self.min_free_bytes = min_free_bytes
        self.worker_datasets = worker_datasets
        self.store = DatasetStore(
            data_dir or Path(tempfile.gettempdir()) / f"vai-sweep-data-{os.getpid()}"
        )
        self._ctx = multiprocessing.get_context(context)
        if context == "forkserver":
            self._ctx.set_forkserver_preload(list(PRELOAD))
        self._lock = threading.Lock()
        self._executor = self._new_executor()
        self.restarts = 0

    def _new_executor(self) -> concurrent.futures.ProcessPoolExecutor:
        # A count per executor: a dead pool's workers took theirs with them.
        self._running = self._ctx.Value("i", 0)
        return concurrent.futures.ProcessPoolExecutor(
            max_workers=self.workers,
            mp_context=self._ctx,
            initializer=_init_worker,
            initargs=(self._running, self.min_free_bytes, self.worker_datasets),
        )

    @property
    def executor(self) -> concurrent.futures.ProcessPoolExecutor:
        return self._executor

    def submit(self, handle: DatasetHandle, fn: Callable[..., Any], *args: Any):
        """Queue `fn(controller, *args)` on a worker. A pool found broken at
        submission is replaced and the submission retried once."""
        executor = self._executor
        try:
            future = executor.submit(run_with_dataset, handle, fn, *args)
        except BrokenProcessPool:
            executor = self.restart(executor)
            future = executor.submit(run_with_dataset, handle, fn, *args)
        future.executor = executor  # which pool to restart if this one breaks
        return future

    def restart(
        self, broken: concurrent.futures.ProcessPoolExecutor | None = None
    ) -> concurrent.futures.ProcessPoolExecutor:
        """Replace the executor if it is still `broken` (or, with None, the
        current one); return the one to use."""
        with self._lock:
            if broken is None or self._executor is broken:
                old = self._executor
                self._executor = self._new_executor()
                self.restarts += 1
                logger.warning(f"Shared sweep pool restarted ({self.restarts} so far)")
                with contextlib.suppress(Exception):
                    old.shutdown(wait=False, cancel_futures=True)
            return self._executor

    def shutdown(self) -> None:
        with contextlib.suppress(Exception):
            self._executor.shutdown(wait=False, cancel_futures=True)


_shared: SharedPool | None = None
_shared_lock = threading.Lock()


def configured_workers() -> int:
    raw = os.environ.get(POOL_WORKERS_ENV, "").strip()
    return int(raw) if raw.isdigit() else 0


def shared() -> SharedPool | None:
    """This process's shared pool, created on first use; None when
    VAI_SWEEP_POOL_WORKERS is unset or 0 (each sweep keeps its own pool)."""
    global _shared
    workers = configured_workers()
    if workers < 2:
        return None
    with _shared_lock:
        if _shared is None:
            try:
                min_free = float(os.environ.get(MIN_FREE_ENV, DEFAULT_MIN_FREE_GB))
            except ValueError:
                min_free = DEFAULT_MIN_FREE_GB
            raw = os.environ.get(WORKER_DATASETS_ENV, "").strip()
            data_dir = os.environ.get(DATA_DIR_ENV)
            _shared = SharedPool(
                workers,
                min_free * 1024**3,
                worker_datasets=int(raw) if raw.isdigit() else 1,
                data_dir=Path(data_dir) if data_dir else None,
            )
            logger.info(f"Shared sweep pool: {workers} workers, admission floor {min_free} GB")
        return _shared


def shutdown() -> None:
    global _shared
    with _shared_lock:
        if _shared is not None:
            _shared.shutdown()
            _shared = None
