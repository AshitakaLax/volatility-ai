"""The live loop against an exchange that fills when and how it likes.

Hand-written tests pin the cases someone thought of. Here a seeded exchange
fills orders late, in pieces and at moving prices, refuses some, is slow to
cancel others, cannot be reached now and then, and the process is killed at
random writes, or with an order taken and not yet answered, and rebuilt from
its store. A strategy buys, retargets and cuts
at random. What must always hold:

- the ledger's shares are the exchange's, less fills not booked yet;
- once nothing is in flight, the ledger's cash is the exchange's too;
- no two open lots share an id, and no order spends cash the account does not
  have (or, under T+1, that has not settled) or sells shares it does not hold;
- a sale below cost is only ever a signal exit;
- a rebuilt loop is the loop that was killed: same lots, same order, same cash;
- startup reconciliation never halts on any of it.
"""

from __future__ import annotations

import dataclasses
import random
from datetime import timedelta

import pytest

from engine.core.config import CashInstrumentConfig
from engine.core.exceptions import BrokerUnavailableError, OrderRefusedError
from engine.core.exit_policy import ExitOrder
from engine.core.persistence import LedgerStore
from engine.core.sizing import SizingStrategy
from engine.data.alpaca_market_data import LiveBar
from engine.execution.order_lifecycle import map_broker_status
from engine.execution.reconciliation import BrokerSnapshot, Reconciler
from engine.tests.test_live_trading_loop import (
    BASE_TS,
    FakeBrokerOrder,
    FakeMarketData,
    make_config,
    make_loop,
)
from engine.trading.tracked_orders import INSTRUMENT_BUY, in_flight_orders

CASH = 100_000.0
FUND, PARKED = "TQQQ", "SGOV"  # the traded fund, and one idle cash may sit in


class Killed(BaseException):
    """The process dies here. Not an Exception: nothing may handle it."""


class Exchange:
    """An account that is the truth: its cash and shares change only by the
    fills it makes, and it notes anything asked of it that it could not honour."""

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng
        self.prices = {FUND: 100.0, PARKED: 100.0}
        self.cash, self.shares = CASH, {FUND: 0.0, PARKED: 0.0}
        self.unsettled = 0.0  # today's sales, under T+1
        self.t_plus_1 = False
        self.orders: dict[str, FakeBrokerOrder] = {}
        self.book: dict[str, dict] = {}
        self.symbols: dict[str, str] = {}
        self.wrongs: list[str] = []
        self.asked: set[tuple[str, str]] = set()
        self.deadly = False  # the process dies before it hears an order was taken

    # -- what the loop calls

    def _reached(self) -> None:
        if self.rng.random() < 0.02:
            raise BrokerUnavailableError("the line is down")

    def submit_buy(self, symbol, trade_value, client_order_id=None, limit_price=None):
        self._reached()
        if self.rng.random() < 0.05:
            raise OrderRefusedError("not this one")
        held = sum(o["left"] for o in self.book.values() if o["side"] == "buy")
        if trade_value > self.cash - self.unsettled - held + 0.01:
            self.wrongs.append(
                f"bought ${trade_value:.2f} with ${self.cash:.2f}, ${held:.2f} of it spoken for "
                f"and ${self.unsettled:.2f} not settled"
            )
        return self._place(symbol, "buy", trade_value, None, client_order_id)

    def submit_sell(self, symbol, qty, target_price, client_order_id=None):
        self._reached()
        if self.rng.random() < 0.05:
            raise OrderRefusedError("nor this")
        offers = [o for o in self.book.values() if (o["symbol"], o["side"]) == (symbol, "sell")]
        selling, held = sum(o["left"] for o in offers), self.shares[symbol]
        if qty > held - selling + 1e-6:
            self.wrongs.append(f"sold {qty} of {held} {symbol}, {selling} already on offer")
        return self._place(symbol, "sell", qty, target_price, client_order_id)

    def get_order_by_client_id(self, client_order_id):
        self._reached()
        return self.orders.get(client_order_id)

    def cancel_order(self, client_order_id):
        self._reached()
        self.book.get(client_order_id, {})["cancelling"] = True

    def snapshot(self) -> BrokerSnapshot:
        return BrokerSnapshot(
            positions={k: v for k, v in self.shares.items() if abs(v) > 1e-9},
            orders={
                cid: {
                    "state": map_broker_status(order.status),
                    "filled_qty": float(order.filled_qty),
                    "avg_fill_price": float(order.filled_avg_price),
                    "symbol": self.symbols[cid],
                }
                for cid, order in self.orders.items()
            },
            cash=self.cash,
            prices=dict(self.prices),
        )

    # -- what the world does

    def _place(self, symbol, side, left, limit, cid):
        """`left` is dollars for a buy, which names no shares, else shares."""
        assert cid not in self.orders, "the same decision was sent twice"
        self.asked.add((symbol, side))
        self.symbols[cid] = symbol
        self.orders[cid] = FakeBrokerOrder(f"x{len(self.orders)}", cid)
        self.book[cid] = {
            "symbol": symbol,
            "side": side,
            "left": left,
            "limit": limit,
            "paid": 0.0,
        }
        if self.deadly and self.rng.random() < 0.5:
            raise Killed
        return self.orders[cid]

    def move(self, **prices: float) -> None:
        self.prices = prices
        for cid, entry in list(self.book.items()):
            order, price = self.orders[cid], prices[entry["symbol"]]
            fills = entry["limit"] is None or price >= entry["limit"]
            if fills and self.rng.random() < 0.6:
                part = entry["left"] if self.rng.random() < 0.5 else entry["left"] * 0.4
                entry["left"] -= part
                buying = entry["side"] == "buy"
                qty, sign = (part / price, 1) if buying else (part, -1)
                if not buying and self.t_plus_1:
                    self.unsettled += qty * price
                self.shares[entry["symbol"]] += sign * qty
                self.cash -= sign * qty * price
                entry["paid"] += qty * price
                order.filled_qty = float(order.filled_qty) + qty
                order.filled_avg_price = entry["paid"] / order.filled_qty
                order.status = "partially_filled"
            if entry["left"] <= 1e-9:
                order.status = "filled"
            elif entry.get("cancelling") and self.rng.random() < 0.7:
                order.status = "canceled"
            else:
                continue
            del self.book[cid]


class Chaos(SizingStrategy):
    """Buys, moves targets and cuts lots at random, partly and wholly."""

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    def record_tick(self, context):
        pass

    def _grid_trigger_level(self, context, last_buy_price, step):
        return 1e9 if self.rng.random() < 0.5 else 0.0

    def calculate_trade_value(self, context):
        return context.equity * self.rng.choice((0.02, 0.1, 0.45, 0.9))

    def adjust_profit_target(self, lot, context):
        return self.rng.choice((0.001, 0.01, 0.05)) if self.rng.random() < 0.1 else None

    def lots_to_liquidate(self, open_lots, context):
        if self.rng.random() > 0.12:
            return []
        chosen = self.rng.sample(open_lots, self.rng.randint(0, len(open_lots)))
        return [
            lot if self.rng.random() < 0.5 else ExitOrder(lot, lot.shares * 0.3) for lot in chosen
        ]


class MortalStore(LedgerStore):
    """Dies just before one of its writes, when told to."""

    fuse: int | None = None

    def _transaction(self):
        if self.fuse is not None:
            self.fuse -= 1
            if self.fuse < 0:
                raise Killed
        return super()._transaction()


def _book(loop) -> list[tuple]:
    return [
        (lot.order_id, pytest.approx(lot.shares, abs=1e-6), lot.buy_price, lot.target_sell_price)
        for lot in loop.ledger.open_lots
    ]


def _unbooked(loop, exchange, symbol) -> float:
    """Shares of `symbol` the exchange has filled on tracked orders and the
    loop has not heard of: bought ones count up, sold ones down."""
    gap = 0.0
    for cid, tracked in loop.state.open_orders.items():
        if (tracked.symbol or FUND) != symbol or cid not in exchange.orders:
            continue  # the last: written down by a process that died sending it
        missing = float(exchange.orders[cid].filled_qty) - float(tracked.tracker.cumulative_qty)
        gap += missing if tracked.kind in ("buy", INSTRUMENT_BUY) else -missing
    return gap


class Market(FakeMarketData):
    """Two funds' bars: the traded one's, and the parking fund's latest."""

    parked = None

    def latest_bar(self, symbol):
        if symbol != PARKED:
            return super().latest_bar(symbol)
        when, price = self.parked
        return LiveBar(timestamp=when, open=price, high=price, low=price, close=price, volume=0.0)


def _life(
    tmp_path,
    seed: int,
    *,
    kills: bool,
    t_plus_1: bool = False,
    parks: bool = False,
    ticks: int = 160,
) -> None:
    rng = random.Random(seed)
    exchange, market = Exchange(rng), Market()
    config = make_config(profit_target=0.01)
    if parks:
        parking = CashInstrumentConfig(symbol=PARKED, min_trade_value=100.0, slippage_bps=1.0)
        config = dataclasses.replace(config, cash_instrument=parking)
    object.__setattr__(config.execution, "allow_signal_exit", True)
    if t_plus_1:
        exchange.t_plus_1 = True
        object.__setattr__(config.execution, "settlement_days", 1)
    sales: list[dict] = []
    path = str(tmp_path / f"life{seed}.db")

    def born():
        store = MortalStore(path)
        # As a real start does: nothing here is a difference a human must see.
        # (A cent of tolerance: sums of the same fills in another order.)
        report = Reconciler(store, auto_reconcile_usd=0.01).reconcile(
            exchange.snapshot(), local_orders=in_flight_orders(store, FUND)
        )
        assert report.ready, f"seed {seed}: {report.diagnostic()}"
        return store, make_loop(
            store,
            exchange,
            market,
            config=config,
            strategy=Chaos(rng),
            fill_listener=lambda f: sales.append(f) if f["side"] == "sell" else None,
        )

    market.push(100.0, ts=BASE_TS)
    market.parked = (BASE_TS, 100.0)
    store, loop = born()
    now = BASE_TS
    for tick in range(1, ticks + 1):
        now += timedelta(minutes=1)
        if rng.random() < 0.04:  # the next day: what was sold has settled
            now += timedelta(days=1)
            exchange.unsettled = 0.0
        price = max(20.0, exchange.prices[FUND] * (1 + rng.gauss(0, 0.006)))
        parked = exchange.prices[PARKED] * (1 + rng.gauss(0.00002, 0.0002))
        exchange.move(**{FUND: price, PARKED: parked})
        market.push(price, ts=now)
        market.parked = (now, parked)
        killed = False
        if kills and rng.random() < 0.15:
            if rng.random() < 0.5:
                store.fuse = rng.randint(0, 15)
            else:
                exchange.deadly = True
        try:
            loop.run_forever(max_ticks=1)
        except Killed:
            killed = True
        store.fuse, exchange.deadly = None, False
        if killed or (kills and rng.random() < 0.15):
            was = _book(loop), loop.state.cash
            store.close()
            store, loop = born()
            if not killed:  # between ticks, the rebuilt loop is the one it replaces
                now_is = [(i, float(n.expected), b, t) for i, n, b, t in _book(loop)]
                assert (now_is, loop.state.cash) == was
        where = f"seed {seed}, tick {tick}"
        ids = [lot.order_id for lot in loop.ledger.open_lots]
        assert len(ids) == len(set(ids)), f"{where}: two open lots share an id"
        assert exchange.wrongs == [], where
        held = loop.ledger.total_open_shares + _unbooked(loop, exchange, FUND)
        assert held == pytest.approx(exchange.shares[FUND], abs=1e-6), where
        if parks:
            held = loop.holdings.shares + _unbooked(loop, exchange, PARKED)
            assert held == pytest.approx(exchange.shares[PARKED], abs=1e-6), where
        if not loop.state.open_orders:
            assert loop.state.cash == pytest.approx(exchange.cash, abs=0.01), where
    for sale in sales:
        if sale["reason"] != "signal_exit":
            assert sale["pnl"] >= -1e-6, sale
    if parks:
        assert (PARKED, "buy") in exchange.asked, "idle cash was never parked"
    store.close()


@pytest.mark.parametrize("seed", range(30))
def test_the_books_are_the_exchanges_whatever_it_does(tmp_path, seed):
    _life(tmp_path, seed, kills=False)


@pytest.mark.parametrize("seed", range(100, 140))
def test_and_still_are_when_the_process_is_killed(tmp_path, seed):
    _life(tmp_path, seed, kills=True)


@pytest.mark.parametrize("seed", range(200, 230))
def test_and_when_sales_settle_the_next_day(tmp_path, seed):
    _life(tmp_path, seed, kills=True, t_plus_1=True)


@pytest.mark.parametrize("seed", range(300, 330))
def test_and_when_idle_cash_is_parked_in_a_second_fund(tmp_path, seed):
    _life(tmp_path, seed, kills=True, parks=True)
