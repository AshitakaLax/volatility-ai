"""
Durable ledger persistence and crash recovery. Task 7.3 (L2).

Confirmed first (this task's own step 1) that AssetLotLedger did not
already persist to anything -- it held plain in-memory lists, with
only a docstring note deferring persistence to this task.

Canonical backend per architecture_overview.md 2.6: SQLite. JSONL,
pickle, ad-hoc files, and a second database are explicitly not
interchangeable and are not used here.

Tables implemented (2.6's canonical responsibilities). This task's
"Minimum persistence schema" requires ledger_lots, revisions, and
processed_events; those three are implemented. order_state and
audit_events also appear in 2.6's list but belong to Tasks 7.10 and
7.14 respectively -- not created here, per this task's Non-goals
("do not implement behavior belonging to another task").

    ledger_lots       -> open/closed lot state and cost basis
    revisions         -> monotonically increasing state revisions
    processed_events  -> idempotency/event application records

Durability contract:
- Every logical state transition is one SQLite transaction: the lot
  mutation AND its revision row commit together or not at all, so a
  crash cannot expose a half-written mutation to recovery.
- Every durable record carries schema_version.
- Revisions are monotonically increasing (AUTOINCREMENT, which in
  SQLite guarantees monotonicity even across deletes -- plain ROWID
  reuse does not).
- Recovery is idempotent: replaying an already-processed event id is a
  no-op, enforced by a PRIMARY KEY on processed_events.event_id, so
  the guarantee is the database's rather than the caller's.
- Correctness does not depend on WAL: journal_mode is left at SQLite's
  default and the tests pass either way.

Reconciliation (2.7 precedence) is deliberately NOT auto-resolving:
compare_with_broker reports disagreements; it never silently picks a
side, invents a fill, or rewrites cost basis.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from engine.core.exceptions import PersistenceError, ReconciliationError
from engine.core.holdings import HoldingLot, InstrumentHoldings
from engine.core.ledger import SHARE_EPSILON, AssetLotLedger, Lot

SCHEMA_VERSION = 1

_SCHEMA = """
CREATE TABLE IF NOT EXISTS ledger_lots (
    order_id          TEXT PRIMARY KEY,
    symbol            TEXT NOT NULL,
    buy_price         REAL NOT NULL,
    shares            REAL NOT NULL,
    profit_target     REAL NOT NULL,
    target_sell_price REAL NOT NULL,
    status            TEXT NOT NULL CHECK (status IN ('open', 'closed')),
    schema_version    INTEGER NOT NULL,
    revision          INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS revisions (
    revision       INTEGER PRIMARY KEY AUTOINCREMENT,
    operation      TEXT NOT NULL,
    order_id       TEXT,
    detail         TEXT,
    schema_version INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS processed_events (
    event_id       TEXT PRIMARY KEY,
    event_kind     TEXT NOT NULL,
    revision       INTEGER NOT NULL,
    schema_version INTEGER NOT NULL,
    -- Task 7.4: the broker/client order id this decision resolved to,
    -- so a replay after reconnect returns the EXISTING order rather
    -- than submitting a second one. NULL for events with no order.
    result_ref     TEXT
);

CREATE TABLE IF NOT EXISTS ledger_meta (
    key   TEXT PRIMARY KEY,
    value TEXT
);

-- Which book a lot belongs to, apart from ledger_lots so an existing ledger
-- gains it with no migration of the lots themselves. A lot with no row is
-- the current algorithm's; "legacy" is a lot an earlier algorithm bought,
-- left to exit at its own target when the algorithm was switched.
CREATE TABLE IF NOT EXISTS ledger_lot_owners (
    order_id TEXT PRIMARY KEY,
    owner    TEXT NOT NULL
);

-- What partial selling needs to survive a restart, apart from ledger_lots
-- for the same reason as ledger_lot_owners: an existing ledger gains it with
-- no migration. original_shares is the size the lot opened with (a ladder
-- reads its rung from shares / original_shares); entry_tag is what the buying
-- side said the lot is for. A lot with no row opened at its current shares,
-- untagged -- true of every lot recorded before this table existed, since
-- none could be partly sold by a strategy then.
CREATE TABLE IF NOT EXISTS ledger_lot_details (
    order_id        TEXT PRIMARY KEY,
    original_shares REAL NOT NULL,
    entry_tag       TEXT
);

-- Lots of a second instrument the grid does not trade: the cash instrument
-- (engine/core/holdings.py). Apart from ledger_lots so the grid's lots and
-- every reader of them are untouched, and an existing ledger gains it with no
-- migration. opened_revision orders them oldest first, the order they sell.
CREATE TABLE IF NOT EXISTS instrument_lots (
    lot_id          TEXT PRIMARY KEY,
    symbol          TEXT NOT NULL,
    buy_price       REAL NOT NULL,
    shares          REAL NOT NULL,
    status          TEXT NOT NULL CHECK (status IN ('open', 'closed')),
    opened_revision INTEGER NOT NULL,
    schema_version  INTEGER NOT NULL,
    revision        INTEGER NOT NULL
);
"""


@dataclass(frozen=True)
class ReconciliationReport:
    """Outcome of comparing persisted state against broker state. Never
    resolves the disagreement itself (2.7: a disagreement is not
    resolved by silently overwriting one side)."""

    agrees: bool
    local_shares: dict
    broker_shares: dict
    missing_locally: dict
    missing_at_broker: dict
    quantity_mismatches: dict

    def raise_if_mismatched(self) -> None:
        """Raise ReconciliationError if local and broker state disagree.

        Separate from the comparison itself so a caller can inspect the
        report without being forced to catch an exception.
        """
        if not self.agrees:
            raise ReconciliationError(
                "Persisted ledger state disagrees with broker positions -- "
                f"missing_locally={self.missing_locally}, missing_at_broker={self.missing_at_broker}, "
                f"quantity_mismatches={self.quantity_mismatches}. Not auto-resolving; "
                "halt affected trading and reconcile."
            )


# The trader's cash, in ledger_meta (LiveTradingLoop writes it).
LEDGER_CASH_KEY = "live.cash"


class LedgerStore:
    """SQLite-backed durable store for AssetLotLedger state.

    Owns the database only. It never mutates an AssetLotLedger in
    place; load_ledger() builds a fresh one, and callers persist
    mutations explicitly. That keeps the in-memory ledger (Task 7.2's
    owner of lot.shares) and the durable record from silently drifting
    through hidden writes.
    """

    def __init__(self, db_path: str = ":memory:"):
        """Open (creating if needed) the SQLite store and ensure its schema.

        Defaults to an in-memory database, which is convenient for tests
        but does NOT survive a restart -- pass a real path for anything
        whose state must be recoverable.
        """
        self.db_path = db_path
        self._conn = sqlite3.connect(db_path)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._joined = False  # inside a transaction: see atomic
        with self._transaction() as conn:
            conn.executescript(_SCHEMA)
            conn.execute(
                "INSERT OR IGNORE INTO ledger_meta (key, value) VALUES ('schema_version', ?)",
                (str(SCHEMA_VERSION),),
            )

    def close(self) -> None:
        """Close the underlying connection. Committed data is unaffected."""
        self._conn.close()

    def __enter__(self) -> LedgerStore:
        """Support `with LedgerStore(path) as store:`."""
        return self

    def __exit__(self, *exc) -> None:
        """Close on block exit, including on exception."""
        self.close()

    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        """One logical state transition = one atomic transaction. Opened
        inside another (atomic), it is part of that one."""
        if self._joined:
            yield self._conn
            return
        self._joined = True
        try:
            with self._conn:
                yield self._conn
        except sqlite3.Error as e:
            raise PersistenceError(f"Durable write failed and was rolled back: {e}") from e
        finally:
            self._joined = False

    @contextmanager
    def atomic(self) -> Iterator[None]:
        """Every write inside lands together or not at all: a fill is a lot,
        the cash it cost and how much of its order is booked, and a process
        killed between two of them restarts on books that never existed."""
        with self._transaction():
            yield

    # --- revisions ---

    def _next_revision(self, conn, operation: str, order_id: str | None, detail: str = "") -> int:
        """Insert a revision row and return its number.

        Takes the caller's open `conn` rather than opening its own, so
        the revision commits atomically with the mutation it describes --
        a mutation without its revision, or vice versa, must be
        impossible. Uses AUTOINCREMENT for true monotonicity: plain
        SQLite ROWIDs can be reused after a delete.
        """
        cursor = conn.execute(
            "INSERT INTO revisions (operation, order_id, detail, schema_version) VALUES (?, ?, ?, ?)",
            (operation, order_id, detail, SCHEMA_VERSION),
        )
        return cursor.lastrowid

    def current_revision(self) -> int:
        """Highest revision number recorded, or 0 if none."""
        row = self._conn.execute("SELECT COALESCE(MAX(revision), 0) AS r FROM revisions").fetchone()
        return row["r"]

    # --- lot mutations (each atomic with its revision row) ---

    def record_open_lot(self, lot: Lot) -> int:
        """Persist a newly opened lot; returns its revision number.

        INSERT OR REPLACE keyed on order_id, so re-recording the same
        lot is idempotent rather than a duplicate-key failure.
        """
        with self._transaction() as conn:
            revision = self._next_revision(conn, "open_lot", lot.order_id, f"shares={lot.shares}")
            conn.execute(
                "INSERT OR REPLACE INTO ledger_lots "
                "(order_id, symbol, buy_price, shares, profit_target, target_sell_price, status, schema_version, revision) "
                "VALUES (?, ?, ?, ?, ?, ?, 'open', ?, ?)",
                (
                    lot.order_id,
                    lot.symbol,
                    lot.buy_price,
                    lot.shares,
                    lot.profit_target,
                    lot.target_sell_price,
                    SCHEMA_VERSION,
                    revision,
                ),
            )
            # OR IGNORE: the first record of a lot is its opening size. A lot
            # re-recorded later (its target moved after part of it sold) must
            # not have its original size overwritten by what is left.
            conn.execute(
                "INSERT OR IGNORE INTO ledger_lot_details (order_id, original_shares, entry_tag) "
                "VALUES (?, ?, ?)",
                (
                    lot.order_id,
                    lot.original_shares if lot.original_shares is not None else lot.shares,
                    lot.entry_tag,
                ),
            )
            return revision

    def has_lot(self, order_id: str) -> bool:
        """Whether a lot was ever recorded under `order_id`, open or closed."""
        row = self._conn.execute(
            "SELECT 1 FROM ledger_lots WHERE order_id = ?", (order_id,)
        ).fetchone()
        return row is not None

    def record_lot_shares(self, lot: Lot, is_open: bool) -> int:
        """Persist a lot's current share count and open/closed status --
        used after a full OR partial close (Task 7.2).

        is_open is passed explicitly rather than inferred from
        lot.shares. A full close via close_lot(lot) moves the lot to
        closed_lots WITHOUT zeroing lot.shares (PerformanceAnalyzer's
        realized-P&L calculation depends on those shares surviving), so
        inferring status from the share count silently resurrected
        fully-closed lots as open on restart -- caught by the
        crash-recovery check before this was committed. The ledger, not
        the share count, is the authority on open vs closed.
        """
        status = "open" if is_open else "closed"
        with self._transaction() as conn:
            revision = self._next_revision(
                conn, "update_lot", lot.order_id, f"shares={lot.shares},status={status}"
            )
            cursor = conn.execute(
                "UPDATE ledger_lots SET shares = ?, status = ?, revision = ? WHERE order_id = ?",
                (lot.shares, status, revision, lot.order_id),
            )
            if cursor.rowcount == 0:
                raise PersistenceError(f"No persisted lot with order_id {lot.order_id!r} to update")
            return revision

    def adjust_open_shares(self, symbol: str, delta: float, reason: str = "") -> list[Lot]:
        """Move SYMBOL's persisted open lots by DELTA shares
        (AssetLotLedger.adjust_open_shares) and record it: the
        reconciliation of a difference too small to halt for. For a process
        that holds no ledger of its own yet; one that does adjusts its own
        and calls record_adjusted_lots.

        A symbol held only as a second instrument (instrument_lots) adjusts
        those lots instead (InstrumentHoldings.adjust)."""
        if symbol in self.instrument_symbols() and not any(
            lot.symbol == symbol for lot in self.load_ledger().open_lots
        ):
            holdings = self.load_holdings(symbol)
            changed = holdings.adjust(delta)
            self.record_adjusted_holdings(holdings, changed, reason)
            return changed
        ledger = self.load_ledger()
        changed = ledger.adjust_open_shares(symbol, delta)
        self.record_adjusted_lots(ledger, changed, reason)
        return changed

    def record_adjusted_lots(self, ledger: AssetLotLedger, lots: list[Lot], reason: str) -> int:
        """Persist lots AssetLotLedger.adjust_open_shares changed, each with
        an `auto_reconcile` revision naming why, in one transaction. Returns
        the last revision."""
        revision = 0
        with self._transaction() as conn:
            for lot in lots:
                status = "open" if lot in ledger.open_lots else "closed"
                revision = self._next_revision(
                    conn,
                    "auto_reconcile",
                    lot.order_id,
                    f"shares={lot.shares},status={status}: {reason}",
                )
                cursor = conn.execute(
                    "UPDATE ledger_lots SET shares = ?, status = ?, revision = ? WHERE order_id = ?",
                    (lot.shares, status, revision, lot.order_id),
                )
                if cursor.rowcount == 0:
                    raise PersistenceError(f"No persisted lot with order_id {lot.order_id!r}")
                # Shares that joined a lot joined its opening size too.
                cursor = conn.execute(
                    "UPDATE ledger_lot_details SET original_shares = ? "
                    "WHERE order_id = ? AND original_shares < ?",
                    (lot.original_shares, lot.order_id, lot.original_shares),
                )
                if cursor.rowcount == 0:
                    conn.execute(
                        "INSERT OR IGNORE INTO ledger_lot_details "
                        "(order_id, original_shares, entry_tag) VALUES (?, ?, ?)",
                        (lot.order_id, lot.original_shares, lot.entry_tag),
                    )
        return revision

    # --- a second instrument's lots (instrument_lots) ---

    def has_instrument_lot(self, lot_id: str) -> bool:
        """Whether a cash-instrument lot was ever recorded under `lot_id`."""
        row = self._conn.execute(
            "SELECT 1 FROM instrument_lots WHERE lot_id = ?", (lot_id,)
        ).fetchone()
        return row is not None

    def record_instrument_lot(self, lot: HoldingLot) -> int:
        """Persist a newly bought lot of a second instrument; returns its
        revision. Re-recording the same lot_id is refused: a second purchase
        under one id would be a double-booked fill."""
        with self._transaction() as conn:
            revision = self._next_revision(
                conn, "open_instrument_lot", lot.lot_id, f"{lot.symbol} shares={lot.shares}"
            )
            try:
                conn.execute(
                    "INSERT INTO instrument_lots (lot_id, symbol, buy_price, shares, status, "
                    "opened_revision, schema_version, revision) VALUES (?, ?, ?, ?, 'open', ?, ?, ?)",
                    (
                        lot.lot_id,
                        lot.symbol,
                        lot.buy_price,
                        lot.shares,
                        revision,
                        SCHEMA_VERSION,
                        revision,
                    ),
                )
            except sqlite3.IntegrityError as e:
                raise PersistenceError(f"Instrument lot {lot.lot_id!r} is already recorded") from e
            return revision

    def record_instrument_shares(self, lot: HoldingLot, is_open: bool, operation: str = "") -> int:
        """Persist a second instrument's lot after a sale (or an adjustment):
        its shares and open/closed status."""
        status = "open" if is_open else "closed"
        with self._transaction() as conn:
            return self._update_instrument_lot(
                conn, lot, status, operation or "update_instrument_lot", ""
            )

    def record_adjusted_holdings(
        self, holdings: InstrumentHoldings, lots: list[HoldingLot], reason: str
    ) -> int:
        """Persist the lots InstrumentHoldings.adjust changed, each with an
        `auto_reconcile` revision naming why, in one transaction."""
        revision = 0
        with self._transaction() as conn:
            for lot in lots:
                status = "open" if holdings.is_open(lot) else "closed"
                revision = self._update_instrument_lot(conn, lot, status, "auto_reconcile", reason)
        return revision

    def _update_instrument_lot(self, conn, lot: HoldingLot, status: str, operation, reason) -> int:
        detail = f"{lot.symbol} shares={lot.shares},status={status}"
        revision = self._next_revision(
            conn, operation, lot.lot_id, f"{detail}: {reason}" if reason else detail
        )
        cursor = conn.execute(
            "UPDATE instrument_lots SET shares = ?, status = ?, revision = ? WHERE lot_id = ?",
            (lot.shares, status, revision, lot.lot_id),
        )
        if cursor.rowcount == 0:
            raise PersistenceError(f"No persisted instrument lot {lot.lot_id!r} to update")
        return revision

    def load_holdings(self, symbol: str) -> InstrumentHoldings:
        """A second instrument's open lots, oldest first. Idempotent."""
        holdings = InstrumentHoldings(symbol)
        rows = self._conn.execute(
            "SELECT lot_id, buy_price, shares FROM instrument_lots "
            "WHERE symbol = ? AND status = 'open' ORDER BY opened_revision ASC",
            (symbol,),
        ).fetchall()
        for row in rows:
            holdings.lots.append(
                HoldingLot(
                    lot_id=row["lot_id"],
                    symbol=symbol,
                    buy_price=row["buy_price"],
                    shares=row["shares"],
                )
            )
        holdings._shares = sum(lot.shares for lot in holdings.lots)
        return holdings

    def instrument_symbols(self) -> set[str]:
        """Every symbol with an open lot in instrument_lots."""
        rows = self._conn.execute(
            "SELECT DISTINCT symbol FROM instrument_lots WHERE status = 'open'"
        ).fetchall()
        return {row["symbol"] for row in rows}

    def instrument_lot_price(self, symbol: str) -> float | None:
        """The dearest open lot's cost per share: what a difference is valued
        at when the broker gives no price (reconciliation's fallback)."""
        row = self._conn.execute(
            "SELECT MAX(buy_price) AS p FROM instrument_lots WHERE symbol = ? AND status = 'open'",
            (symbol,),
        ).fetchone()
        return row["p"] if row is not None else None

    def sync_lot(self, ledger: AssetLotLedger, lot: Lot) -> int:
        """Convenience wrapper deriving is_open from the ledger itself,
        so callers can't get the flag backwards."""
        return self.record_lot_shares(lot, is_open=lot in ledger.open_lots)

    # --- processed events (idempotent recovery) ---

    def has_processed(self, event_id: str) -> bool:
        """Whether this event id has already been applied (Task 4.10)."""
        row = self._conn.execute(
            "SELECT 1 FROM processed_events WHERE event_id = ?", (event_id,)
        ).fetchone()
        return row is not None

    def record_processed_event(
        self, event_id: str, event_kind: str = "event", result_ref: str | None = None
    ) -> bool:
        """Returns True if newly recorded, False if already present.
        The PRIMARY KEY makes replay a no-op at the database level, so
        idempotency doesn't depend on callers checking first."""
        with self._transaction() as conn:
            if conn.execute(
                "SELECT 1 FROM processed_events WHERE event_id = ?", (event_id,)
            ).fetchone():
                return False
            revision = self._next_revision(conn, "processed_event", None, event_id)
            conn.execute(
                "INSERT INTO processed_events (event_id, event_kind, revision, schema_version, result_ref) "
                "VALUES (?, ?, ?, ?, ?)",
                (event_id, event_kind, revision, SCHEMA_VERSION, result_ref),
            )
            return True

    def get_event_result_ref(self, event_id: str) -> str | None:
        """The broker/client order id a previously-recorded decision
        resolved to, or None if the decision is unknown."""
        row = self._conn.execute(
            "SELECT result_ref FROM processed_events WHERE event_id = ?", (event_id,)
        ).fetchone()
        return row["result_ref"] if row else None

    def set_event_result_ref(self, event_id: str, result_ref: str) -> None:
        """Attach a broker order reference to an already-claimed
        decision (claim-then-submit: the claim lands durably BEFORE the
        broker call, so a crash between the two still blocks a
        duplicate submission on restart -- it just leaves result_ref
        NULL, which recovery treats as 'submitted, outcome unknown')."""
        with self._transaction() as conn:
            self._next_revision(conn, "event_result_ref", None, f"{event_id}={result_ref}")
            cursor = conn.execute(
                "UPDATE processed_events SET result_ref = ? WHERE event_id = ?",
                (result_ref, event_id),
            )
            if cursor.rowcount == 0:
                raise PersistenceError(
                    f"No processed event with id {event_id!r} to attach a result to"
                )

    # --- recovery ---

    def load_ledger(self) -> AssetLotLedger:
        """Reconstruct an AssetLotLedger from durable state. Idempotent:
        calling it repeatedly yields equivalent ledgers and mutates
        nothing."""
        ledger = AssetLotLedger()
        rows = self._conn.execute(
            "SELECT l.*, d.original_shares AS original_shares, d.entry_tag AS entry_tag "
            "FROM ledger_lots l LEFT JOIN ledger_lot_details d ON d.order_id = l.order_id "
            # In the order they were bought. l.revision is a lot's LAST write: a
            # lot retargeted or part-sold went to the back of the queue at every
            # restart, and oldest-first sales took other lots than a backtest's.
            # A details row is written once, at opening (NULL, first: a lot from
            # before the table existed).
            "ORDER BY d.rowid ASC, l.revision ASC"
        ).fetchall()
        for row in rows:
            lot = Lot(
                order_id=row["order_id"],
                symbol=row["symbol"],
                buy_price=row["buy_price"],
                shares=row["shares"],
                profit_target=row["profit_target"],
                original_shares=row["original_shares"],
                entry_tag=row["entry_tag"],
            )
            if lot.original_shares is not None and (
                lot.shares > lot.original_shares + SHARE_EPSILON
            ):
                raise PersistenceError(
                    f"Lot {row['order_id']!r}: {lot.shares} shares open but it opened with "
                    f"{lot.original_shares}. A lot only ever shrinks."
                )
            # target_sell_price is recomputed identically by Lot.__post_init__
            # from the persisted buy_price/profit_target; assert rather than
            # trust, so a schema/logic drift surfaces loudly.
            if abs(lot.target_sell_price - row["target_sell_price"]) > 1e-9:
                raise PersistenceError(
                    f"Lot {row['order_id']!r}: persisted target_sell_price {row['target_sell_price']} "
                    f"disagrees with the value recomputed from buy_price/profit_target ({lot.target_sell_price})."
                )
            if row["status"] == "open":
                ledger.open_lots.append(lot)
            else:
                ledger.closed_lots.append(lot)
        # open_lots was populated directly rather than through
        # register_buy, so the ledger's incremental share total has not
        # seen any of it. Recompute once here; a restored ledger that
        # skipped this would mark the whole book to market as zero.
        ledger.resync_total_open_shares()
        return ledger

    def get_meta(self, key: str) -> str | None:
        """Generic durable key/value read. Added for Task 7.8's halt
        state, which must survive a restart; kept generic rather than
        adding another single-purpose accessor pair."""
        row = self._conn.execute("SELECT value FROM ledger_meta WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else None

    def set_meta(self, key: str, value: str | None) -> int:
        """Generic durable key/value write, atomic with its revision row."""
        with self._transaction() as conn:
            revision = self._next_revision(conn, "set_meta", None, f"{key}={value}")
            conn.execute(
                "INSERT OR REPLACE INTO ledger_meta (key, value) VALUES (?, ?)", (key, value)
            )
            return revision

    def lot_owners(self) -> dict[str, str]:
        """Every lot with a recorded owner, by order id."""
        rows = self._conn.execute("SELECT order_id, owner FROM ledger_lot_owners").fetchall()
        return {row["order_id"]: row["owner"] for row in rows}

    def set_lot_owners(self, order_ids: list[str], owner: str) -> int | None:
        """Record `owner` for these lots, atomic with one revision row. None
        when there was nothing to record."""
        if not order_ids:
            return None
        with self._transaction() as conn:
            revision = self._next_revision(
                conn, "lot_owners", None, f"{owner}: {len(order_ids)} lot(s)"
            )
            conn.executemany(
                "INSERT OR REPLACE INTO ledger_lot_owners (order_id, owner) VALUES (?, ?)",
                [(order_id, owner) for order_id in order_ids],
            )
            return revision

    def clear_lot_owners(self) -> int | None:
        """Forget every recorded owner: all the lots are the current algorithm's
        again. None when there was nothing recorded."""
        if not self.lot_owners():
            return None
        with self._transaction() as conn:
            revision = self._next_revision(conn, "lot_owners", None, "cleared")
            conn.execute("DELETE FROM ledger_lot_owners")
            return revision

    def load_last_buy_price(self) -> float | None:
        """The persisted grid reference price, or None if never saved.

        Needed on restart so the grid resumes from the price it last
        bought at rather than re-anchoring to whatever the market
        happens to be doing at startup.
        """
        row = self._conn.execute(
            "SELECT value FROM ledger_meta WHERE key = 'last_buy_price'"
        ).fetchone()
        return float(row["value"]) if row and row["value"] is not None else None

    def save_last_buy_price(self, price: float) -> None:
        """Persist the grid reference price, atomic with its revision."""
        with self._transaction() as conn:
            self._next_revision(conn, "last_buy_price", None, str(price))
            conn.execute(
                "INSERT OR REPLACE INTO ledger_meta (key, value) VALUES ('last_buy_price', ?)",
                (str(price),),
            )

    # --- reconciliation (2.7 precedence -- reports, never auto-resolves) ---

    def compare_with_broker(self, broker_positions: dict) -> ReconciliationReport:
        """broker_positions: {symbol: total_shares} as the broker reports
        them. Aggregates persisted OPEN lots by symbol and compares.
        Reports only -- never invents a fill or rewrites cost basis."""
        ledger = self.load_ledger()
        local: dict = {}
        for lot in ledger.open_lots:
            local[lot.symbol] = local.get(lot.symbol, 0.0) + lot.shares
        # A second instrument's lots are positions at the broker too.
        for row in self._conn.execute(
            "SELECT symbol, SUM(shares) AS shares FROM instrument_lots "
            "WHERE status = 'open' GROUP BY symbol"
        ).fetchall():
            local[row["symbol"]] = local.get(row["symbol"], 0.0) + row["shares"]

        missing_locally = {s: q for s, q in broker_positions.items() if s not in local}
        missing_at_broker = {s: q for s, q in local.items() if s not in broker_positions}
        quantity_mismatches = {
            s: {"local": local[s], "broker": broker_positions[s]}
            for s in set(local) & set(broker_positions)
            if abs(local[s] - broker_positions[s]) > SHARE_EPSILON
        }
        agrees = not (missing_locally or missing_at_broker or quantity_mismatches)
        return ReconciliationReport(
            agrees=agrees,
            local_shares=local,
            broker_shares=dict(broker_positions),
            missing_locally=missing_locally,
            missing_at_broker=missing_at_broker,
            quantity_mismatches=quantity_mismatches,
        )
