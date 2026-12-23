"""Lots of an instrument the grid does not trade.

Today that is the cash instrument (config.CashInstrumentConfig): a T-bill
ETF holding the book's idle cash. It is the first piece of a book that holds
more than one instrument (engine/roadmap.md item 1).

The grid's own AssetLotLedger is not reused, on purpose. Its lots carry a
profit target, a target sell price, partial-harvest accounting and an
incremental share total that the backtest marks every bar for a single
symbol. None of that means anything for cash parked in a T-bill fund, and a
second symbol in that ledger would break `total_open_shares`, which every
caller reads as "shares of the traded fund".

What is shared is the cost basis. A HoldingLot's buy_price is the per-share
cost with the buy's costs folded in, exactly as a grid Lot's is, so
engine/trading/no_loss_guard.py checks a sale of either one the same way.

Pure state, no I/O. Layer 0: imports nothing outside engine.core.
"""

from __future__ import annotations

from dataclasses import dataclass

from engine.core.ledger import SHARE_EPSILON


@dataclass(eq=False)
class HoldingLot:
    """One purchase of the instrument.

    eq=False for the reason Lot gives: two purchases at the same price and
    size are different lots, and selling one must not touch the other.
    """

    lot_id: str
    symbol: str
    # Per-share cost basis with the buy's costs folded in.
    buy_price: float
    shares: float


class InstrumentHoldings:
    """The open lots of one instrument, oldest first, and what selling them
    has realised so far."""

    def __init__(self, symbol: str) -> None:
        self.symbol = symbol
        self.lots: list[HoldingLot] = []
        self._shares = 0.0
        self._next_id = 0
        self.realized_pnl = 0.0
        self.buy_count = 0
        self.sell_count = 0

    @property
    def shares(self) -> float:
        """Total open shares, kept as a running sum: the backtest reads it
        every bar to mark the book."""
        return self._shares

    @property
    def cost(self) -> float:
        """What the open shares cost, buy costs included."""
        return sum(lot.buy_price * lot.shares for lot in self.lots)

    def value(self, price: float) -> float:
        """The open shares marked at `price`."""
        return self._shares * price if self._shares > 0.0 else 0.0

    def buy(self, buy_price: float, shares: float, lot_id: str | None = None) -> HoldingLot:
        """Record a confirmed purchase as a new, youngest lot."""
        if shares <= 0:
            raise ValueError(f"shares must be positive, got {shares}")
        if buy_price <= 0:
            raise ValueError(f"buy_price must be positive, got {buy_price}")
        if lot_id is None:
            self._next_id += 1
            lot_id = f"{self.symbol}-{self._next_id}"
        lot = HoldingLot(lot_id=lot_id, symbol=self.symbol, buy_price=buy_price, shares=shares)
        self.lots.append(lot)
        self._shares += shares
        self.buy_count += 1
        return lot

    def sell(self, lot: HoldingLot, shares: float, net_proceeds: float) -> None:
        """Record a confirmed sale of `shares` from `lot` that brought in
        `net_proceeds` after costs. The lot keeps its cost basis per share;
        it closes when nothing is left of it."""
        if not any(held is lot for held in self.lots):
            raise ValueError(f"lot {lot.lot_id!r} is not an open lot of {self.symbol}")
        if shares <= 0:
            raise ValueError(f"shares must be positive, got {shares}")
        if shares > lot.shares + SHARE_EPSILON:
            raise ValueError(
                f"cannot sell {shares} shares of lot {lot.lot_id!r}, which holds {lot.shares}"
            )
        sold = min(shares, lot.shares)
        self.realized_pnl += net_proceeds - lot.buy_price * sold
        lot.shares -= sold
        self._shares -= sold
        if lot.shares <= SHARE_EPSILON:
            self.lots = [held for held in self.lots if held is not lot]
        if not self.lots:
            self._shares = 0.0  # float residue only
        self.sell_count += 1

    def adjust(self, delta: float) -> list[HoldingLot]:
        """Move the open shares by DELTA to agree with the broker's count: the
        reconciliation of a difference too small to halt for, exactly as
        AssetLotLedger.adjust_open_shares does for the grid's lots.

        Newest lot first: a positive delta joins the newest lot at its cost,
        a negative one comes off the newest lots, closing any it empties. No
        sale or cash movement is recorded. Returns the lots changed (an
        emptied one with shares 0.0). Raises ValueError when there is no
        open lot, or less than a negative delta takes."""
        if not self.lots:
            raise ValueError(f"No open {self.symbol} lot to adjust")
        if delta < 0 and -delta > self._shares + SHARE_EPSILON:
            raise ValueError(f"{self.symbol}'s lots hold less than the {-delta:g} shares to remove")
        if delta > 0:
            self.lots[-1].shares += delta
            self._shares += delta
            return [self.lots[-1]]
        changed: list[HoldingLot] = []
        remaining = -delta
        for lot in reversed(list(self.lots)):
            if remaining <= 0:
                break
            take = min(lot.shares, remaining)
            lot.shares -= take
            self._shares -= take
            remaining -= take
            if lot.shares <= SHARE_EPSILON:
                lot.shares = 0.0
                self.lots = [held for held in self.lots if held is not lot]
            changed.append(lot)
        if not self.lots:
            self._shares = 0.0
        return changed

    def is_open(self, lot: HoldingLot) -> bool:
        """Whether `lot` is still one of the open lots."""
        return any(held is lot for held in self.lots)
