"""
Task 7.11 acceptance tests.

Acceptance criteria:
1. Matching local/broker state returns READY.
2. Known recoverable differences converge to broker-confirmed state.
3. Ambiguous differences halt new buys and produce an actionable
   diagnostic naming the specific unexplained delta.

Every row of the 2.7 reconciliation decision table has a test.
"""

import pytest

from engine.core.ledger import AssetLotLedger
from engine.core.persistence import LedgerStore
from engine.execution.order_lifecycle import TERMINAL_STATES, OrderRecord, OrderState
from engine.execution.reconciliation import BrokerSnapshot, Reconciler, ReconciliationOutcome
from engine.trading.risk_manager import CircuitBreaker, CircuitBreakerState


@pytest.fixture
def store(tmp_path):
    s = LedgerStore(str(tmp_path / "ledger.db"))
    yield s
    s.close()


def _seed_one_open_lot(store, shares=10.0, symbol="TQQQ"):
    ledger = AssetLotLedger()
    lot = ledger.register_buy("lot-1", symbol, 50.0, shares, 0.01)
    store.record_open_lot(lot)
    return ledger, lot


def _local_order(
    client_order_id="cid-1", state=OrderState.ACCEPTED, filled_qty=0.0, requested_qty=10.0
):
    order = OrderRecord(client_order_id=client_order_id, requested_qty=requested_qty, symbol="TQQQ")
    order.state = state
    order.filled_qty = filled_qty
    return order


def _broker_order(state=OrderState.ACCEPTED, filled_qty=0.0, avg_fill_price=50.0, symbol="TQQQ"):
    return {
        "state": state,
        "filled_qty": filled_qty,
        "avg_fill_price": avg_fill_price,
        "symbol": symbol,
    }


def test_matching_state_returns_ready(store):
    _seed_one_open_lot(store, shares=10.0)
    report = Reconciler(store).reconcile(
        BrokerSnapshot(positions={"TQQQ": 10.0}, orders={}, cash=1000.0),
        local_orders={},
        expected_cash=1000.0,
    )
    assert report.outcome is ReconciliationOutcome.READY
    assert report.ready
    assert report.discrepancies == []
    assert "READY" in report.diagnostic()


def test_ready_when_no_positions_and_no_orders(store):
    assert Reconciler(store).reconcile(BrokerSnapshot()).ready


def test_ready_does_not_halt(store):
    breaker = CircuitBreaker()
    _seed_one_open_lot(store, shares=10.0)
    Reconciler(store, circuit_breaker=breaker).reconcile(BrokerSnapshot(positions={"TQQQ": 10.0}))
    assert breaker.state is CircuitBreakerState.ACTIVE


def test_broker_order_with_a_known_decision_id_is_imported(store):
    # Unambiguous: it carries OUR stable client order ID (Task 7.4).
    store.record_processed_event("cid-known", "order_submission")
    _seed_one_open_lot(store, shares=10.0)

    report = Reconciler(store).reconcile(
        BrokerSnapshot(
            positions={"TQQQ": 10.0}, orders={"cid-known": _broker_order(filled_qty=4.0)}
        ),
        local_orders={},
    )
    assert report.ready
    assert any("Imported broker order" in r for r in report.repairs_applied)


def test_broker_order_with_no_known_decision_is_not_imported(store):
    # A trade placed outside this system: ambiguous, must halt.
    _seed_one_open_lot(store, shares=10.0)
    report = Reconciler(store).reconcile(
        BrokerSnapshot(
            positions={"TQQQ": 10.0}, orders={"cid-stranger": _broker_order(filled_qty=4.0)}
        ),
        local_orders={},
    )
    assert not report.ready
    assert "UNKNOWN_BROKER_ORDER" in [d.kind for d in report.discrepancies]
    assert "cid-stranger" in report.diagnostic()
    assert "outside this system" in report.diagnostic()


def test_live_local_order_absent_at_broker_halts(store):
    report = Reconciler(store).reconcile(
        BrokerSnapshot(orders={}),
        local_orders={"cid-1": _local_order(state=OrderState.ACCEPTED)},
    )
    assert not report.ready
    assert "ORDER_ABSENT_AT_BROKER" in [d.kind for d in report.discrepancies]
    assert "cid-1" in report.diagnostic()


def test_settled_local_order_absent_at_broker_is_expected_not_a_discrepancy(store):
    # A filled order aging out of the broker's query window is normal.
    report = Reconciler(store).reconcile(
        BrokerSnapshot(orders={}),
        local_orders={"cid-1": _local_order(state=OrderState.FILLED, filled_qty=10.0)},
    )
    assert report.ready


def test_position_quantity_mismatch_halts_and_never_invents_a_fill(store):
    _seed_one_open_lot(store, shares=10.0)
    report = Reconciler(store).reconcile(BrokerSnapshot(positions={"TQQQ": 7.0}))
    assert not report.ready
    assert "POSITION_MISMATCH" in [d.kind for d in report.discrepancies]
    diag = report.diagnostic()
    assert "10.0" in diag and "7.0" in diag, "Diagnostic must name the specific delta"
    assert "not inventing a fill" in diag.lower()


def test_position_only_at_broker_is_not_imported(store):
    _seed_one_open_lot(store, shares=10.0)
    report = Reconciler(store).reconcile(BrokerSnapshot(positions={"TQQQ": 10.0, "SPXL": 5.0}))
    assert not report.ready
    assert "POSITION_ONLY_AT_BROKER" in [d.kind for d in report.discrepancies]
    assert "SPXL" in report.diagnostic()


def test_position_only_local_does_not_delete_local_lots(store):
    _seed_one_open_lot(store, shares=10.0)
    report = Reconciler(store).reconcile(BrokerSnapshot(positions={}))
    assert not report.ready
    assert "POSITION_ONLY_LOCAL" in [d.kind for d in report.discrepancies]
    # Reconciliation reports; it never repairs by deletion.
    assert len(store.load_ledger().open_lots) == 1


def test_cash_mismatch_halts(store):
    report = Reconciler(store).reconcile(BrokerSnapshot(cash=900.0), expected_cash=1000.0)
    assert not report.ready
    assert "CASH_MISMATCH" in [d.kind for d in report.discrepancies]
    diag = report.diagnostic()
    assert "900.00" in diag and "1000.00" in diag and "-100.00" in diag


def test_cash_within_a_cent_is_not_a_mismatch(store):
    assert Reconciler(store).reconcile(BrokerSnapshot(cash=1000.005), expected_cash=1000.0).ready


def test_cash_is_skipped_when_not_supplied(store):
    assert Reconciler(store).reconcile(BrokerSnapshot(cash=None), expected_cash=1000.0).ready
    assert Reconciler(store).reconcile(BrokerSnapshot(cash=999.0), expected_cash=None).ready


def test_fill_regression_halts_and_never_auto_reverses(store):
    report = Reconciler(store).reconcile(
        BrokerSnapshot(orders={"cid-1": _broker_order(filled_qty=4.0)}),
        local_orders={"cid-1": _local_order(state=OrderState.PARTIALLY_FILLED, filled_qty=7.0)},
    )
    assert not report.ready
    assert "FILL_REGRESSION" in [d.kind for d in report.discrepancies]
    diag = report.diagnostic()
    assert "4.0" in diag and "7.0" in diag
    assert "not reversing" in diag.lower()


def test_broker_confirmed_fill_on_a_known_live_order_is_adopted(store):
    report = Reconciler(store).reconcile(
        BrokerSnapshot(
            orders={"cid-1": _broker_order(state=OrderState.PARTIALLY_FILLED, filled_qty=4.0)}
        ),
        local_orders={"cid-1": _local_order(state=OrderState.ACCEPTED, filled_qty=0.0)},
    )
    assert report.ready, report.diagnostic()
    assert any("adopted broker-confirmed fill" in r for r in report.repairs_applied)
    assert any("0.0 -> 4.0" in r for r in report.repairs_applied)


def _in_flight(side, filled_qty=0.0):
    order = _local_order(state=OrderState.SUBMITTED, filled_qty=filled_qty)
    order.side = side
    return {"cid-1": order}


def test_an_adopted_buy_fill_explains_the_shares_nobody_booked_yet(store):
    """2026-11-16: the broker filled a buy after the process stopped."""
    _seed_one_open_lot(store, shares=10.0)
    report = Reconciler(store).reconcile(
        BrokerSnapshot(
            positions={"TQQQ": 14.0},
            orders={"cid-1": _broker_order(state=OrderState.FILLED, filled_qty=4.0)},
        ),
        local_orders=_in_flight("buy"),
    )
    assert report.ready, report.diagnostic()


def test_an_adopted_sell_fill_explains_the_shares_already_gone(store):
    _seed_one_open_lot(store, shares=10.0)
    report = Reconciler(store).reconcile(
        BrokerSnapshot(
            positions={"TQQQ": 7.0},
            orders={"cid-1": _broker_order(state=OrderState.PARTIALLY_FILLED, filled_qty=4.0)},
        ),
        local_orders=_in_flight("sell", filled_qty=1.0),
    )
    assert report.ready, report.diagnostic()


def test_a_position_that_is_all_the_unbooked_fill(store):
    report = Reconciler(store).reconcile(
        BrokerSnapshot(
            positions={"TQQQ": 4.0},
            orders={"cid-1": _broker_order(state=OrderState.FILLED, filled_qty=4.0)},
        ),
        local_orders=_in_flight("buy"),
    )
    assert report.ready, report.diagnostic()


def test_an_adopted_fill_explains_only_its_own_shares(store):
    breaker = CircuitBreaker()
    _seed_one_open_lot(store, shares=10.0)
    report = Reconciler(store, circuit_breaker=breaker).reconcile(
        BrokerSnapshot(
            positions={"TQQQ": 15.0},
            orders={"cid-1": _broker_order(state=OrderState.FILLED, filled_qty=4.0)},
        ),
        local_orders=_in_flight("buy"),
    )
    assert not report.ready
    assert "delta +1.0" in report.diagnostic()
    assert breaker.state is CircuitBreakerState.HALTED_NEW_BUYS


def test_an_adopted_fill_of_unknown_side_explains_nothing(store):
    _seed_one_open_lot(store, shares=10.0)
    report = Reconciler(store).reconcile(
        BrokerSnapshot(
            positions={"TQQQ": 14.0},
            orders={"cid-1": _broker_order(state=OrderState.FILLED, filled_qty=4.0)},
        ),
        local_orders=_in_flight(None),
    )
    assert not report.ready
    assert "POSITION_MISMATCH" in report.diagnostic()


def test_fill_reported_against_a_locally_terminal_order_is_ambiguous(store):
    report = Reconciler(store).reconcile(
        BrokerSnapshot(orders={"cid-1": _broker_order(state=OrderState.FILLED, filled_qty=10.0)}),
        local_orders={"cid-1": _local_order(state=OrderState.CANCELED, filled_qty=4.0)},
    )
    assert not report.ready
    assert "FILL_ON_TERMINAL_ORDER" in [d.kind for d in report.discrepancies]


def test_locally_terminal_but_broker_still_live_is_flagged(store):
    report = Reconciler(store).reconcile(
        BrokerSnapshot(orders={"cid-1": _broker_order(state=OrderState.ACCEPTED, filled_qty=0.0)}),
        local_orders={"cid-1": _local_order(state=OrderState.CANCELED, filled_qty=0.0)},
    )
    assert not report.ready
    assert "STALE_TERMINAL_STATE" in [d.kind for d in report.discrepancies]


def test_ambiguous_discrepancy_halts_new_buys(store):
    breaker = CircuitBreaker()
    _seed_one_open_lot(store, shares=10.0)
    Reconciler(store, circuit_breaker=breaker).reconcile(BrokerSnapshot(positions={"TQQQ": 7.0}))
    assert breaker.state is CircuitBreakerState.HALTED_NEW_BUYS
    assert breaker.allows_new_buys is False
    assert "reconciliation required" in breaker.reason


def test_reconciliation_halt_requires_a_manual_reset(store):
    breaker = CircuitBreaker()
    _seed_one_open_lot(store, shares=10.0)
    reconciler = Reconciler(store, circuit_breaker=breaker)
    reconciler.reconcile(BrokerSnapshot(positions={"TQQQ": 7.0}))

    # Even a subsequent CLEAN pass must not auto-clear the halt.
    reconciler.reconcile(BrokerSnapshot(positions={"TQQQ": 10.0}))
    assert breaker.allows_new_buys is False, "A clean pass must not silently clear a halt"

    breaker.manual_reset(operator="alice")
    assert breaker.allows_new_buys is True


def test_reconciliation_halt_persists_across_restart(tmp_path):
    db = str(tmp_path / "ledger.db")
    store1 = LedgerStore(db)
    _seed_one_open_lot(store1, shares=10.0)
    Reconciler(store1, circuit_breaker=CircuitBreaker(store=store1)).reconcile(
        BrokerSnapshot(positions={"TQQQ": 7.0})
    )
    store1.close()

    store2 = LedgerStore(db)
    assert CircuitBreaker(store=store2).allows_new_buys is False
    store2.close()


def test_reconciliation_never_forces_liquidation(store):
    breaker = CircuitBreaker()
    _seed_one_open_lot(store, shares=10.0)
    Reconciler(store, circuit_breaker=breaker).reconcile(BrokerSnapshot(positions={"TQQQ": 7.0}))
    # Halted, but every local lot is untouched -- no emergency exit.
    assert len(store.load_ledger().open_lots) == 1
    assert breaker.state is CircuitBreakerState.HALTED_NEW_BUYS


def test_alerts_route_to_a_sink_when_provided(store):
    alerts = []
    _seed_one_open_lot(store, shares=10.0)
    Reconciler(store, alert_sink=alerts.append).reconcile(BrokerSnapshot(positions={"TQQQ": 7.0}))
    assert len(alerts) == 1
    assert alerts[0]["event"] == "reconciliation_required"
    assert alerts[0]["discrepancies"][0]["kind"] == "POSITION_MISMATCH"


def test_alerts_are_logged_when_no_sink_is_wired(store, caplog):
    _seed_one_open_lot(store, shares=10.0)
    with caplog.at_level("ERROR", logger="Optimizer"):
        Reconciler(store).reconcile(BrokerSnapshot(positions={"TQQQ": 7.0}))
    assert any("RECONCILIATION REQUIRED" in r.getMessage() for r in caplog.records)


def test_reconciler_has_no_way_to_manufacture_a_transaction(store):
    reconciler = Reconciler(store)
    for forbidden in (
        "create_fill",
        "invent_lot",
        "force_balance",
        "adjust_cash",
        "synthesize_trade",
    ):
        assert not hasattr(reconciler, forbidden), (
            f"Reconciler must not expose {forbidden!r} -- it may never manufacture a "
            "transaction merely to make totals match"
        )


def test_multiple_discrepancies_are_all_reported(store):
    _seed_one_open_lot(store, shares=10.0)
    report = Reconciler(store).reconcile(
        BrokerSnapshot(
            positions={"TQQQ": 7.0, "SPXL": 3.0},
            orders={"cid-stranger": _broker_order(filled_qty=1.0)},
            cash=900.0,
        ),
        local_orders={},
        expected_cash=1000.0,
    )
    kinds = {d.kind for d in report.discrepancies}
    assert {
        "POSITION_MISMATCH",
        "POSITION_ONLY_AT_BROKER",
        "UNKNOWN_BROKER_ORDER",
        "CASH_MISMATCH",
    } <= kinds


# ======================================================================
# An unknown broker order: terminal is noted, LIVE still halts
# ======================================================================
#
# Every real account has a past. Treating a settled order from last week
# as an unresolved divergence meant startup could never reach READY
# against one -- observed on a paper account carrying 317 filled orders,
# all terminal, none live, whose effect was already in a position that
# reconciled. Refusing to run forever is not a safe default; it is an
# unusable one, and it trains an operator to bypass the check.


def _unknown(state, filled=1.0, price=72.5, symbol="TQQQ"):
    return {"state": state, "filled_qty": filled, "avg_fill_price": price, "symbol": symbol}


@pytest.mark.parametrize("state", sorted(TERMINAL_STATES, key=str))
def test_a_terminal_unknown_order_is_noted_not_blocking(store, state):
    """It cannot fill again, and whatever it did is already in the
    position -- which _reconcile_positions checks independently."""
    report = Reconciler(store).reconcile(
        BrokerSnapshot(orders={"someone-elses-order": _unknown(state)})
    )
    assert report.ready, report.diagnostic()
    assert report.discrepancies == []
    assert len(report.observations) == 1
    assert report.observations[0].kind == "UNKNOWN_BROKER_ORDER"


@pytest.mark.parametrize(
    "state",
    [
        OrderState.NEW if hasattr(OrderState, "NEW") else OrderState.ACCEPTED,
        OrderState.PARTIALLY_FILLED,
        OrderState.SUBMITTED,
        OrderState.UNKNOWN,
    ],
)
def test_a_LIVE_unknown_order_still_halts(store, state):
    """THE PROPERTY THIS CHANGE MUST NOT WEAKEN. Something is working at
    the broker that this system did not decide, and it can still fill
    and move the position underneath us."""
    report = Reconciler(store).reconcile(
        BrokerSnapshot(orders={"someone-elses-order": _unknown(state)})
    )
    assert not report.ready
    assert [d.kind for d in report.discrepancies] == ["UNKNOWN_BROKER_ORDER"]
    assert "STILL LIVE" in report.discrepancies[0].detail


def test_a_missing_state_is_treated_as_live_and_halts(store):
    """Fail-safe direction. An order whose state this code cannot read
    is assumed dangerous, not assumed settled."""
    report = Reconciler(store).reconcile(
        BrokerSnapshot(orders={"x": {"filled_qty": 1.0, "avg_fill_price": 70.0}})
    )
    assert not report.ready
    assert report.observations == []


def test_a_terminal_unknown_order_does_not_mask_a_position_mismatch(store):
    """The whole argument for noting rather than halting is that the
    POSITION check still catches any real divergence. If it did not,
    this change would be a hole."""
    report = Reconciler(store).reconcile(
        BrokerSnapshot(
            orders={"old": _unknown(OrderState.FILLED)},
            positions={"TQQQ": 500.0},  # no local lot for these
        )
    )
    assert not report.ready
    kinds = {d.kind for d in report.discrepancies}
    assert "POSITION_ONLY_AT_BROKER" in kinds
    assert len(report.observations) == 1, "the terminal order is still reported"


def test_observations_are_surfaced_in_the_diagnostic(store):
    report = Reconciler(store).reconcile(
        BrokerSnapshot(orders={"old": _unknown(OrderState.FILLED)})
    )
    text = report.diagnostic()
    assert "READY" in text
    assert "Noted, not blocking" in text
    assert "old" in text


def test_a_noted_order_does_not_halt_the_circuit_breaker(store):
    """Observations must not reach the breaker -- a halt an operator
    cannot clear is worse than the warning it replaced."""
    breaker = CircuitBreaker(store=store)
    report = Reconciler(store, circuit_breaker=breaker).reconcile(
        BrokerSnapshot(orders={"old": _unknown(OrderState.FILLED)})
    )
    assert report.ready
    assert breaker.state is CircuitBreakerState.ACTIVE


# --- a difference too small to halt for (live.auto_reconcile_usd) ----------


def _seed_lots(store, *shares_list, symbol="TQQQ", price=40.0):
    ledger = AssetLotLedger()
    for n, shares in enumerate(shares_list, start=1):
        store.record_open_lot(ledger.register_buy(f"lot-{n}", symbol, price + n, shares, 0.2))
    return ledger


def _open_shares(store, symbol="TQQQ"):
    return {lot.order_id: lot.shares for lot in store.load_ledger().open_lots}


def test_a_small_difference_is_reconciled_to_the_brokers_count(store, caplog):
    """The owner's $5 rule, on a difference too small to matter and large
    enough to be one."""
    _seed_lots(store, 2339.0, 0.672295322)
    breaker = CircuitBreaker(store=store)
    broker_shares = 2339.672325322
    with caplog.at_level("WARNING", logger="Optimizer"):
        report = Reconciler(store, breaker, auto_reconcile_usd=5.0).reconcile(
            BrokerSnapshot(positions={"TQQQ": broker_shares}, prices={"TQQQ": 43.29})
        )
    assert report.outcome is ReconciliationOutcome.READY and not report.discrepancies
    assert "Auto-reconciled TQQQ" in report.repairs_applied[0]
    assert "worth $0.00 at $43.29" in report.repairs_applied[0]
    assert breaker.state is CircuitBreakerState.ACTIVE
    # The newest lot took it, and the store loads it as it stands (its opening
    # size grew with it: a lot never holds more than it opened with).
    reopened = LedgerStore(store.db_path)
    lots = {lot.order_id: lot for lot in reopened.load_ledger().open_lots}
    reopened.close()
    assert lots["lot-1"].shares == 2339.0
    assert sum(lot.shares for lot in lots.values()) == pytest.approx(broker_shares, abs=1e-12)
    assert lots["lot-2"].original_shares == pytest.approx(lots["lot-2"].shares, abs=1e-12)
    assert (
        Reconciler(store, auto_reconcile_usd=5.0)
        .reconcile(BrokerSnapshot(positions={"TQQQ": broker_shares}))
        .ready
    ), "the next start finds nothing to reconcile"
    assert any("AUTO-RECONCILED TQQQ" in r.getMessage() for r in caplog.records)


def test_a_rounding_residue_is_no_difference_at_all(store):
    """2026-12-15/17: the lots held 3e-9 shares fewer than Alpaca's position,
    and every start halted on it -- a human reset could not clear it."""
    _seed_lots(store, 2339.0, 0.672295322)
    report = Reconciler(store).reconcile(BrokerSnapshot(positions={"TQQQ": 2339.672295325}))
    assert report.ready and report.repairs_applied == []


def test_an_order_recorded_and_never_sent_is_noted_and_one_that_was_is_adopted(store):
    """LiveTradingLoop._place writes an order down before it leaves."""
    ours = {
        cid: OrderRecord(
            client_order_id=cid,
            requested_qty=0.0,
            symbol="TQQQ",
            state=OrderState.CREATED,
            side="buy",
        )
        for cid in ("never-left", "arrived")
    }
    arrived = {"state": OrderState.FILLED, "filled_qty": 4.0, "avg_fill_price": 50.0}
    report = Reconciler(store).reconcile(
        BrokerSnapshot(positions={"TQQQ": 4.0}, orders={"arrived": {**arrived, "symbol": "TQQQ"}}),
        local_orders=ours,
    )
    assert report.ready, report.diagnostic()
    assert [o.kind for o in report.observations] == ["ORDER_NEVER_SENT"]
    assert "'arrived': adopted broker-confirmed fill 0.0 -> 4.0" in report.repairs_applied[0]


def test_shares_the_broker_does_not_hold_come_off_the_newest_lots(store):
    _seed_lots(store, 10.0, 0.03, 0.04)
    report = Reconciler(store, auto_reconcile_usd=5.0).reconcile(
        BrokerSnapshot(positions={"TQQQ": 10.0}, prices={"TQQQ": 43.0})
    )
    assert report.ready and "lot-3, lot-2" in report.repairs_applied[0]
    assert _open_shares(store) == {"lot-1": 10.0}, "the emptied lots close; the oldest is untouched"
    ledger = store.load_ledger()
    assert sorted(lot.order_id for lot in ledger.closed_lots) == ["lot-2", "lot-3"]
    assert all(lot.buy_price > 0 and lot.profit_target == 0.2 for lot in ledger.open_lots)


def test_a_difference_worth_the_limit_or_more_still_halts(store):
    _seed_lots(store, 10.0)
    breaker = CircuitBreaker(store=store)
    report = Reconciler(store, breaker, auto_reconcile_usd=5.0).reconcile(
        BrokerSnapshot(positions={"TQQQ": 10.2}, prices={"TQQQ": 43.29})
    )
    assert report.outcome is ReconciliationOutcome.RECONCILIATION_REQUIRED
    assert "worth $8.66" in report.discrepancies[0].detail
    assert breaker.state is CircuitBreakerState.HALTED_NEW_BUYS
    assert _open_shares(store) == {"lot-1": 10.0}, "nothing changed"


def test_with_no_limit_any_difference_halts(store):
    _seed_lots(store, 10.0)
    report = Reconciler(store).reconcile(
        BrokerSnapshot(positions={"TQQQ": 10.00003}, prices={"TQQQ": 43.29})
    )
    assert not report.ready and report.discrepancies[0].kind == "POSITION_MISMATCH"


def test_without_the_brokers_price_the_dearest_lot_values_it(store):
    _seed_lots(store, 10.0, 1.0, price=100.0)  # bought at 101 and 102
    under = Reconciler(store, auto_reconcile_usd=5.0).reconcile(
        BrokerSnapshot(positions={"TQQQ": 11.04})
    )
    assert under.ready and "at $102.00" in under.repairs_applied[0]
    over = Reconciler(store, auto_reconcile_usd=5.0).reconcile(
        BrokerSnapshot(positions={"TQQQ": 11.1})
    )
    assert not over.ready, "0.06 shares at $102 is $6.12"


def test_a_small_position_with_no_lot_is_noted_and_no_lot_is_invented(store):
    report = Reconciler(store, auto_reconcile_usd=5.0).reconcile(
        BrokerSnapshot(positions={"TQQQ": 0.01}, prices={"TQQQ": 43.0})
    )
    assert report.ready and report.observations[0].kind == "POSITION_ONLY_AT_BROKER"
    assert store.load_ledger().open_lots == []
    priceless = Reconciler(store, auto_reconcile_usd=5.0).reconcile(
        BrokerSnapshot(positions={"TQQQ": 0.01})
    )
    assert not priceless.ready, "unvalued, it halts"


def test_small_lots_the_broker_holds_none_of_are_closed(store):
    _seed_lots(store, 0.05)
    report = Reconciler(store, auto_reconcile_usd=5.0).reconcile(
        BrokerSnapshot(positions={}, prices={})
    )
    assert report.ready and store.load_ledger().open_lots == []


def test_an_order_discrepancy_halts_whatever_the_position_difference(store):
    _seed_lots(store, 10.0)
    report = Reconciler(store, auto_reconcile_usd=5.0).reconcile(
        BrokerSnapshot(positions={"TQQQ": 10.000000003}, prices={"TQQQ": 43.0}),
        local_orders={"cid-1": _local_order(state=OrderState.ACCEPTED)},
    )
    assert not report.ready
    assert [d.kind for d in report.discrepancies] == ["ORDER_ABSENT_AT_BROKER"]


def test_the_hook_a_readied_engine_gives_is_what_changes(store):
    _seed_lots(store, 10.0)
    calls = []
    report = Reconciler(
        store,
        auto_reconcile_usd=5.0,
        adjust_lots=lambda symbol, delta, reason: calls.append((symbol, delta)) or [],
    ).reconcile(BrokerSnapshot(positions={"TQQQ": 10.01}, prices={"TQQQ": 43.0}))
    assert report.ready and calls == [("TQQQ", pytest.approx(0.01))]
    assert _open_shares(store) == {"lot-1": 10.0}, "the store is the hook's to change"


def test_a_failed_adjustment_halts_as_before(store):
    _seed_lots(store, 10.0)

    def refuse(symbol, delta, reason):
        raise ValueError("no")

    report = Reconciler(store, auto_reconcile_usd=5.0, adjust_lots=refuse).reconcile(
        BrokerSnapshot(positions={"TQQQ": 10.01}, prices={"TQQQ": 43.0})
    )
    assert not report.ready and report.discrepancies[0].kind == "POSITION_MISMATCH"


def _started(store, broker_cash, ledger_cash, **kwargs):
    store.set_meta("live.cash", str(ledger_cash))
    report = Reconciler(store).reconcile(BrokerSnapshot(cash=broker_cash), **kwargs)
    assert report.ready, "a cash gap is never a halt"
    return [o.detail for o in report.observations if o.kind == "CASH_GAP"]


def test_a_change_in_the_cash_gap_is_noted_and_the_gap_itself_is_not(store):
    [first] = _started(store, 150_000.0, 50_000.0)  # a book of part of an account
    assert "First compared" in first
    assert _started(store, 149_000.0, 49_000.0) == []  # both paid for a buy
    assert _started(store, 149_000.4, 49_000.0) == []  # cents
    [moved] = _started(store, 149_035.0, 49_000.0)  # a dividend the ledger never hears of
    assert "$+35.00" in moved
    assert _started(store, 149_035.0, 49_000.0) == []  # said once


def test_the_cash_is_not_compared_while_an_order_is_in_flight(store):
    order = OrderRecord(
        client_order_id="o", requested_qty=0.0, symbol="TQQQ", state=OrderState.SUBMITTED
    )
    live = {"state": OrderState.ACCEPTED, "filled_qty": 0.0, "avg_fill_price": 0.0}
    store.set_meta("live.cash", "1000.0")
    report = Reconciler(store).reconcile(
        BrokerSnapshot(cash=900.0, orders={"o": {**live, "symbol": "TQQQ"}}),
        local_orders={"o": order},
    )
    assert report.ready and report.observations == []
