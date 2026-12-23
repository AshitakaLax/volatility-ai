"""Tests for the live trading loop.

Everything runs against fakes with no network, but against the REAL
LedgerStore, AssetLotLedger, DuplicateOrderGuard, FillTracker,
CircuitBreaker and no-loss guard -- the loop's whole job is composing
those correctly, so substituting them would test nothing.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pandas as pd
import pytest

from engine.core.config import BacktestConfig
from engine.core.exceptions import (
    BrokerUnavailableError,
    ConfigurationError,
    DataValidationError,
    OrderRefusedError,
)
from engine.core.ledger import AssetLotLedger
from engine.core.persistence import LedgerStore
from engine.core.retry_policy import AmbiguousSubmissionError
from engine.data.alpaca_market_data import LiveBar
from engine.trading.duplicate_order_guard import DecisionState
from engine.trading.live_trading_loop import LiveTradingLoop
from research.strategies.size_calculators import FixedPortfolioPercentage

BASE_TS = datetime(2026, 3, 2, 15, 0, tzinfo=UTC)


class FakeBrokerOrder:
    def __init__(self, order_id, client_order_id, status="new", filled_qty=0.0, avg=0.0):
        self.id = order_id
        self.client_order_id = client_order_id
        self.status = status
        self.filled_qty = filled_qty
        self.filled_avg_price = avg


class FakeBroker:
    """Records submissions and lets a test drive fills explicitly.

    Orders do NOT fill on their own: the asynchrony is the point, and a
    fake that filled instantly would hide every bug this design exists
    to prevent.
    """

    def __init__(self):
        self.buys = []
        self.buy_limits = []
        self.sells = []
        self.cancels = []
        self.orders = {}
        self._seq = 0

    def submit_buy(self, symbol, trade_value, client_order_id=None, limit_price=None):
        self._seq += 1
        self.buys.append((symbol, trade_value, client_order_id))
        self.buy_limits.append(limit_price)
        order = FakeBrokerOrder(f"b{self._seq}", client_order_id)
        self.orders[client_order_id] = order
        return order

    def submit_sell(self, symbol, qty, target_price, client_order_id=None):
        self._seq += 1
        self.sells.append((symbol, qty, target_price, client_order_id))
        order = FakeBrokerOrder(f"s{self._seq}", client_order_id)
        self.orders[client_order_id] = order
        return order

    def get_order_by_client_id(self, client_order_id):
        return self.orders.get(client_order_id)

    def cancel_order(self, client_order_id):
        """Records the request; the test decides when the venue confirms it."""
        self.cancels.append(client_order_id)
        return client_order_id in self.orders

    def fill(self, client_order_id, qty, price, status="filled"):
        """Drive a cumulative fill update, the way Alpaca reports them."""
        order = self.orders[client_order_id]
        order.filled_qty = qty
        order.filled_avg_price = price
        order.status = status


class FakeMarketData:
    def __init__(self, bars=None, is_open=True):
        self._bars = list(bars or [])
        self._open = is_open
        self.raise_no_data = False

    def is_open(self):
        return self._open

    def set_open(self, value):
        self._open = value

    def push(self, close, ts=None, **kw):
        self._bars.append(
            LiveBar(
                timestamp=ts or BASE_TS,
                open=kw.get("open", close),
                high=kw.get("high", close),
                low=kw.get("low", close),
                close=close,
                volume=kw.get("volume", 0.0),
            )
        )

    def latest_bar(self, symbol):
        """The most recently pushed bar -- "latest" means latest, so a
        tick that runs twice without a new push legitimately sees the
        same bar again (which is what the poll-faster-than-bars case
        looks like in production)."""
        if self.raise_no_data or not self._bars:
            raise DataValidationError("no bar")
        return self._bars[-1]


def make_config(**live_overrides):
    live = {
        "enabled": True,
        "paper_trading": True,
        "step": 0.01,
        "profit_target": 0.005,
        "poll_interval_seconds": 1.0,
    }
    live.update(live_overrides)
    return BacktestConfig.from_dict(
        {
            "strategy": {"strategy_id": "fixed", "strategy_params": {"allocation_pct": 0.05}},
            "grid": {"steps": [0.01], "profit_targets": [0.005]},
            "backtest": {"symbol": "TQQQ", "initial_cash": 100_000.0},
            "live": live,
        }
    )


@pytest.fixture
def store(tmp_path):
    s = LedgerStore(str(tmp_path / "ledger.db"))
    yield s
    s.close()


def make_loop(store, broker=None, market=None, config=None, strategy=None, **kw):
    return LiveTradingLoop(
        config=config or make_config(),
        strategy=strategy or FixedPortfolioPercentage(allocation_pct=0.05),
        broker=broker or FakeBroker(),
        market_data=market or FakeMarketData(),
        store=store,
        sleep=lambda _: None,
        **kw,
    )


# --- construction / config ---


def test_requires_a_single_live_step_and_profit_target(store):
    """The parameters real capital trades must be explicit."""
    config = make_config()
    object.__setattr__(config.live, "step", None)
    with pytest.raises(ConfigurationError, match=r"live\.step"):
        make_loop(store, config=config)


def test_refuses_to_run_when_live_is_disabled(store):
    with pytest.raises(ConfigurationError, match=r"live\.enabled"):
        make_loop(store, config=make_config(enabled=False))


def test_starts_from_configured_cash_on_a_fresh_deployment(store):
    assert make_loop(store).state.cash == 100_000.0


# --- ticks that deliberately do nothing ---


def test_closed_market_does_not_trade(store):
    broker = FakeBroker()
    market = FakeMarketData(is_open=False)
    market.push(100.0)
    outcome = make_loop(store, broker, market).run_once()
    assert outcome.acted is False
    assert outcome.reason == "market_closed"
    assert broker.buys == [] and broker.sells == []


def test_a_missing_bar_skips_the_tick_rather_than_inventing_a_price(store):
    """Routine on IEX in a quiet interval -- must never be filled in."""
    broker = FakeBroker()
    market = FakeMarketData()
    market.raise_no_data = True
    outcome = make_loop(store, broker, market).run_once()
    assert outcome.acted is False
    assert outcome.reason == "no_data"
    assert broker.buys == []


def test_a_rejected_tick_never_reaches_the_strategy(store):
    broker = FakeBroker()
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, broker, market)
    loop.run_once()  # establishes last_good_price

    market.push(-5.0)  # an impossible print
    outcome = loop.run_once()
    assert outcome.acted is False
    assert outcome.reason == "tick_rejected"
    assert broker.buys == []


# --- the buy path ---


def test_a_grid_trigger_submits_exactly_one_buy(store):
    broker = FakeBroker()
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, broker, market)
    loop.run_once()  # sets last_buy_price = 100

    market.push(98.0, ts=BASE_TS + timedelta(minutes=1))  # a 2% drop trips a 1% step
    outcome = loop.run_once()

    assert outcome.buys_submitted == 1
    assert len(broker.buys) == 1
    symbol, trade_value, cid = broker.buys[0]
    assert symbol == "TQQQ"
    assert trade_value > 0
    assert cid, "a client_order_id must be supplied for broker-side dedup"


def test_bar_volume_reaches_the_strategy_as_context_volume(store):
    """End-to-end regression for the LiveBar volume fix: a real volume
    figure on the source bar must reach the strategy's context, not the
    always-0.0 default that shipped for the whole life of this loop
    until src/alpaca_market_data.py's LiveBar gained a volume field."""
    seen = []

    class RecordingStrategy(FixedPortfolioPercentage):
        def record_tick(self, context):
            seen.append(context.volume)
            super().record_tick(context)

    market = FakeMarketData()
    market.push(100.0, volume=54321.0)
    loop = make_loop(store, market=market, strategy=RecordingStrategy(allocation_pct=0.05))
    loop.run_once()

    assert seen == [54321.0]


def test_submitting_a_buy_does_not_move_cash_until_it_fills(store):
    """Cash reflects confirmed fills only -- an in-flight order is
    deliberately invisible to sizing."""
    broker = FakeBroker()
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, broker, market)
    loop.run_once()
    market.push(98.0, ts=BASE_TS + timedelta(minutes=1))
    loop.run_once()

    assert broker.buys, "precondition: a buy was submitted"
    assert loop.state.cash == 100_000.0, "cash must not move on submission"
    assert loop.ledger.open_lots == []


def test_a_confirmed_buy_fill_opens_a_lot_and_debits_cash(store):
    broker = FakeBroker()
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, broker, market)
    loop.run_once()
    market.push(98.0, ts=BASE_TS + timedelta(minutes=1))
    loop.run_once()

    _, _trade_value, cid = broker.buys[0]
    broker.fill(cid, qty=10.0, price=98.0)

    market.push(98.0, ts=BASE_TS + timedelta(minutes=2))
    outcome = loop.run_once()

    assert outcome.fills_applied == 1
    assert len(loop.ledger.open_lots) == 1
    lot = loop.ledger.open_lots[0]
    assert lot.buy_price == 98.0, "the real fill price is the cost basis, unmodified"
    assert lot.shares == 10.0
    assert loop.state.cash == pytest.approx(100_000.0 - 980.0)


class WholeShareBroker(FakeBroker):
    """Fidelity's sizing: whole shares only, and submit_buy raises below one."""

    whole_shares = True

    def submit_buy(self, symbol, trade_value, client_order_id=None, limit_price=None):
        if trade_value < limit_price:
            raise ValueError(f"${trade_value:.2f} does not buy one whole share")
        return super().submit_buy(symbol, trade_value, client_order_id, limit_price)


def _whole_share_buy(store, allocation, **config):
    broker = WholeShareBroker()
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(
        store,
        broker,
        market,
        config=make_config(**config) if config else None,
        strategy=FixedPortfolioPercentage(allocation),
    )
    loop.run_once()
    at = BASE_TS + timedelta(minutes=1)
    market.push(98.0, ts=at)
    return loop, broker, loop.run_once(), at


def test_a_lot_under_one_whole_share_buys_one_share(store):
    """10-30: a $16 lot of RSP at $219 raised from Fidelity's submit_buy and
    aborted the loop, after the guard had claimed the decision. A whole-share
    venue's lot under one share now buys exactly one."""
    _, broker, outcome, _ = _whole_share_buy(store, 0.0001)  # $10 at $98
    assert outcome.buys_submitted == 1
    (_, value, _), limit = broker.buys[0], broker.buy_limits[0]
    assert value == limit and int(value // limit) == 1


def test_a_lot_of_a_share_or_more_is_unchanged(store):
    _, broker, outcome, _ = _whole_share_buy(store, 0.05)
    assert outcome.buys_submitted == 1 and broker.buys[0][1] > broker.buy_limits[0]


def test_one_share_the_risk_limit_refuses_is_skipped_before_the_claim(store, monkeypatch):
    from engine.trading import risk_manager as rm

    monkeypatch.setattr(
        rm.RiskManager, "clamp_trade_value", lambda self, value, *a, **k: min(value, 50.0)
    )
    loop, broker, outcome, at = _whole_share_buy(store, 0.0001)
    assert outcome.buys_submitted == 0 and broker.buys == []
    assert "over the risk limit" in loop._buy_note
    assert loop.guard.state_of(loop._decision_id("BUY", at)) is DecisionState.NEW


def test_the_same_bar_cannot_be_bought_twice(store):
    """A poll interval shorter than the bar interval re-reads the same
    bar. The decision id is derived from the bar timestamp, so the
    duplicate-order guard refuses the second submission -- this is what
    stops a fast loop from buying one signal repeatedly."""
    broker = FakeBroker()
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, broker, market)
    loop.run_once()

    repeated = LiveBar(
        timestamp=BASE_TS + timedelta(minutes=1),
        open=98.0,
        high=98.0,
        low=98.0,
        close=98.0,
    )
    market._bars = [repeated]
    loop.run_once()
    loop.run_once()
    loop.run_once()

    assert len(broker.buys) == 1, "one bar must produce at most one buy"


# --- the harvest path ---


def _loop_with_an_open_lot(store, broker, market, buy_price=98.0, qty=10.0):
    market.push(100.0)
    loop = make_loop(store, broker, market)
    loop.run_once()
    market.push(buy_price, ts=BASE_TS + timedelta(minutes=1))
    loop.run_once()
    _, _, cid = broker.buys[0]
    broker.fill(cid, qty=qty, price=buy_price)
    market.push(buy_price, ts=BASE_TS + timedelta(minutes=2))
    loop.run_once()
    return loop


def test_a_lot_reaching_its_target_is_offered_as_a_limit_sell(store):
    broker = FakeBroker()
    market = FakeMarketData()
    loop = _loop_with_an_open_lot(store, broker, market)
    lot = loop.ledger.open_lots[0]

    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=3))
    outcome = loop.run_once()

    assert outcome.sells_submitted == 1
    symbol, qty, target, _cid = broker.sells[0]
    assert symbol == "TQQQ"
    assert qty == lot.shares
    assert target == lot.target_sell_price, "the sell is offered at the lot's own target"


def test_a_lot_with_a_sell_in_flight_is_not_offered_again(store):
    """Two sell orders against one position could sell shares that no
    longer exist."""
    broker = FakeBroker()
    market = FakeMarketData()
    loop = _loop_with_an_open_lot(store, broker, market)
    lot = loop.ledger.open_lots[0]

    for i in range(3, 6):
        market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=i))
        loop.run_once()

    assert len(broker.sells) == 1


def test_a_confirmed_sell_fill_closes_the_lot_and_credits_cash(store):
    broker = FakeBroker()
    market = FakeMarketData()
    loop = _loop_with_an_open_lot(store, broker, market)
    lot = loop.ledger.open_lots[0]
    cash_before = loop.state.cash

    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=3))
    loop.run_once()
    _, qty, target, sell_cid = broker.sells[0]
    broker.fill(sell_cid, qty=qty, price=target)

    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=4))
    loop.run_once()

    assert loop.ledger.open_lots == []
    assert len(loop.ledger.closed_lots) == 1
    assert loop.state.cash == pytest.approx(cash_before + qty * target)


def test_a_sell_that_never_fills_leaves_the_lot_open(store):
    """A limit order that does not fill is the normal case, not an
    error -- the position must survive intact."""
    broker = FakeBroker()
    market = FakeMarketData()
    loop = _loop_with_an_open_lot(store, broker, market)
    lot = loop.ledger.open_lots[0]
    cash_before = loop.state.cash

    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=3))
    loop.run_once()
    _, _, _, sell_cid = broker.sells[0]
    broker.fill(sell_cid, qty=0.0, price=0.0, status="expired")

    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=4))
    loop.run_once()

    assert len(loop.ledger.open_lots) == 1, "an unfilled sell must not close the lot"
    assert loop.state.cash == pytest.approx(cash_before), "no proceeds without a fill"


def test_an_expired_sell_is_reoffered_on_a_later_tick(store):
    """DAY orders expire at the close; the lot is simply re-offered."""
    broker = FakeBroker()
    market = FakeMarketData()
    loop = _loop_with_an_open_lot(store, broker, market)
    lot = loop.ledger.open_lots[0]

    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=3))
    loop.run_once()
    _, _, _, sell_cid = broker.sells[0]
    broker.fill(sell_cid, qty=0.0, price=0.0, status="expired")

    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=4))
    loop.run_once()  # untracks the expired order
    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=5))
    loop.run_once()

    assert len(broker.sells) == 2, "the lot must be offered again after expiry"


# --- the no-loss invariant ---


def test_a_sell_below_cost_basis_is_never_booked(store):
    """The primary invariant. If a fill somehow lands below the lot's
    basis, refusing to book it keeps the position visible and
    reconcilable rather than quietly realizing a loss."""
    broker = FakeBroker()
    market = FakeMarketData()
    loop = _loop_with_an_open_lot(store, broker, market, buy_price=98.0, qty=10.0)
    lot = loop.ledger.open_lots[0]
    cash_before = loop.state.cash

    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=3))
    loop.run_once()
    _, qty, _, sell_cid = broker.sells[0]
    broker.fill(sell_cid, qty=qty, price=50.0)  # far below basis

    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=4))
    loop.run_once()

    assert loop.state.cash == cash_before, "a loss-making sell must not credit cash"
    assert len(loop.ledger.open_lots) == 1, "the lot must stay open"


def test_a_sale_the_guard_refuses_to_book_is_an_incident_for_the_paper_trial(store):
    """What engine/promotion_record.py counts as a no-loss violation: told to
    the incident listener with the order and lot, and nothing else is."""
    broker = FakeBroker()
    market = FakeMarketData()
    incidents = []
    loop = _loop_with_an_open_lot(store, broker, market, buy_price=98.0, qty=10.0)
    loop.set_listeners(incident=incidents.append)
    lot = loop.ledger.open_lots[0]
    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=3))
    loop.run_once()
    assert incidents == [], "an ordinary sell is no incident"
    _, qty, _, sell_cid = broker.sells[0]
    broker.fill(sell_cid, qty=qty, price=50.0)
    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=4))
    loop.run_once()

    (incident,) = incidents
    assert incident["kind"] == "no_loss_violations"
    assert (incident["order"], incident["lot"]) == (sell_cid, lot.order_id)
    assert isinstance(incident["t"], float) and incident["detail"]


def test_a_decision_an_earlier_process_claimed_but_never_confirmed_is_an_incident(store):
    """The crash between the guard's claim and the broker's answer: whether
    an order exists is unknown. The guard refuses to send it again, and the
    paper trial counts it as a duplicate-order incident -- once."""
    broker = FakeBroker()
    market = FakeMarketData()
    incidents = []
    market.push(100.0)
    loop = make_loop(store, broker, market, incident_listener=incidents.append)
    loop.run_once()
    buy_at = BASE_TS + timedelta(minutes=1)
    claimed = loop._decision_id("BUY", buy_at)
    store.record_processed_event(claimed, "buy_submission")  # the earlier process's claim
    market.push(98.0, ts=buy_at)
    loop.run_once()
    loop.run_once()  # the same bar read again

    assert broker.buys == [], "the guard never sends it again"
    (incident,) = incidents
    assert incident["kind"] == "duplicate_order_incidents" and incident["order"] == claimed


def test_a_failing_incident_listener_never_stops_a_tick(store):
    def broken(_incident):
        raise RuntimeError("journal unavailable")

    loop = make_loop(store, incident_listener=broken)
    loop._report_incident("no_loss_violations", "test")  # logged, not raised


def test_a_halt_never_liquidates(store):
    """A halt stops trading; it does not unwind the book.

    Renamed from test_nothing_in_this_module_can_force_a_liquidation.
    That name outlived its truth: signal exits mean a STRATEGY can now
    force one (see the signal-exit tests below). What this actually
    asserted, and still asserts, is narrower and unaffected -- the
    circuit breaker is not a liquidation trigger.
    """
    broker = FakeBroker()
    market = FakeMarketData()
    loop = _loop_with_an_open_lot(store, broker, market)
    loop.circuit_breaker.halt_for_reconciliation("test halt")

    market.push(98.0, ts=BASE_TS + timedelta(minutes=3))
    loop.run_once()

    assert broker.sells == [], "a halt must never liquidate"
    assert len(loop.ledger.open_lots) == 1


# --- the circuit breaker ---


def test_a_halt_blocks_new_buys_but_still_records_ticks(store):
    broker = FakeBroker()
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, broker, market)
    loop.run_once()
    loop.circuit_breaker.halt_for_reconciliation("test halt")

    market.push(98.0, ts=BASE_TS + timedelta(minutes=1))
    outcome = loop.run_once()

    assert outcome.acted is True, "the tick still runs"
    assert outcome.buys_submitted == 0
    assert broker.buys == []


def test_a_halted_loop_still_harvests_so_lots_stay_exitable(store):
    broker = FakeBroker()
    market = FakeMarketData()
    loop = _loop_with_an_open_lot(store, broker, market)
    lot = loop.ledger.open_lots[0]
    loop.circuit_breaker.halt_for_reconciliation("test halt")

    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=3))
    outcome = loop.run_once()

    assert outcome.sells_submitted == 1, "a halt blocks entry, not exit"


# --- durability ---


def test_state_survives_a_restart(store, tmp_path):
    """The whole point of the persistent volume: a container restart
    must not lose cash, lots, or the grid reference price."""
    broker = FakeBroker()
    market = FakeMarketData()
    loop = _loop_with_an_open_lot(store, broker, market)
    cash = loop.state.cash
    lot_id = loop.ledger.open_lots[0].order_id
    store.close()

    reopened = LedgerStore(str(tmp_path / "ledger.db"))
    try:
        revived = make_loop(reopened, FakeBroker(), FakeMarketData())
        assert revived.state.cash == pytest.approx(cash)
        assert [lot.order_id for lot in revived.ledger.open_lots] == [lot_id]
        assert revived.state.last_buy_price is not None
    finally:
        reopened.close()


# --- the runner ---


def test_run_forever_stops_when_asked(store):
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, market=market)
    loop.request_stop()
    assert loop.run_forever(max_ticks=10) == 0


def test_run_forever_honors_max_ticks(store):
    market = FakeMarketData()
    market.push(100.0)
    assert make_loop(store, market=market).run_forever(max_ticks=3) == 3


# --- an unreachable broker is waited out; an ambiguous order is not ---


def _paced_loop(store, broker, market, prices):
    """A loop whose sleep pushes the next bar, so run_forever sees a
    market that moves between ticks. Returns the loop."""
    upcoming = iter(prices)

    def next_bar(_seconds):
        step = next(upcoming, None)
        if step is not None:
            minute, price = step
            market.push(price, ts=BASE_TS + timedelta(minutes=minute))

    return LiveTradingLoop(
        config=make_config(),
        strategy=FixedPortfolioPercentage(allocation_pct=0.05),
        broker=broker,
        market_data=market,
        store=store,
        sleep=next_bar,
    )


def test_an_unavailable_broker_skips_the_tick_and_the_loop_carries_on(store):
    """Trading switched off in the browser extension, the session signed
    out, the connection dropped: none of it is a reason to stop, and the
    first order after it clears goes through."""

    class SwitchedOff(FakeBroker):
        refusals = 1

        def submit_buy(self, *args, **kwargs):
            if self.refusals:
                self.refusals -= 1
                raise BrokerUnavailableError("trading is switched off in the extension")
            return super().submit_buy(*args, **kwargs)

    broker = SwitchedOff()
    market = FakeMarketData()
    market.push(100.0)
    loop = _paced_loop(store, broker, market, [(1, 98.0), (2, 96.0)])

    assert loop.run_forever(max_ticks=3) == 3, "the refused tick did not stop the loop"
    assert len(broker.buys) == 1, "the buy after the switch came back on went through"
    assert loop.broker_unavailable is None, "cleared once a tick succeeded"


def test_a_refused_buy_is_skipped_and_the_loop_carries_on(store):
    """12-15: Alpaca refused a dip buy as a potential wash trade (one of our
    sells rested under the ask) and the loop exited, four times in ten
    minutes. The refusal skips that buy: nothing is tracked, the status names
    it, the loop runs on and the next bar's buy goes through."""

    class WashTrade(FakeBroker):
        refusals = 1

        def submit_buy(self, *args, **kwargs):
            if self.refusals:
                self.refusals -= 1
                raise OrderRefusedError("potential wash trade detected")
            return super().submit_buy(*args, **kwargs)

    broker = WashTrade()
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, broker, market)
    loop.run_once()  # reference price 100

    market.push(98.0, ts=BASE_TS + timedelta(minutes=1))
    outcome = loop.run_once()
    assert outcome.buys_submitted == 0 and broker.buys == []
    assert loop.state.open_orders == {}
    assert "wash trade" in loop.decision["blocked"]
    assert loop.broker_unavailable is None, "a refusal is not an unreachable broker"

    market.push(97.5, ts=BASE_TS + timedelta(minutes=2))
    assert loop.run_once().buys_submitted == 1, "the next bar decides afresh"
    assert len(broker.buys) == 1


def test_a_refused_sell_leaves_its_lot_to_be_offered_again(store):
    class RefusesOnce(FakeBroker):
        refusals = 1

        def submit_sell(self, *args, **kwargs):
            if self.refusals:
                self.refusals -= 1
                raise OrderRefusedError("potential wash trade detected")
            return super().submit_sell(*args, **kwargs)

    broker = RefusesOnce()
    market = FakeMarketData()
    loop = _loop_with_an_open_lot(store, broker, market)
    target = loop.ledger.open_lots[0].target_sell_price
    market.push(target + 1.0, ts=BASE_TS + timedelta(minutes=10))
    assert loop.run_once().sells_submitted == 0
    assert loop.state.sells_in_flight == set()
    market.push(target + 1.0, ts=BASE_TS + timedelta(minutes=11))
    assert loop.run_once().sells_submitted == 1


def test_a_tick_cut_short_still_persists_what_it_applied(store):
    """A fill applied early in a tick that then cannot reach the broker
    must not wait for the tick's end, which it never reaches."""
    broker = FakeBroker()
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, broker, market)
    loop.run_once()  # reference price 100
    market.push(98.0, ts=BASE_TS + timedelta(minutes=1))
    loop.run_once()  # a buy is submitted
    _, _value, cid = broker.buys[0]
    broker.fill(cid, qty=10.0, price=98.0)

    def unreachable(*_args, **_kwargs):
        raise BrokerUnavailableError("the browser extension is not connected")

    broker.submit_buy = unreachable  # the NEXT order cannot be sent
    market.push(95.0, ts=BASE_TS + timedelta(minutes=2))
    loop._sleep = lambda _seconds: None
    loop.run_forever(max_ticks=1)

    assert loop.broker_unavailable == "the browser extension is not connected"
    assert float(store.get_meta("live.cash")) == pytest.approx(100_000.0 - 980.0)


class _CountsLostDecisions(FixedPortfolioPercentage):
    """Counts the decisions the broker could not take."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.lost = 0

    def decision_not_sent(self):
        self.lost += 1


def test_a_strategy_is_told_when_the_broker_could_not_take_its_decision(store):
    """10-26: ultimate_rsp decides once a session, the extension did not
    answer that bar's preview, and the session's rebalance was lost. Only a
    failure AFTER the bar reached record_tick cost the strategy a decision."""
    broker = FakeBroker()
    market = FakeMarketData()
    market.push(100.0)
    strategy = _CountsLostDecisions(allocation_pct=0.05)
    loop = make_loop(store, broker, market, strategy=strategy)
    loop._sleep = lambda _seconds: None
    loop.run_once()  # reference price 100

    def unreachable(*_args, **_kwargs):
        raise BrokerUnavailableError("the extension did not answer")

    submit_buy, broker.submit_buy = broker.submit_buy, unreachable
    market.push(98.0, ts=BASE_TS + timedelta(minutes=1))
    loop.run_forever(max_ticks=1)
    assert loop.broker_unavailable == "the extension did not answer"
    assert strategy.lost == 1

    broker.submit_buy = submit_buy
    market.push(96.0, ts=BASE_TS + timedelta(minutes=2))
    loop.run_once()  # a buy is submitted and rests
    assert len(broker.buys) == 1

    # Before the bar reaches the strategy -- polling the resting order --
    # it has decided nothing, so there is nothing to tell it.
    def signed_out(*_args, **_kwargs):
        raise BrokerUnavailableError("signed out")

    broker.get_order_by_client_id = signed_out
    market.push(94.0, ts=BASE_TS + timedelta(minutes=3))
    loop.run_forever(max_ticks=1)
    assert loop.broker_unavailable == "signed out"
    assert strategy.lost == 1


def test_a_strategy_without_the_hook_is_unaffected_by_a_lost_decision(store):
    broker = FakeBroker()
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, broker, market)
    loop._sleep = lambda _seconds: None
    loop.run_once()

    def unreachable(*_args, **_kwargs):
        raise BrokerUnavailableError("signed out")

    broker.submit_buy = unreachable
    market.push(98.0, ts=BASE_TS + timedelta(minutes=1))
    assert loop.run_forever(max_ticks=1) == 1


def test_an_ambiguous_submission_still_halts_and_stops(store):
    """The one failure that is NOT waited out: an order that may be live."""

    class LostOrder(FakeBroker):
        def submit_buy(self, *args, **kwargs):
            raise AmbiguousSubmissionError("placeOrder timed out; the order MAY BE LIVE")

    market = FakeMarketData()
    market.push(100.0)
    loop = _paced_loop(store, LostOrder(), market, [(1, 98.0)])
    with pytest.raises(AmbiguousSubmissionError):
        loop.run_forever(max_ticks=5)
    assert loop.circuit_breaker.allows_new_buys is False


def test_a_tick_listener_hears_every_tick_and_why(store):
    """What a supervisor shows the operator: alive, and why it is or is
    not trading -- including a tick the broker could not take."""

    class SwitchedOff(FakeBroker):
        refusals = 1

        def submit_buy(self, *args, **kwargs):
            if self.refusals:
                self.refusals -= 1
                raise BrokerUnavailableError("trading is switched off in the extension")
            return super().submit_buy(*args, **kwargs)

    heard: list[dict] = []
    market = FakeMarketData()
    market.push(100.0)
    loop = _paced_loop(store, SwitchedOff(), market, [(1, 98.0), (2, 96.0)])
    loop._tick_listener = heard.append
    loop.run_forever(max_ticks=3)

    assert [tick["reason"] for tick in heard] == ["ok", "broker_unavailable", "ok"]
    assert heard[0]["acted"] is True and heard[0]["price"] == 100.0
    assert heard[1]["detail"] == "trading is switched off in the extension"
    assert all(datetime.fromisoformat(tick["at"]).tzinfo is not None for tick in heard)


def test_a_closed_market_is_heard_as_such(store):
    heard: list[dict] = []
    loop = make_loop(store, market=FakeMarketData(is_open=False), tick_listener=heard.append)
    loop.run_forever(max_ticks=2)
    assert [(tick["reason"], tick["acted"]) for tick in heard] == [("market_closed", False)] * 2


def test_a_failing_tick_listener_never_stops_the_loop(store, caplog):
    def broken(_tick):
        raise RuntimeError("the bridge went away")

    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, market=market, tick_listener=broken)
    with caplog.at_level("WARNING", logger="Optimizer"):
        assert loop.run_forever(max_ticks=2) == 2
    assert any("Tick listener failed" in record.getMessage() for record in caplog.records)


def test_an_unreachable_broker_is_logged_without_flooding(store, caplog):
    loop = make_loop(store)
    with caplog.at_level("WARNING", logger="Optimizer"):
        for _ in range(31):
            loop._note_broker_unavailable(BrokerUnavailableError("signed out"))
        loop._note_broker_unavailable(BrokerUnavailableError("tab closed"))
        loop._note_broker_available()
        loop._note_broker_available()
    lines = [record.getMessage() for record in caplog.records]
    assert sum("signed out" in line for line in lines) == 2, "the first, then every 30th"
    assert sum("tab closed" in line for line in lines) == 1, "a new reason is always said"
    assert sum("available again" in line for line in lines) == 1
    assert loop.broker_unavailable is None


def test_in_flight_settled_reports_outstanding_orders(store):
    broker = FakeBroker()
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, broker, market)
    loop.run_once()
    assert loop.in_flight_settled() is True

    market.push(98.0, ts=BASE_TS + timedelta(minutes=1))
    loop.run_once()
    assert loop.in_flight_settled() is False, "a submitted order is still in flight"


# --- a buy the session's last tick placed (2026-11-16) ---
#
# The last tick placed a buy and the loop stopped; Alpaca filled it 3 s
# later. The shutdown read only its own table, so it halted; the next
# startup compared share totals, saw shares nobody had booked, and halted
# again, every start.


def _last_tick_buys(store):
    """A first buy filled and booked, then a second placed by the last tick."""
    broker = FakeBroker()
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, broker, market)
    loop.run_once()
    market.push(98.0, ts=BASE_TS + timedelta(minutes=1))
    loop.run_once()
    first = broker.buys[0][2]
    broker.fill(first, 51.0, 98.0)
    market.push(96.0, ts=BASE_TS + timedelta(minutes=2))
    loop.run_once()
    assert len(broker.buys) == 2 and len(loop.ledger.open_lots) == 1
    return loop, broker, market, broker.buys[1][2]


def test_the_shutdown_asks_the_broker_about_a_buy_still_in_flight(store, monkeypatch):
    """On a regular-session deployment too: no venue calendar."""
    loop, broker, _, last = _last_tick_buys(store)
    assert loop.calendar is None
    assert loop.settle_in_flight() is False, "not filled yet"

    broker.fill(last, 52.0, 96.0)
    import engine.trading.live_trading_loop as module

    later = module.time.monotonic() + 10
    monkeypatch.setattr(module.time, "monotonic", lambda: later)
    assert loop.settle_in_flight() is True
    assert sum(lot.shares for lot in loop.ledger.open_lots) == pytest.approx(103.0)
    assert loop.state.cash == pytest.approx(100_000.0 - 51.0 * 98.0 - 52.0 * 96.0)


def _snapshot(broker, position):
    from engine.execution.order_lifecycle import map_broker_status
    from engine.execution.reconciliation import BrokerSnapshot

    return BrokerSnapshot(
        positions={"TQQQ": position},
        orders={
            cid: {
                "state": map_broker_status(order.status),
                "filled_qty": order.filled_qty,
                "avg_fill_price": order.filled_avg_price,
                "symbol": "TQQQ",
            }
            for cid, order in broker.orders.items()
        },
    )


def test_startup_recognises_a_fill_confirmed_after_the_last_process_stopped(store):
    from engine.execution.reconciliation import Reconciler
    from engine.trading.tracked_orders import in_flight_orders

    loop, broker, market, last = _last_tick_buys(store)
    loop.persist_state()  # the shutdown stopped without settling
    broker.fill(last, 52.0, 96.0)
    snapshot = _snapshot(broker, 103.0)

    before = Reconciler(store).reconcile(snapshot)
    assert not before.ready, "share totals alone cannot explain the unbooked fill"
    assert "POSITION_MISMATCH" in before.diagnostic()

    orders = in_flight_orders(store, "TQQQ")
    assert set(orders) == {last} and orders[last].side == "buy"
    report = Reconciler(store).reconcile(snapshot, local_orders=orders)
    assert report.ready, report.diagnostic()

    # The next process books it from the broker before it decides anything.
    restarted = make_loop(store, broker, market)
    outcome = restarted.run_once()
    assert outcome.fills_applied == 1
    assert sum(lot.shares for lot in restarted.ledger.open_lots) == pytest.approx(103.0)
    assert restarted.state.open_orders == {}


def test_startup_still_halts_on_shares_the_in_flight_fill_does_not_explain(store):
    from engine.execution.reconciliation import Reconciler
    from engine.trading.tracked_orders import in_flight_orders

    loop, broker, _, last = _last_tick_buys(store)
    loop.persist_state()
    broker.fill(last, 52.0, 96.0)
    report = Reconciler(store).reconcile(
        _snapshot(broker, 104.0), local_orders=in_flight_orders(store, "TQQQ")
    )
    assert not report.ready
    assert "POSITION_MISMATCH" in report.diagnostic()


# --- sells left resting at the close (2026-11-23) ---
#
# Limit sells resting when the regular session closed could no longer fill,
# but Alpaca expired them only 35-90 s after the close. The shutdown waited
# 30 s for its own table to empty and halted new buys over orders that were
# simply ending.


def _sell_resting(store, broker=None):
    broker = broker or FakeBroker()
    market = FakeMarketData()
    loop = _loop_with_an_open_lot(store, broker, market)
    lot = loop.ledger.open_lots[0]
    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=3))
    assert loop.run_once().sells_submitted == 1
    sell = broker.sells[0][3]
    assert set(loop.state.open_orders) == {sell}, "resting at the venue, unfilled"
    return loop, broker, lot, sell


def _later(monkeypatch, seconds):
    import engine.trading.live_trading_loop as module

    moment = module.time.monotonic() + seconds
    monkeypatch.setattr(module.time, "monotonic", lambda: moment)


def test_the_shutdown_cancels_a_sell_left_resting(store, monkeypatch):
    loop, broker, lot, sell = _sell_resting(store)

    assert loop.settle_in_flight() is False, "the venue has not confirmed yet"
    assert broker.cancels == [sell]
    assert loop.state.open_orders[sell].cancel_reason == "shutdown"

    broker.orders[sell].status = "canceled"
    _later(monkeypatch, 10)
    assert loop.settle_in_flight() is True
    assert broker.cancels == [sell], "asked once"
    assert [x.order_id for x in loop.ledger.open_lots] == [lot.order_id], "a cancel is no sale"
    assert not loop.state.sells_in_flight, "the next session offers the lot again"


def test_the_shutdown_books_a_sell_that_filled_before_its_cancel(store, monkeypatch):
    loop, broker, lot, sell = _sell_resting(store)
    assert loop.settle_in_flight() is False

    broker.fill(sell, lot.shares, lot.target_sell_price)
    _later(monkeypatch, 10)
    assert loop.settle_in_flight() is True
    assert loop.ledger.open_lots == []


class _RefusesCancels(FakeBroker):
    """A venue already ending the order: Alpaca answers 422."""

    def cancel_order(self, client_order_id):
        self.cancels.append(client_order_id)
        raise RuntimeError("order is not cancelable")


def test_a_refused_cancel_settles_when_the_venue_expires_the_order(store, monkeypatch):
    loop, broker, _, sell = _sell_resting(store, _RefusesCancels())

    assert loop.settle_in_flight() is False, "a refused cancel never raises"
    assert broker.cancels == [sell]
    broker.orders[sell].status = "expired"
    _later(monkeypatch, 10)
    assert loop.settle_in_flight() is True
    assert len(loop.ledger.open_lots) == 1


def test_a_shutdown_whose_venue_expires_its_sell_90s_later_stops_cleanly(store, monkeypatch):
    """The incident end to end: the cancel refused, the venue expiring the
    order 90 s after the shutdown began -- inside the window cli.py gives
    the lifecycle, so it stops instead of halting new buys."""
    import engine.trading.live_trading_loop as module
    from engine.trading.live_trading_loop import SHUTDOWN_SETTLE_SECONDS
    from engine.trading.risk_manager import CircuitBreaker
    from engine.trading.runtime_lifecycle import RuntimeLifecycle, RuntimeState

    loop, broker, _, sell = _sell_resting(store, _RefusesCancels())
    now = {"t": 0.0}
    monkeypatch.setattr(module.time, "monotonic", lambda: now["t"])

    def advance(seconds):
        now["t"] += seconds
        if now["t"] >= 90.0:
            broker.orders[sell].status = "expired"

    breaker = CircuitBreaker(store=store)
    lifecycle = RuntimeLifecycle(
        store=store,
        circuit_breaker=breaker,
        settle_timeout_seconds=SHUTDOWN_SETTLE_SECONDS,
        clock=lambda: now["t"],
        sleep=advance,
    )
    result = lifecycle.shutdown(
        in_flight_settled=loop.settle_in_flight, persist_state=loop.persist_state, poll_interval=1.0
    )
    assert result is RuntimeState.STOPPED
    assert breaker.allows_new_buys
    assert SHUTDOWN_SETTLE_SECONDS >= 120.0, "Alpaca took up to 90 s after the close"


def test_no_in_flight_orders_when_none_were_kept(store):
    from engine.trading.tracked_orders import in_flight_orders

    assert in_flight_orders(store, "TQQQ") == {}
    store.set_meta("live.open_orders", "not json")
    assert in_flight_orders(store, "TQQQ") == {}, "the loop refuses that state itself"


# --- signal exits, end to end through the live loop ---
#
# The backtest decides and fills within one bar; live splits that across
# ticks, so the REASON a sell was submitted has to survive the gap on
# TrackedOrder. These exercise the whole path -- _harvest submits, the
# broker fills later, _apply_sell_fill books it -- rather than asserting
# that the source contains the right function names, which is all
# engine/tests/test_signal_exit.py can do for this module.
#
# This is the path that spends real money, so the negative cases come
# first.


class _LiquidatesBelow(FixedPortfolioPercentage):
    """Asks to close every open lot once price drops under `trip`.

    A trip price rather than "always", so the setup ticks that OPEN the
    lot do not also condemn it. The first version of this had no trip
    and fired during setup, which made three tests below pass while
    measuring a bar other than the one they named.
    """

    def __init__(self, *args, trip=95.0, **kwargs):
        super().__init__(*args, **kwargs)
        self.trip = trip

    def lots_to_liquidate(self, open_lots, context):
        return list(open_lots) if context.price < self.trip else []


def _liquidating_loop(store, broker, market, *, allow, buy_price=98.0, qty=10.0):
    """An open lot, held by a strategy that wants out below 95, under a
    config that either permits signal exits or does not.

    Returns with the lot open, nothing condemned, and no sell in flight
    -- every setup tick runs at buy_price (98), above the trip.
    """
    config = make_config()
    object.__setattr__(config.execution, "allow_signal_exit", allow)
    market.push(100.0)
    loop = make_loop(
        store, broker, market, config=config, strategy=_LiquidatesBelow(allocation_pct=0.05)
    )
    loop.run_once()
    market.push(buy_price, ts=BASE_TS + timedelta(minutes=1))
    loop.run_once()
    _, _, cid = broker.buys[0]
    broker.fill(cid, qty=qty, price=buy_price)
    market.push(buy_price, ts=BASE_TS + timedelta(minutes=2))
    loop.run_once()
    assert broker.sells == [], "setup must not have condemned anything yet"
    return loop


def test_a_strategy_wanting_out_sells_nothing_without_the_config_flag(store):
    """The gate, in the place where it costs money to be wrong."""
    broker = FakeBroker()
    market = FakeMarketData()
    loop = _liquidating_loop(store, broker, market, allow=False)

    market.push(90.0, ts=BASE_TS + timedelta(minutes=3))  # well below basis
    outcome = loop.run_once()

    assert broker.sells == [], "no config flag, no signal exit"
    assert outcome.sells_submitted == 0
    assert len(loop.ledger.open_lots) == 1


def test_a_signal_exit_is_submitted_at_the_market_not_the_lot_target(store):
    """An exit resting above the market would not fill, which is the one
    outcome a 'get me out' instruction must not have."""
    broker = FakeBroker()
    market = FakeMarketData()
    loop = _liquidating_loop(store, broker, market, allow=True)
    lot = loop.ledger.open_lots[0]

    market.push(90.0, ts=BASE_TS + timedelta(minutes=3))
    outcome = loop.run_once()

    assert outcome.sells_submitted == 1
    symbol, qty, price, _cid = broker.sells[0]
    assert symbol == "TQQQ"
    assert qty == lot.shares
    buffer = loop.config.live.exit_limit_buffer
    assert price == pytest.approx(90.0 * (1 - buffer)), "through the current bar, not the target"
    assert price < lot.target_sell_price


def test_a_signal_exit_books_the_loss_that_a_harvest_would_refuse(store):
    """The end-to-end claim. The identical fill is refused as a harvest
    (test_a_sell_below_cost_basis_is_never_booked, 50.0 against a 98.0
    basis) and accepted as a signal exit -- so this pins the REASON as
    the thing that decides, not the price."""
    broker = FakeBroker()
    market = FakeMarketData()
    loop = _liquidating_loop(store, broker, market, allow=True)
    cash_before = loop.state.cash

    market.push(90.0, ts=BASE_TS + timedelta(minutes=3))
    loop.run_once()
    _, qty, _, sell_cid = broker.sells[0]
    broker.fill(sell_cid, qty=qty, price=90.0)  # 8.00/share below basis

    market.push(90.0, ts=BASE_TS + timedelta(minutes=4))
    loop.run_once()

    assert loop.ledger.open_lots == [], "the lot must actually close"
    assert loop.state.cash == pytest.approx(cash_before + qty * 90.0), (
        "proceeds credited at the real fill price, loss and all"
    )


def test_a_lot_with_a_sell_in_flight_is_not_condemned_twice(store):
    """A resting order plus a signal exit would be two sells against one
    position."""
    broker = FakeBroker()
    market = FakeMarketData()
    loop = _liquidating_loop(store, broker, market, allow=True)

    market.push(90.0, ts=BASE_TS + timedelta(minutes=3))
    loop.run_once()
    assert len(broker.sells) == 1

    market.push(89.0, ts=BASE_TS + timedelta(minutes=4))
    loop.run_once()
    assert len(broker.sells) == 1, "the in-flight lot must not be re-offered"


# --- T+N settlement, and backtest/live parity on it ---
#
# The live loop gated buys on state.cash while _simulate_single had
# switched to settled buying_power. With execution.settlement_days set,
# the backtest honoured T+1 and live spent unsettled proceeds -- trading
# more aggressively than anything simulated, in the one account type
# where that is a rule violation rather than a preference.


def _settling_loop(store, broker, market, *, days=1, buy_price=98.0, qty=10.0):
    config = make_config()
    object.__setattr__(config.execution, "settlement_days", days)
    market.push(100.0)
    loop = make_loop(store, broker, market, config=config)
    loop.run_once()
    market.push(buy_price, ts=BASE_TS + timedelta(minutes=1))
    loop.run_once()
    _, _, cid = broker.buys[0]
    broker.fill(cid, qty=qty, price=buy_price)
    market.push(buy_price, ts=BASE_TS + timedelta(minutes=2))
    loop.run_once()
    return loop


def test_sale_proceeds_are_not_spendable_on_the_day_they_land(store):
    broker = FakeBroker()
    market = FakeMarketData()
    loop = _settling_loop(store, broker, market)
    lot = loop.ledger.open_lots[0]
    before = loop.state.buying_power

    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=3))
    loop.run_once()
    _, qty, _, sell_cid = broker.sells[0]
    broker.fill(sell_cid, qty=qty, price=lot.target_sell_price)
    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=4))
    loop.run_once()

    assert loop.state.cash > before, "proceeds are equity immediately"
    assert loop.state.buying_power == pytest.approx(before), "but not spendable until they settle"


def test_proceeds_settle_on_the_next_session(store):
    broker = FakeBroker()
    market = FakeMarketData()
    loop = _settling_loop(store, broker, market)
    lot = loop.ledger.open_lots[0]

    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=3))
    loop.run_once()
    _, qty, _, sell_cid = broker.sells[0]
    broker.fill(sell_cid, qty=qty, price=lot.target_sell_price)
    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=4))
    loop.run_once()
    held = loop.state.unsettled
    assert held > 0

    market.push(lot.target_sell_price, ts=BASE_TS + timedelta(days=1))
    loop.run_once()
    assert loop.state.unsettled == 0.0
    assert loop.state.buying_power == pytest.approx(loop.state.cash)


def test_settlement_defaults_off_and_buying_power_is_just_cash(store):
    broker = FakeBroker()
    market = FakeMarketData()
    loop = _settling_loop(store, broker, market, days=0)
    assert loop.settlement_days == 0
    assert loop.state.buying_power == pytest.approx(loop.state.cash)


def test_unsettled_funds_survive_a_restart(store, tmp_path):
    """A restart that forgot them would treat unsettled money as
    spendable -- which is exactly the over-trading this models away."""
    broker = FakeBroker()
    market = FakeMarketData()
    loop = _settling_loop(store, broker, market)
    lot = loop.ledger.open_lots[0]

    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=3))
    loop.run_once()
    _, qty, _, sell_cid = broker.sells[0]
    broker.fill(sell_cid, qty=qty, price=lot.target_sell_price)
    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=4))
    loop.run_once()
    unsettled = loop.state.unsettled
    assert unsettled > 0

    config = make_config()
    object.__setattr__(config.execution, "settlement_days", 1)
    revived = make_loop(store, FakeBroker(), FakeMarketData(), config=config)
    assert revived.state.unsettled == pytest.approx(unsettled)
    assert revived.state.pending, "the maturity schedule survives too"


def test_unreadable_settlement_state_fails_safe_rather_than_to_zero(store):
    """Corrupt state must UNDER-trade, never over-trade: treat the whole
    balance as unsettled until the next session."""
    config = make_config()
    object.__setattr__(config.execution, "settlement_days", 1)
    store.set_meta("live.unsettled", "{not json")
    loop = make_loop(store, FakeBroker(), FakeMarketData(), config=config)
    assert loop.state.unsettled == pytest.approx(loop.state.cash)
    assert loop.state.buying_power == 0.0


def test_the_live_buy_gate_reads_the_same_quantity_the_backtest_does(store):
    """Source-level parity check. Both must gate on settled buying power;
    the divergence this catches was invisible because the live docstring
    still CLAIMED parity after _simulate_single had moved on."""
    import inspect

    from research.optimization.simulation import Simulation

    backtest = inspect.getsource(Simulation)
    # _maybe_buy wraps _decide_buy, which holds the gate.
    live = inspect.getsource(LiveTradingLoop._decide_buy)
    spendable = inspect.getsource(LiveTradingLoop._spendable)
    assert "state.buying_power >= trade_value" in backtest
    # Settled buying power -- less what resting buys hold back, which only a
    # deployment on its venue's windows has (a buy that can rest).
    assert "self._spendable() < trade_value" in live
    assert "power = self.state.buying_power" in spendable
    assert "self.state.cash < trade_value" not in live


def test_the_buy_carries_the_target_price_the_grid_triggered_at(store):
    """The loop must hand the broker a limit price it can use outside
    regular hours, without knowing which shape the venue will take.

    A regular-hours notional market buy ignores it; an extended-hours
    buy cannot be placed without it. Passing it unconditionally keeps
    that venue detail out of the loop.
    """
    broker = FakeBroker()
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, broker, market)
    loop.run_once()

    market.push(98.0, ts=BASE_TS + timedelta(minutes=1))
    loop.run_once()

    assert len(broker.buys) == 1, "no buy submitted; the assertion below would be vacuous"
    assert broker.buy_limits[0] == 98.0, "the limit must be the price the trigger fired at"


# --- which session the loop wakes for ---------------------------------


def test_the_loop_uses_the_extended_clock_when_extended_hours_is_on(store):
    """Without this the feature was inert: the broker could build a
    pre-market limit order and run_once had already returned
    'market_closed' an hour before pre-market began."""
    broker = FakeBroker()
    market = FakeMarketData()
    market.push(100.0)
    market.is_open = lambda: False
    market.is_open_extended = lambda: True

    loop = make_loop(store, broker, market)
    loop.extended_hours = True
    assert loop.run_once().acted is True, "the loop ignored the extended session"


def test_the_regular_clock_still_governs_when_the_flag_is_off(store):
    broker = FakeBroker()
    market = FakeMarketData()
    market.push(100.0)
    market.is_open = lambda: False
    market.is_open_extended = lambda: True

    loop = make_loop(store, broker, market)
    assert loop.extended_hours is False
    assert loop.run_once().reason == "market_closed"


def test_a_data_source_that_cannot_answer_the_extended_question_is_refused(store):
    """Silently falling back to the regular clock would reproduce the
    exact inertness this fixes, while looking like the flag was working."""
    broker = FakeBroker()
    market = FakeMarketData()
    market.push(100.0)
    market.is_open = lambda: False
    loop = make_loop(store, broker, market)
    loop.extended_hours = True
    with pytest.raises(ConfigurationError, match="is_open_extended"):
        loop.run_once()


# --- history before the first tick ---
#
# The supervisor starts a process per session, so every strategy began each
# morning with its windows empty: the champion sized the open as if nothing
# had come before it, and Ultimate could not see its own regime flip.


class _WantsHistory(FixedPortfolioPercentage):
    """Asks for `sessions` of history and records what it was shown."""

    def __init__(self, *args, sessions=3, **kwargs):
        super().__init__(*args, **kwargs)
        self.sessions = sessions
        self.seen = []
        self.resumed = None

    def live_history_sessions(self):
        return self.sessions

    def record_tick(self, context):
        self.seen.append(context)

    def resume(self, open_lots):
        self.resumed = (len(self.seen), [lot.order_id for lot in open_lots])


def _history(n=3):
    """n minute bars from 09:30 ET on the session before BASE_TS's."""
    index = pd.date_range("2026-02-27 14:30", periods=n, freq="1min", tz="UTC", name="timestamp")
    closes = [99.0 + i for i in range(n)]
    return pd.DataFrame(
        {"open": closes, "high": closes, "low": closes, "close": closes, "volume": 500.0},
        index=index,
    )


def test_history_is_replayed_through_record_tick_before_the_first_tick(store):
    asked = []

    def provider(symbol, sessions):
        asked.append((symbol, sessions))
        return _history()

    strategy = _WantsHistory(allocation_pct=0.05, sessions=7)
    loop = make_loop(store, strategy=strategy, history_provider=provider)

    assert asked == [("TQQQ", 7)]
    assert loop.replayed_bars == 3
    assert [c.close for c in strategy.seen] == [99.0, 100.0, 101.0], "oldest first"
    assert [c.time_of_day_flag for c in strategy.seen] == [0, 1, 2]
    assert all(c.volume == 500.0 for c in strategy.seen)
    assert strategy.resumed == (3, []), "resume comes after the replay"


def test_the_replay_moves_market_state_only(store):
    """No cash, no equity: nothing a strategy captures from the portfolio
    (the champion's lot baseline) may come from a bar it never traded."""
    strategy = _WantsHistory(allocation_pct=0.05)
    loop = make_loop(store, strategy=strategy, history_provider=lambda s, n: _history())
    assert all(c.cash == c.equity == c.peak_equity == c.drawdown == 0.0 for c in strategy.seen)
    assert loop.state.cash == 100_000.0 and store.get_meta("live.cash") is None


def test_the_champion_takes_its_lot_size_from_the_first_live_tick_not_the_replay(store):
    from research.strategies.high_frequency_sizing import HighFrequencyLocalReferenceSizing

    champion = HighFrequencyLocalReferenceSizing(
        per_lot_pct=0.001, lookback_days=0.05, bars_per_day=20, vol_scale_exponent=-1.5
    )
    market = FakeMarketData()
    loop = make_loop(
        store, market=market, strategy=champion, history_provider=lambda s, n: _history()
    )
    assert loop.replayed_bars == 3 and champion._baseline_capital is None
    market.push(100.0)
    loop.run_once()
    assert champion._baseline_capital == 100_000.0


def test_resume_is_handed_the_durable_book(store):
    broker, market = FakeBroker(), FakeMarketData()
    first = _loop_with_an_open_lot(store, broker, market)
    (lot,) = first.ledger.open_lots
    strategy = _WantsHistory(allocation_pct=0.05)
    make_loop(store, broker, market, strategy=strategy, history_provider=lambda s, n: _history())
    assert strategy.resumed == (3, [lot.order_id])
    assert all(c.open_lot_count == 1 for c in strategy.seen), "no replayed bar looks like a buy"


def test_a_strategy_wanting_history_is_refused_without_a_source(store):
    with pytest.raises(ConfigurationError, match="history"):
        make_loop(store, strategy=_WantsHistory(allocation_pct=0.05))


def test_a_strategy_wanting_none_is_never_asked(store):
    def provider(symbol, sessions):
        raise AssertionError("asked for history it did not want")

    assert make_loop(store, history_provider=provider).replayed_bars == 0


# --- a signal exit is one order, however many lots it closes ---
#
# It was an order per lot, at most max_sells_per_tick a tick: a calm book of
# thousands of lots took an hour to leave where the backtest sells it on one
# bar.


def _book(store, *lots):
    """Seed the durable book: (order_id, buy_price, shares) per lot."""
    from engine.core.ledger import AssetLotLedger

    ledger = AssetLotLedger()
    for order_id, price, shares in lots:
        store.record_open_lot(ledger.register_buy(order_id, "TQQQ", price, shares, 0.005))


def _exit_loop(store, broker, market, *lots, max_sells_per_tick=1):
    _book(store, *lots)
    config = make_config(max_sells_per_tick=max_sells_per_tick)
    object.__setattr__(config.execution, "allow_signal_exit", True)
    return make_loop(
        store, broker, market, config=config, strategy=_LiquidatesBelow(allocation_pct=0.05)
    )


BOOK = (("a", 98.0, 1.25), ("b", 97.0, 2.5), ("c", 96.0, 0.333333333))


def test_every_condemned_lot_leaves_in_one_order(store):
    broker, market = FakeBroker(), FakeMarketData()
    loop = _exit_loop(store, broker, market, *BOOK)
    market.push(90.0)
    outcome = loop.run_once()

    assert outcome.sells_submitted == 1 and len(broker.sells) == 1
    _symbol, qty, price, cid = broker.sells[0]
    assert qty == pytest.approx(1.25 + 2.5 + 0.333333333)
    assert price == pytest.approx(90.0 * (1 - loop.config.live.exit_limit_buffer))
    assert loop.state.open_orders[cid].exit_lot_ids == ("a", "b", "c")
    assert loop.state.sells_in_flight == {"a", "b", "c"}


def test_one_exit_fill_closes_its_lots_oldest_first(store):
    broker, market = FakeBroker(), FakeMarketData()
    loop = _exit_loop(store, broker, market, *BOOK)
    market.push(90.0)
    loop.run_once()
    _, qty, _, cid = broker.sells[0]
    cash = loop.state.cash

    broker.fill(cid, qty=2.0, price=89.9, status="partially_filled")
    market.push(90.0, ts=BASE_TS + timedelta(seconds=30))
    loop.run_once()
    open_shares = {lot.order_id: lot.shares for lot in loop.ledger.open_lots}
    assert open_shares == {"b": pytest.approx(1.75), "c": pytest.approx(0.333333333)}

    broker.fill(cid, qty=qty, price=89.9)
    market.push(90.0, ts=BASE_TS + timedelta(seconds=40))
    loop.run_once()
    assert loop.ledger.open_lots == [], "the loss is booked, as a signal exit's may be"
    assert loop.state.cash == pytest.approx(cash + qty * 89.9)
    assert loop.state.sells_in_flight == set()


def test_an_exit_still_resting_a_bar_later_is_cancelled_and_offered_again(store):
    broker, market = FakeBroker(), FakeMarketData()
    loop = _exit_loop(store, broker, market, *BOOK)
    market.push(90.0)
    loop.run_once()
    first = broker.sells[0][3]

    market.push(88.0, ts=BASE_TS + timedelta(minutes=1))
    loop.run_once()
    assert broker.cancels == [first], "the market moved through the limit"
    assert len(broker.sells) == 1, "nothing new while the first may still fill"

    broker.fill(first, qty=1.25, price=89.6, status="canceled")  # part filled first
    market.push(87.0, ts=BASE_TS + timedelta(minutes=2))
    loop.run_once()
    assert len(broker.sells) == 2
    _, qty, price, second = broker.sells[1]
    assert qty == pytest.approx(2.5 + 0.333333333), "only what is left"
    assert price == pytest.approx(87.0 * (1 - loop.config.live.exit_limit_buffer))
    assert loop.state.open_orders[second].exit_lot_ids == ("b", "c")


def test_an_exit_in_flight_survives_a_restart(store):
    broker, market = FakeBroker(), FakeMarketData()
    loop = _exit_loop(store, broker, market, *BOOK)
    market.push(90.0)
    loop.run_once()
    cid = broker.sells[0][3]

    restarted = make_loop(store, broker, market, config=loop.config, strategy=loop.strategy)
    assert restarted.state.sells_in_flight == {"a", "b", "c"}
    assert restarted.state.open_orders[cid].exit_lot_ids == ("a", "b", "c")
    market.push(89.0, ts=BASE_TS + timedelta(minutes=1))
    restarted.run_once()
    assert len(broker.sells) == 1, "never a second order for lots already being sold"


# --- what the loop says about itself (the Live page reads it) ---
#
# The trader's status reported cash and lots but never WHY it was or was not
# buying: an Ultimate deployment sat out a turbulent spell for two sessions
# and looked broken. Nothing here may feed back into a decision.


def test_each_tick_says_where_the_next_buy_triggers(store):
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, market=market)
    loop.run_once()
    assert loop.decision == {
        "price": 100.0,
        "buy_level": pytest.approx(99.0),  # the reference less one 1% step
        "reference": 100.0,
        "blocked": None,
        "strategy": None,  # FixedPortfolioPercentage offers no diagnostics
    }


def test_a_halt_is_named_as_what_blocks_a_buy(store):
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, market=market)
    loop.circuit_breaker.halt_by_operator("ops", "earnings tonight")
    loop.run_once()
    assert loop.decision["blocked"].startswith("buys paused")
    assert "earnings tonight" in loop.decision["blocked"]


class _NeverBuys(FixedPortfolioPercentage):
    """A regime that is off: no price triggers a buy (NO_BUY_LEVEL)."""

    def _grid_trigger_level(self, context, last_buy_price, step):
        return 0.0

    def diagnostics(self):
        return {"mode": "turbulent", "held": 2, "odd": float("nan"), "opaque": object()}


def test_a_strategy_that_buys_at_no_price_says_so_with_its_diagnostics(store):
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, market=market, strategy=_NeverBuys(allocation_pct=0.05))
    loop.run_once()
    assert loop.decision["buy_level"] is None
    assert loop.decision["blocked"] == "the strategy buys at no price right now"
    # Plain JSON only: NaN becomes None, anything else unreadable is dropped.
    assert loop.decision["strategy"] == {"mode": "turbulent", "held": 2, "odd": None}


# --- the deployment's risk section ---
#
# The loop built its risk limits from the lot cap and the exposure cap alone,
# so the drawdown throttle (risk.dd_exposure_*) a config was researched with
# never reached a live buy.

_THROTTLE = {"dd_exposure_start": 0.05, "dd_exposure_full": 0.2, "dd_exposure_floor_pct": 0.1}


def _with_risk(risk):
    data = make_config().to_dict()
    data["risk"] = risk
    return BacktestConfig.from_dict(data)


def _buy_in_drawdown(store, config):
    """One grid buy of half the account, 23% below a peak of $130,000."""
    store.set_meta("live.peak_equity", "130000.0")
    broker, market = FakeBroker(), FakeMarketData()
    market.push(100.0)
    loop = make_loop(
        store, broker, market, config=config, strategy=FixedPortfolioPercentage(allocation_pct=0.5)
    )
    loop.run_once()
    market.push(98.0, ts=BASE_TS + timedelta(minutes=1))
    loop.run_once()
    return loop, broker, market


def test_the_drawdown_throttle_reaches_live_buys(store, tmp_path):
    _, unthrottled, _ = _buy_in_drawdown(store, make_config())
    other = LedgerStore(str(tmp_path / "throttled.db"))
    try:
        _, throttled, _ = _buy_in_drawdown(other, _with_risk(_THROTTLE))
    finally:
        other.close()
    assert unthrottled.buys[0][1] == pytest.approx(50_000.0)
    # Past a 20% drawdown open lots may hold 10% of the $100,000 equity.
    assert throttled.buys[0][1] == pytest.approx(10_000.0)


def test_the_ceiling_is_named_as_what_blocks_a_buy(store):
    loop, broker, market = _buy_in_drawdown(store, _with_risk(_THROTTLE))
    _, value, cid = broker.buys[0]
    broker.fill(cid, qty=value / 98.0, price=98.0)
    market.push(98.0, ts=BASE_TS + timedelta(minutes=2))
    loop.run_once()
    assert loop.decision["blocked"] == (
        "at its exposure ceiling: open lots may hold 10% of equity at a 23.1% drawdown"
    )


def test_no_ceiling_reports_nothing(store):
    loop, _, _ = _buy_in_drawdown(store, make_config())
    assert loop.decision["blocked"] is None


def test_the_ticks_bar_is_kept_for_the_bar_journal(store):
    market = FakeMarketData()
    market.push(100.0, open=99.5, high=100.5, low=99.0, volume=1200.0)
    loop = make_loop(store, market=market)
    loop.run_once()
    assert loop.last_bar == {
        "t": int(BASE_TS.timestamp()),
        "o": 99.5,
        "h": 100.5,
        "l": 99.0,
        "c": 100.0,
        "v": 1200.0,
    }


def test_every_fill_is_reported_with_what_a_sale_realised(store):
    """The ledger keeps lots, never a sale's price: the fill report is the
    only record of what each one fetched."""
    heard = []
    broker, market = FakeBroker(), FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, broker, market, fill_listener=heard.append)
    loop.run_once()
    market.push(98.0, ts=BASE_TS + timedelta(minutes=1))
    loop.run_once()
    _, _, cid = broker.buys[0]
    broker.fill(cid, qty=10.0, price=98.0)
    market.push(98.0, ts=BASE_TS + timedelta(minutes=2))
    loop.run_once()
    (lot,) = loop.ledger.open_lots

    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=3))
    loop.run_once()
    _, qty, target, sell_cid = broker.sells[0]
    broker.fill(sell_cid, qty=qty, price=target)
    market.push(lot.target_sell_price + 1.0, ts=BASE_TS + timedelta(minutes=4))
    loop.run_once()

    buy, sale = heard
    assert buy["side"] == "buy" and buy["lot"] == lot.order_id
    assert (buy["qty"], buy["price"], buy["value"]) == (10.0, 98.0, pytest.approx(980.0))
    assert buy["target"] == 0.005 and isinstance(buy["t"], float)
    assert buy["target_price"] == pytest.approx(98.0 * 1.005) == lot.target_sell_price
    assert sale["side"] == "sell" and sale["reason"] == "profit_target"
    assert sale["price"] == target and sale["cost"] == pytest.approx(980.0)
    assert sale["pnl"] == pytest.approx(sale["proceeds"] - 980.0)
    assert sale["pnl"] > 0


def test_a_failing_fill_listener_never_stops_the_loop(store, caplog):
    def broken(_fill):
        raise RuntimeError("journal disk full")

    broker, market = FakeBroker(), FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, broker, market, fill_listener=broken)
    loop.run_once()
    market.push(98.0, ts=BASE_TS + timedelta(minutes=1))
    loop.run_once()
    broker.fill(broker.buys[0][2], qty=10.0, price=98.0)
    market.push(98.0, ts=BASE_TS + timedelta(minutes=2))
    with caplog.at_level("WARNING", logger="Optimizer"):
        loop.run_once()
    assert len(loop.ledger.open_lots) == 1, "the fill was booked regardless"
    assert any("Fill listener failed" in record.getMessage() for record in caplog.records)


class _CountingShadow(_LiquidatesBelow):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.ticks = 0

    def record_tick(self, context):
        self.ticks += 1

    def diagnostics(self):
        return {"ticks": self.ticks}


def test_a_shadow_sees_every_bar_and_says_what_switching_back_would_sell(store):
    """While an override trades, the config file's algorithm is fed the same
    bars: what a revert would do to the book NOW, before anyone does it."""
    broker, market = FakeBroker(), FakeMarketData()
    shadow = _CountingShadow(allocation_pct=0.05, trip=95.0)
    market.push(100.0)
    loop = make_loop(store, broker, market, shadow=shadow)
    loop.run_once()
    market.push(98.0, ts=BASE_TS + timedelta(minutes=1))
    loop.run_once()
    broker.fill(broker.buys[0][2], qty=10.0, price=98.0)
    market.push(98.0, ts=BASE_TS + timedelta(minutes=2))
    loop.run_once()
    assert loop.shadow_state == {"strategy": {"ticks": 3}, "would_sell": 0, "would_sell_cost": 0}

    market.push(94.0, ts=BASE_TS + timedelta(minutes=3))
    loop.run_once()
    assert loop.shadow_state["would_sell"] == 1
    assert loop.shadow_state["would_sell_cost"] == pytest.approx(980.0)
    assert broker.sells == [], "the shadow trades nothing"


class _BrokenShadow(FixedPortfolioPercentage):
    def record_tick(self, context):
        raise RuntimeError("shadow bug")


def test_a_shadow_that_fails_is_dropped_and_trading_carries_on(store, caplog):
    market = FakeMarketData()
    market.push(100.0)
    loop = make_loop(store, market=market, shadow=_BrokenShadow(allocation_pct=0.05))
    with caplog.at_level("WARNING", logger="Optimizer"):
        outcome = loop.run_once()
    assert outcome.acted and loop.shadow is None and loop.shadow_state is None
    assert any("Dropped the shadow" in record.getMessage() for record in caplog.records)


def test_the_shadow_replays_the_history_it_asks_for_from_one_fetch(store):
    """One fetch, the larger ask; each strategy replays its own last
    sessions of it -- and the last few are kept for a reader's chart."""
    asked = []
    index = pd.DatetimeIndex(
        [
            *pd.date_range("2026-02-25 14:30", periods=2, freq="1min", tz="UTC"),
            *pd.date_range("2026-02-26 14:30", periods=2, freq="1min", tz="UTC"),
            *pd.date_range("2026-02-27 14:30", periods=2, freq="1min", tz="UTC"),
        ],
        name="timestamp",
    )
    closes = [99.0, 99.5, 100.0, 100.5, 101.0, 101.5]
    frame = pd.DataFrame(
        {"open": closes, "high": closes, "low": closes, "close": closes, "volume": 10.0},
        index=index,
    )

    def provider(symbol, sessions):
        asked.append(sessions)
        return frame

    strategy = _WantsHistory(allocation_pct=0.05, sessions=1)
    shadow = _WantsHistory(allocation_pct=0.05, sessions=3)
    loop = make_loop(store, strategy=strategy, shadow=shadow, history_provider=provider)

    assert asked == [3]
    assert [c.close for c in shadow.seen] == closes
    assert [c.close for c in strategy.seen] == [101.0, 101.5], "its own last session only"
    assert loop.replayed_bars == 2
    assert shadow.resumed == (6, []) and strategy.resumed == (2, [])
    assert [bar["c"] for bar in loop.recent_bars] == closes


# --- a process that dies, and what the next one finds (test_live_loop_fuzz.py
# throws these together at random; here each is on its own) ---


def _bought(store, broker, market, qty=10.0, price=100.0):
    """A loop holding one lot from one filled buy."""
    market.push(price, ts=BASE_TS)
    loop = make_loop(store, broker, market)
    loop.state.last_buy_price = price * 1.02
    loop.run_once()
    [(_, _, buy_id)] = broker.buys
    broker.fill(buy_id, qty, price)
    return loop, buy_id


def test_a_fills_cash_is_saved_with_its_lot_not_at_the_ticks_end(store):
    broker, market = FakeBroker(), FakeMarketData()
    loop, _ = _bought(store, broker, market)
    loop._poll_open_orders()  # and the process dies here, before the tick ends
    again = make_loop(store, broker, market)
    assert again.ledger.total_open_shares == 10.0
    assert again.state.cash == pytest.approx(100_000.0 - 1_000.0)


def test_a_buy_in_flight_holds_its_cash(store):
    broker, market = FakeBroker(), FakeMarketData()
    market.push(98.0, ts=BASE_TS)
    loop = make_loop(store, broker, market, strategy=FixedPortfolioPercentage(allocation_pct=0.7))
    loop.state.last_buy_price = 100.0
    loop.run_once()
    assert len(broker.buys) == 1 and loop._spendable() == pytest.approx(30_000.0)
    market.push(97.0, ts=BASE_TS + timedelta(minutes=1))
    loop.run_once()  # the trigger is still due, and the first buy has not filled
    assert len(broker.buys) == 1


def test_lots_come_back_in_the_order_they_were_bought(store):
    ledger = AssetLotLedger()
    for name in ("first", "second", "third"):
        store.record_open_lot(ledger.register_buy(name, "TQQQ", 100.0, 1.0, 0.05))
    ledger.open_lots[0].retarget(0.02)
    store.record_open_lot(ledger.open_lots[0])  # written last, bought first
    assert [lot.order_id for lot in store.load_ledger().open_lots] == ["first", "second", "third"]


def test_an_order_is_on_record_before_the_broker_has_it(store):
    """Killed between the broker taking an order and answering: the next
    process books it. Killed before it left: the next drops it."""

    class Dies(FakeBroker):
        takes = True

        def submit_buy(self, *args, **kwargs):
            if self.takes:
                super().submit_buy(*args, **kwargs)
            raise KeyboardInterrupt

    for takes in (True, False):
        broker, market = Dies(), FakeMarketData()
        broker.takes = takes
        stamp = BASE_TS + timedelta(days=int(takes))
        market.push(98.0, ts=stamp)
        loop = make_loop(store, broker, market)
        loop.state.last_buy_price = 100.0
        held = loop.ledger.total_open_shares
        with pytest.raises(KeyboardInterrupt):
            loop.run_once()
        if takes:
            broker.fill(broker.buys[0][2], 5.0, 98.0)
        again = make_loop(store, broker, market)
        assert len(again.state.open_orders) == 1
        again._poll_open_orders()
        assert again.state.open_orders == {}
        assert again.ledger.total_open_shares == held + (5.0 if takes else 0.0)


def test_an_order_that_may_be_live_is_never_dropped(store):
    """Fidelity finds an order in a list that may not show a new one yet: it
    answers from what it wrote down before sending (never_sent)."""

    class Listed(FakeBroker):
        listed = False

        def submit_buy(self, *args, **kwargs):
            super().submit_buy(*args, **kwargs)
            raise KeyboardInterrupt

        def get_order_by_client_id(self, client_order_id):
            return super().get_order_by_client_id(client_order_id) if self.listed else None

        def never_sent(self, client_order_id):
            return client_order_id not in self.orders

    broker, market = Listed(), FakeMarketData()
    market.push(98.0, ts=BASE_TS)
    loop = make_loop(store, broker, market)
    loop.state.last_buy_price = 100.0
    with pytest.raises(KeyboardInterrupt):
        loop.run_once()
    again = make_loop(store, broker, market)
    again._poll_open_orders()
    assert len(again.state.open_orders) == 1, "sent, and not listed yet"
    broker.listed = True
    broker.fill(broker.buys[0][2], 5.0, 98.0)
    again._poll_open_orders()
    assert again.state.open_orders == {} and again.ledger.total_open_shares == 5.0


def test_a_fill_larger_than_a_trimmed_lot_does_not_stop_the_trader(store):
    """Reconciliation took a sliver off a lot (live.auto_reconcile_usd) while a
    sell for its old size rested. The fill used to raise, and raised again at
    every restart."""
    broker, market = FakeBroker(), FakeMarketData()
    loop, _ = _bought(store, broker, market)
    market.push(100.2, ts=BASE_TS + timedelta(minutes=1))
    loop.run_once()
    market.push(101.0, ts=BASE_TS + timedelta(minutes=2))
    loop.run_once()
    [(_, qty, _, sell_id)] = broker.sells
    cash = loop.state.cash
    loop.adjust_open_shares("TQQQ", -0.01, "the broker holds a little less")
    broker.fill(sell_id, qty, 101.0)
    loop._poll_open_orders()
    assert loop.ledger.open_lots == [] and loop.state.cash == pytest.approx(cash + qty * 101.0)
