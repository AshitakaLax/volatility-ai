"""
An order the live loop has in flight, and the durable form it survives a
restart in.

LiveTradingLoop owns the table of them: written before an order is sent
(_place), changed with each fill booked, and gone once the venue reports the
order over. Startup reconciliation reads the same table (in_flight_orders).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field

from engine.execution.fill_accounting import FillTracker
from engine.execution.order_lifecycle import OrderRecord, OrderState
from engine.trading.no_loss_guard import SellReason

# The order kinds of the cash instrument (CashInstrumentConfig).
INSTRUMENT_BUY = "instrument_buy"
INSTRUMENT_SELL = "instrument_sell"

# Where the table is kept (ledger_meta).
META_OPEN_ORDERS = "live.open_orders"


@dataclass
class TrackedOrder:
    """One in-flight order and its cumulative-fill state.

    Holds a FillTracker rather than a running total: the broker reports
    cumulative figures, and converting them to increments is Task 7.2's
    job, not something to re-derive here.
    """

    client_order_id: str
    kind: str  # "buy" or "sell"
    tracker: FillTracker
    lot_order_id: str | None = None
    trigger_price: float = 0.0
    profit_target: float = 0.0
    # A BUY's tag for the lot it opens (SizingStrategy.next_lot_tag), taken
    # when the buy was decided -- the fill arrives ticks later, when the
    # strategy's state has moved on.
    entry_tag: str | None = None
    # WHY the sell was submitted, carried from submission to fill.
    # Unlike the backtest, live splits those into two ticks: the guard
    # runs in _apply_sell_fill, long after _maybe_sell decided. Without
    # this field the fill handler cannot tell a harvest from a signal
    # exit, would refuse to book the loss, and would leave a position
    # the broker has already sold still open in our ledger -- the exact
    # divergence reconciliation exists to catch, manufactured by us.
    sell_reason: SellReason = SellReason.PROFIT_TARGET
    # A SIGNAL EXIT sells many lots in ONE order (_submit_exit): their ids,
    # in the order fills are allocated to them. Empty for every other order.
    exit_lot_ids: tuple[str, ...] = ()
    # The shares still to sell of each of those lots, aligned with
    # exit_lot_ids and reduced as fills are allocated: a partial exit asks
    # for part of a lot. Empty means every lot whole, which is what every
    # exit persisted before partial exits existed asked for.
    exit_lot_qtys: list[float] = field(default_factory=list)
    # The bar it was submitted on, and whether a cancel has been asked: an
    # exit still resting on a later bar is cancelled and re-offered.
    submitted_bar: str | None = None
    cancel_requested: bool = False
    # On the venue's windows (module docstring): the window it was placed in,
    # when, its limit and size, when it must be gone by, the dollars a resting
    # buy holds back from buying power, and why a cancel was asked.
    session: str | None = None
    submitted_at: str | None = None
    expires_at: str | None = None
    limit_price: float | None = None
    qty: float | None = None
    reserve: float = 0.0
    cancel_reason: str | None = None
    # A cash-instrument order (INSTRUMENT_BUY / INSTRUMENT_SELL) names its
    # own symbol; None is the traded fund's. A sale lists the lots it sells,
    # [lot_id, shares still to fill], oldest first.
    symbol: str | None = None
    instrument_lots: list = field(default_factory=list)
    # What the sale is for: "buy" (a due grid buy waits for it) or "reserve".
    purpose: str | None = None
    # False from the moment it is written down until the broker's answer (_place).
    # One restored False may or may not exist: the broker is asked, by its id.
    confirmed: bool = True

    @property
    def lot_ids(self) -> tuple[str, ...]:
        """Every lot this order sells."""
        if self.exit_lot_ids:
            return self.exit_lot_ids
        return (self.lot_order_id,) if self.lot_order_id is not None else ()

    def to_dict(self) -> dict:
        """Durable form, INCLUDING the tracker's cumulative counters.

        The counters are the whole point. A restart that rebuilt this
        table with fresh FillTrackers would read the broker's CUMULATIVE
        figures against a zero baseline and book the entire fill again
        as a new increment -- double-counting an execution that was
        already applied. That is worse than the state it replaces, so
        cumulative_qty and cumulative_notional travel with the order.
        """
        return {
            "client_order_id": self.client_order_id,
            "kind": self.kind,
            "lot_order_id": self.lot_order_id,
            "trigger_price": self.trigger_price,
            "profit_target": self.profit_target,
            "entry_tag": self.entry_tag,
            "sell_reason": str(self.sell_reason),
            "exit_lot_ids": list(self.exit_lot_ids),
            "exit_lot_qtys": list(self.exit_lot_qtys),
            "submitted_bar": self.submitted_bar,
            "cancel_requested": self.cancel_requested,
            "session": self.session,
            "submitted_at": self.submitted_at,
            "expires_at": self.expires_at,
            "limit_price": self.limit_price,
            "qty": self.qty,
            "reserve": self.reserve,
            "cancel_reason": self.cancel_reason,
            **({} if self.confirmed else {"confirmed": False}),
            **(
                {
                    "symbol": self.symbol,
                    "instrument_lots": [list(entry) for entry in self.instrument_lots],
                    "purpose": self.purpose,
                }
                if self.symbol is not None
                else {}
            ),
            "cumulative_qty": self.tracker.cumulative_qty,
            "cumulative_notional": self.tracker.cumulative_notional,
        }

    @classmethod
    def from_dict(cls, raw: dict) -> TrackedOrder:
        """Rebuild one tracked order, restoring the tracker's baseline."""
        tracker = FillTracker(raw["client_order_id"])
        tracker.restore(float(raw["cumulative_qty"]), float(raw["cumulative_notional"]))
        return cls(
            client_order_id=raw["client_order_id"],
            kind=raw["kind"],
            tracker=tracker,
            lot_order_id=raw.get("lot_order_id"),
            trigger_price=float(raw.get("trigger_price", 0.0)),
            profit_target=float(raw.get("profit_target", 0.0)),
            entry_tag=raw.get("entry_tag"),
            sell_reason=SellReason(raw.get("sell_reason", SellReason.PROFIT_TARGET)),
            exit_lot_ids=tuple(raw.get("exit_lot_ids") or ()),
            exit_lot_qtys=[float(q) for q in raw.get("exit_lot_qtys") or ()],
            submitted_bar=raw.get("submitted_bar"),
            cancel_requested=bool(raw.get("cancel_requested", False)),
            session=raw.get("session"),
            submitted_at=raw.get("submitted_at"),
            expires_at=raw.get("expires_at"),
            limit_price=raw.get("limit_price"),
            qty=raw.get("qty"),
            reserve=float(raw.get("reserve") or 0.0),
            cancel_reason=raw.get("cancel_reason"),
            symbol=raw.get("symbol"),
            instrument_lots=[
                [str(lot_id), float(qty)] for lot_id, qty in raw.get("instrument_lots") or ()
            ],
            purpose=raw.get("purpose"),
            confirmed=bool(raw.get("confirmed", True)),
        )


def in_flight_orders(store, symbol: str) -> dict:
    """The orders a store holds as still in flight, as startup reconciliation
    reads them ({client_order_id: OrderRecord}): what they had filled when
    the last process stopped, and their side.

    With them a fill the broker confirmed after that process stopped, under
    our own client order id, is explained rather than halting as a position
    nobody booked; the loop books it from the broker at its first poll,
    before it decides anything. Unreadable state answers {}: the position
    check then halts on any gap as before, and building the loop refuses
    that state with its own explanation (_restore_open_orders).
    """
    raw = store.get_meta(META_OPEN_ORDERS)
    if raw is None:
        return {}
    try:
        tracked = [TrackedOrder.from_dict(entry) for entry in json.loads(raw)]
    except (TypeError, ValueError, KeyError):
        return {}
    records = {}
    for order in tracked:
        filled = float(order.tracker.cumulative_qty)
        records[order.client_order_id] = OrderRecord(
            client_order_id=order.client_order_id,
            # A notional buy names no shares: what it asked for is unknown
            # here, and reconciliation reads only what it filled.
            requested_qty=float(order.qty or 0.0),
            symbol=order.symbol or symbol,
            # CREATED: written down, and the broker's answer never came.
            state=(
                OrderState.PARTIALLY_FILLED
                if filled > 0
                else OrderState.SUBMITTED
                if order.confirmed
                else OrderState.CREATED
            ),
            filled_qty=filled,
            avg_fill_price=(order.tracker.cumulative_notional / filled) if filled > 0 else 0.0,
            side="buy" if order.kind in ("buy", INSTRUMENT_BUY) else "sell",
        )
    return records
