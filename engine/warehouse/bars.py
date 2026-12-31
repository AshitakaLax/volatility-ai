"""OHLCV bars for the ONGOING backtest/simulation path.

--------------------------------------------------------------------
WHY THIS EXISTS

server/backtest.py used to read bars with a plain
`pd.read_csv(KNOWN_DATA[ticker], ...)` -- straight off `data/`. On
2026-09-16 that directory's entire contents (every fund's decade of
minute bars) were deleted as a side effect of an unrelated `git
worktree remove` walking through a directory junction. The backtest
engine had no independent copy of anything it needed to run.

It turned out one existed anyway: `tools/build_warehouse.py` had
already ingested most of `data/` into `warehouse/market_data.duckdb`
(a Parquet lake, `warehouse/ohlcv/ticker=.../year=.../*.parquet`, plus
the DuckDB catalog and views over it) for unrelated analytical
purposes -- `--top`, `--explain-execution`, ad-hoc SQL. It lives
outside `data/`, so it survived, and every recovered fund's bars in
this rebuilt `data/` were exported straight back out of it.

This module is the fix for the actual gap: the SIMULATION read path
now goes through the warehouse directly, so a `data/` loss (this one
or a future one) no longer takes the backtest engine down with it.
`data/` still exists and is still where `cli.py fetch-data` lands new
downloads and `tools/build_warehouse.py --ingest` reads from -- that
intake step legitimately needs a file on disk to ingest -- but nothing
that RUNS a backtest, serves a chart, or asks "is this fund available"
touches it anymore.

--------------------------------------------------------------------
DUCKDB IS IMPORTED LAZILY

duckdb/polars are optional dependencies (requirements-warehouse.txt,
not requirements.txt) -- server/backtest.py imports this module
UNCONDITIONALLY, including on the Raspberry Pi, which forwards every
backtest to the workstation and never actually calls these functions.
Importing duckdb at module scope here would make this module -- and
therefore server/backtest.py, and therefore server/app.py -- fail to
import on a machine that never needed it. engine/warehouse/connection.py
defers the same way, for the same reason; every function below opens
its own connection and closes it, matching that module's "read-only
opens are safe from many processes at once" contract.

--------------------------------------------------------------------
WHAT "NO DATA" MEANS HERE

A missing warehouse, a missing ticker, and a duckdb import failure all
produce the SAME answer -- an empty result, never an exception. This
mirrors the file-existence check this module replaces
(`Path(KNOWN_DATA[ticker]).exists()`): the caller decides what "no
data for this fund" means (a 404, a "None of [...] has a data file"
ValueError, an `ok: false` in the funds listing), and this module's
job is only to say honestly whether there is any.
"""

from __future__ import annotations

import logging
import os
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)

# Overridable so tests can point at a small warehouse built from a
# fixture CSV instead of the real multi-GB one -- the same pattern
# server/jobs.py's VAI_QUEUE_DIR and server/history.py's
# VAI_RUN_HISTORY_DIR already use for the identical reason.
_ROOT_ENV = "VAI_WAREHOUSE_DIR"
_REPO_ROOT = Path(__file__).resolve().parent.parent.parent

_EMPTY_COLUMNS = ("open", "high", "low", "close", "volume")


def warehouse_root() -> Path:
    configured = os.environ.get(_ROOT_ENV)
    return Path(configured) if configured else _REPO_ROOT / "warehouse"


def _empty_frame() -> pd.DataFrame:
    frame = pd.DataFrame(columns=list(_EMPTY_COLUMNS))
    frame.index = pd.DatetimeIndex([], name="timestamp", tz="UTC")
    return frame


# Another process writing the warehouse holds DuckDB's file lock, and a
# read-only open fails outright until it lets go. The server records sweep
# results a batch at a time (engine/warehouse/result_writer.py), so a read that
# lands on one waits it out rather than answering "no data" for a fund that is
# there. Most take a second or two; a busy book's trade log on a hard disk has
# held it past the 10 s this once waited.
_LOCK_RETRY_SECONDS = 60.0
_LOCK_RETRY_INTERVAL = 0.25


def _connect(
    root: Path,
    sleep=time.sleep,
    clock=time.monotonic,
    threads: int | None = None,
    errors: list[str] | None = None,
) -> Any | None:
    """A read-only connection, or None if the warehouse cannot be opened.

    Never raises: a corrupt or absent warehouse is "no data", the same
    as a missing CSV used to be -- not a reason to 500 a chart request.
    A lock held by another process's write is waited out (briefly).
    `errors`, if given, receives the reason an existing warehouse could
    not be opened.
    """
    if not (root / "market_data.duckdb").exists():
        return None
    from engine.warehouse.connection import open_warehouse

    deadline = clock() + _LOCK_RETRY_SECONDS
    while True:
        try:
            return open_warehouse(root, read_only=True, threads=threads)
        except Exception as e:
            if "lock" not in str(e).lower() or clock() >= deadline:
                # "No data" to the caller, but not silently: it is there.
                logger.warning(f"Could not open the warehouse at {root}: {e}")
                if errors is not None:
                    errors.append(str(e))
                return None
            sleep(_LOCK_RETRY_INTERVAL)


@contextmanager
def _reading(threads: int | None = None, errors: list[str] | None = None) -> Iterator[Any | None]:
    """_connect's connection (or None), held under WAREHOUSE_LOCK's read
    side and closed on exit -- so a result write in this process waits
    for it rather than failing it (connection.WAREHOUSE_LOCK). `threads`
    caps DuckDB's for a caller sharing the machine with a sweep."""
    from engine.warehouse.connection import WAREHOUSE_LOCK

    with WAREHOUSE_LOCK.reading():
        con = _connect(warehouse_root(), threads=threads, errors=errors)
        try:
            yield con
        finally:
            if con is not None:
                con.close()


def available_tickers() -> set[str]:
    """Every ticker with at least one bar in the warehouse right now.

    Replaces `{t for t in KNOWN_DATA if Path(KNOWN_DATA[t]).exists()}`.
    Empty when the warehouse is absent or empty -- a normal state (a
    fresh checkout, a fund fetched but never ingested), not an error.
    """
    with _reading() as con:
        if con is None:
            return set()
        try:
            return {row[0] for row in con.execute("SELECT DISTINCT ticker FROM ohlcv").fetchall()}
        except Exception:
            return set()


def row_count(ticker: str) -> int | None:
    """Bars for one ticker, or None if the warehouse or ticker is absent.

    For callers that only need a length (server/backtest.py did this
    with `pd.read_csv(path, usecols=["close"])` to avoid parsing every
    column) -- COUNT(*) over the Parquet lake's row-group metadata does
    not need to read the data at all.
    """
    with _reading() as con:
        if con is None:
            return None
        try:
            (count,) = con.execute(
                "SELECT COUNT(*) FROM ohlcv WHERE ticker = ?", [ticker]
            ).fetchone()
        except Exception:
            return None
    return int(count) if count else None


def load_frame(ticker: str, since: pd.Timestamp | None = None) -> pd.DataFrame:
    """One ticker's full bar history, shaped exactly like the old

        pd.read_csv(KNOWN_DATA[ticker], parse_dates=["timestamp"]).set_index("timestamp")

    -- a UTC tz-aware DatetimeIndex named "timestamp", ascending,
    columns open/high/low/close/volume (float64 x4, int64). Every
    existing caller applies its own date-window and bar-cap AFTER
    loading (server/backtest.py's `window()`); this deliberately does
    not duplicate that logic, so there is one definition of "windowed"
    rather than two that could drift.

    Empty (same columns, zero rows) for an unknown ticker or an absent
    warehouse, never an exception -- callers gate on
    `available_tickers()` first for the "no data at all" case, exactly
    as they gated on file-existence before; this only has to behave
    sanely if that gate is skipped.

    `since` (a tz-aware instant) keeps only the bars at or after it, for a
    caller that needs the last few sessions and not the decade before them
    (tools/score_risk_reports.py's nightly closes).
    """
    sql = "SELECT timestamp, open, high, low, close, volume FROM ohlcv WHERE ticker = ?"
    params: list[Any] = [ticker]
    if since is not None:
        sql += " AND timestamp >= ?"
        params.append(pd.Timestamp(since).tz_convert("UTC").to_pydatetime())
    with _reading() as con:
        if con is None:
            return _empty_frame()
        try:
            frame = con.execute(f"{sql} ORDER BY timestamp", params).df()
        except Exception as e:
            # Still "no data" to the caller, but never silently: a warehouse
            # whose views point at a moved directory looked exactly like an
            # empty one here.
            logger.warning(f"Could not read {ticker} bars from {warehouse_root()}: {e}")
            return _empty_frame()
    if frame.empty:
        return _empty_frame()
    return frame.set_index("timestamp")


def fingerprint(ticker: str) -> str | None:
    """A cheap, STABLE identity for one ticker's bars, or None if absent.

    For remote shards deciding whether their cached copy is current
    (server/shards.py). One aggregate scan rather than hashing a million
    rows in Python.

    IT MUST BE THE SAME ANSWER EVERY TIME, AND THE OBVIOUS VERSION WAS
    NOT. This first summed the price columns, which DuckDB aggregates in
    parallel -- and float addition is not associative, so the sum (and
    the fingerprint) changed on every single call. A shard therefore
    believed its cache was stale every time and re-downloaded ~16 MB of
    bars before each sweep; the caching this exists for never once hit.
    Caught by watching a Raspberry Pi shard download the same bars twice
    in a row. BIT_XOR over a row hash is exact, integer, and independent
    of the order rows are combined in.
    """
    with _reading() as con:
        if con is None:
            return None
        try:
            row = con.execute(
                f"SELECT {FINGERPRINT_AGGREGATE} FROM ohlcv WHERE ticker = ?", [ticker]
            ).fetchone()
        except Exception:
            return None
    if not row or not row[0]:
        return None
    return fingerprint_digest(row)


# The aggregate fingerprint() hashes, over one ticker's rows. inventory.py
# runs it GROUP BY ticker, which must give every fund the digest this would.
FINGERPRINT_AGGREGATE = (
    "COUNT(*), MIN(timestamp), MAX(timestamp), "
    "BIT_XOR(hash(timestamp, open, high, low, close, volume))"
)


def fingerprint_digest(row: tuple) -> str:
    """fingerprint()'s answer for one row of FINGERPRINT_AGGREGATE."""
    import hashlib

    return hashlib.sha256(repr(tuple(str(value) for value in row)).encode()).hexdigest()[:32]


__all__ = [
    "available_tickers",
    "fingerprint",
    "fingerprint_digest",
    "load_frame",
    "row_count",
    "warehouse_root",
]
