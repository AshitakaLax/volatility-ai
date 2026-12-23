"""The cash instrument in the live loop (CashInstrumentConfig;
LiveTradingLoop's cash-instrument methods).

Against the same fakes as test_live_trading_loop.py -- orders never fill on
their own -- and the real store, guard and fill tracking. What is pinned:
- the session's first tick invests the cash above the reserve, and the
  strategy counts the instrument as cash;
- a due buy that cash cannot cover sells the instrument and waits; the buy
  is placed on a tick after the sale has filled, never before, and one sale
  is in flight at a time;
- a lot under its cost is never sold, and a stale price places nothing;
- lots and in-flight instrument orders survive a restart, and reconciliation
  sees each order under its own symbol and side;
- a run without a cash instrument places no order in one.
"""

from __future__ import annotations

from datetime import timedelta

import pytest

from engine.core.config import BacktestConfig
from engine.data.alpaca_market_data import LiveBar
from engine.tests.test_live_trading_loop import BASE_TS, FakeBroker, FakeMarketData, make_loop
from engine.trading.tracked_orders import INSTRUMENT_BUY, INSTRUMENT_SELL, in_flight_orders

SGOV = "SGOV"


class TwoSymbolMarket(FakeMarketData):
    """The traded fund's bars as FakeMarketData keeps them, and the cash
    instrument's own latest bar."""

    def __init__(self):
        super().__init__()
        self.instrument_bar = None

    def set_instrument(self, close, ts=None):
        self.instrument_bar = LiveBar(
            timestamp=ts or BASE_TS, open=close, high=close, low=close, close=close, volume=0.0
        )

    def latest_bar(self, symbol):
        if symbol == SGOV:
            if self.instrument_bar is None:
                from engine.core.exceptions import DataValidationError

                raise DataValidationError("no SGOV bar")
            return self.instrument_bar
        return super().latest_bar(symbol)


def cash_config(**cash) -> BacktestConfig:
    return BacktestConfig.from_dict(
        {
            "strategy": {"strategy_id": "fixed", "strategy_params": {"allocation_pct": 0.05}},
            "grid": {"steps": [0.01], "profit_targets": [0.005]},
            "backtest": {"symbol": "TQQQ", "initial_cash": 100_000.0},
            "live": {
                "enabled": True,
                "paper_trading": True,
                "step": 0.01,
                "profit_target": 0.005,
                "poll_interval_seconds": 1.0,
            },
            "cash_instrument": {
                "symbol": SGOV,
                "reserve_pct": 0.02,
                "min_trade_value": 100.0,
                "slippage_bps": 0.0,
                **cash,
            },
        }
    )


@pytest.fixture
def store(tmp_path):
    from engine.core.persistence import LedgerStore

    s = LedgerStore(str(tmp_path / "ledger.db"))
    yield s
    s.close()


def _swept_loop(store, broker, market, **cash):
    """A loop whose first tick invested the spare cash, filled."""
    loop = make_loop(store, broker, market, config=cash_config(**cash))
    market.push(100.0, ts=BASE_TS)
    market.set_instrument(100.0, ts=BASE_TS)
    loop.run_once()
    [(symbol, value, cid)] = broker.buys
    assert symbol == SGOV
    assert loop.state.open_orders[cid].kind == INSTRUMENT_BUY
    broker.fill(cid, value / 100.0, 100.0)
    return loop, cid


def test_the_first_tick_invests_the_cash_above_the_reserve(store):
    broker, market = FakeBroker(), TwoSymbolMarket()
    loop, _ = _swept_loop(store, broker, market)
    assert broker.buys[0][1] == pytest.approx(98_000.0)

    market.push(100.0, ts=BASE_TS + timedelta(minutes=1))
    market.set_instrument(100.0, ts=BASE_TS + timedelta(minutes=1))
    loop.run_once()
    assert loop.holdings.shares == pytest.approx(980.0)
    assert loop.state.cash == pytest.approx(2_000.0)
    assert store.load_holdings(SGOV).shares == pytest.approx(980.0)
    assert len(broker.buys) == 1  # one rebalance a session
    report = loop.decision["cash_instrument"]
    assert report["value"] == pytest.approx(98_000.0)
    assert report["orders"] == []


def test_a_buy_cash_cannot_cover_sells_the_instrument_and_waits_for_the_fill(store):
    broker, market = FakeBroker(), TwoSymbolMarket()
    loop, _ = _swept_loop(store, broker, market)
    t = BASE_TS + timedelta(minutes=1)
    market.push(100.0, ts=t)
    market.set_instrument(100.0, ts=t)
    loop.run_once()

    # A 2% drop: the grid wants 5% of equity, the reserve holds 2%.
    t += timedelta(minutes=1)
    market.push(98.0, ts=t)
    market.set_instrument(100.0, ts=t)
    loop.run_once()
    assert [b[0] for b in broker.buys] == [SGOV]  # no TQQQ buy yet
    [(symbol, qty, limit, sale_id)] = broker.sells
    assert symbol == SGOV and limit == pytest.approx(100.0)
    sale = loop.state.open_orders[sale_id]
    assert sale.kind == INSTRUMENT_SELL and sale.purpose == "buy"
    assert "selling SGOV" in loop.decision["blocked"]

    # Not filled yet: no second sale, no buy.
    t += timedelta(minutes=1)
    market.push(97.9, ts=t)
    market.set_instrument(100.0, ts=t)
    loop.run_once()
    assert len(broker.sells) == 1
    assert [b[0] for b in broker.buys] == [SGOV]
    assert "waiting for the SGOV sale" in loop.decision["blocked"]

    # Filled: the proceeds land and this tick's decision places the buy.
    broker.fill(sale_id, qty, 100.0)
    t += timedelta(minutes=1)
    market.push(97.9, ts=t)
    market.set_instrument(100.0, ts=t)
    loop.run_once()
    assert [b[0] for b in broker.buys] == [SGOV, "TQQQ"]
    assert loop.holdings.shares == pytest.approx(980.0 - qty)
    assert loop._earmark == 0.0


def test_a_lot_under_cost_is_never_sold_for_a_buy(store):
    broker, market = FakeBroker(), TwoSymbolMarket()
    loop, _ = _swept_loop(store, broker, market)
    t = BASE_TS + timedelta(minutes=1)
    market.push(100.0, ts=t)
    market.set_instrument(99.5, ts=t)  # a distribution: every lot under cost
    loop.run_once()
    t += timedelta(minutes=1)
    market.push(98.0, ts=t)
    market.set_instrument(99.5, ts=t)
    loop.run_once()
    assert broker.sells == []
    assert [b[0] for b in broker.buys] == [SGOV]
    assert "cannot pay for this buy" in loop.decision["blocked"]


def test_a_stale_instrument_price_places_nothing_in_it(store):
    broker, market = FakeBroker(), TwoSymbolMarket()
    loop = make_loop(store, broker, market, config=cash_config())
    market.push(100.0, ts=BASE_TS)
    market.set_instrument(100.0, ts=BASE_TS - timedelta(hours=5))
    loop.run_once()
    assert broker.buys == []
    assert "too old" in loop.decision["cash_instrument"]["note"]


def test_lots_and_orders_in_flight_survive_a_restart(store):
    broker, market = FakeBroker(), TwoSymbolMarket()
    loop, _ = _swept_loop(store, broker, market)
    t = BASE_TS + timedelta(minutes=1)
    market.push(100.0, ts=t)
    market.set_instrument(100.0, ts=t)
    loop.run_once()
    t += timedelta(minutes=1)
    market.push(98.0, ts=t)
    market.set_instrument(100.0, ts=t)
    loop.run_once()
    [(_, qty, _, sale_id)] = broker.sells

    again = make_loop(store, broker, market, config=cash_config())
    assert again.holdings.shares == pytest.approx(980.0)
    restored = again.state.open_orders[sale_id]
    assert restored.kind == INSTRUMENT_SELL and restored.symbol == SGOV
    assert restored.instrument_lots and restored.purpose == "buy"
    assert again._earmark > 0 and again._earmark_order == sale_id
    assert again._instrument_session == "2026-03-02"  # no second rebalance today

    records = in_flight_orders(store, "TQQQ")
    assert records[sale_id].symbol == SGOV and records[sale_id].side == "sell"

    broker.fill(sale_id, qty, 100.0)
    t += timedelta(minutes=1)
    market.push(97.9, ts=t)
    market.set_instrument(100.0, ts=t)
    again.run_once()
    assert again.holdings.shares == pytest.approx(980.0 - qty)
    assert store.load_holdings(SGOV).shares == pytest.approx(980.0 - qty)


def test_the_strategy_sees_the_instrument_as_cash(store):
    broker, market = FakeBroker(), TwoSymbolMarket()
    loop, _ = _swept_loop(store, broker, market)
    t = BASE_TS + timedelta(minutes=1)
    market.push(100.0, ts=t)
    market.set_instrument(101.0, ts=t)
    loop.run_once()
    bar = market.latest_bar("TQQQ")
    context = loop._build_context(bar, 100.0)
    assert context.cash == pytest.approx(2_000.0 + 980.0 * 101.0)
    assert context.equity == pytest.approx(context.cash)


def test_without_a_cash_instrument_nothing_changes(store):
    broker, market = FakeBroker(), TwoSymbolMarket()
    market.set_instrument(100.0)
    loop = make_loop(store, broker, market)
    market.push(100.0)
    loop.run_once()
    assert loop.cash_instrument is None and loop.holdings is None
    assert broker.buys == []
    assert "cash_instrument" not in (loop.decision or {})


def test_the_journals_readers_see_the_funds_trades_not_the_instruments(tmp_path):
    from engine.trading.control_inbox import ControlInbox

    now = BASE_TS.timestamp()
    inbox = ControlInbox(tmp_path, clock=lambda: now)
    inbox.record_fill({"t": now, "side": "buy", "lot": "a", "qty": 1.0})
    inbox.record_fill(
        {"t": now + 1, "side": "buy", "lot": "c", "qty": 9.0, "purpose": "cash_instrument"}
    )
    assert [row["lot"] for row in inbox.fills()] == ["a"]
    assert [row["lot"] for row in inbox.fills(cash_instrument=True)] == ["a", "c"]
