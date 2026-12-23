"""
Broker/account reconciliation. Task 7.11.

Local state can diverge from broker state after crashes, network
failures, manual broker actions, or missed callbacks. This is the
formal reconciliation operation that must run before trading resumes.

Consumes, never rebuilds (per this task's Non-goals):
  - Task 7.3's LedgerStore for persisted local state
  - Task 7.10's OrderState/OrderRecord for order identity and status
  - Task 7.8's CircuitBreaker for the halt itself

Governing rule, from the "Unambiguously derivable" contract: auto-repair
ONLY when a broker-confirmed event trail exactly and uniquely explains
the delta. Everything else halts. The contract's own tiebreaker is
adopted literally -- "when in doubt, treat it as ambiguous; an
unnecessary halt is recoverable, an incorrect auto-repair is not."

One exception, the owner's rule since 2026-12-17: a POSITION difference
worth less than `auto_reconcile_usd` (live.auto_reconcile_usd, $5 by
default) at the broker's price is reconciled to the broker's count. A
0.000000003-share float residue between the lots and Alpaca's position had
halted paper-ultimate at every start for two sessions, and a human reset
could not clear it, since the next start found the same residue. The
newest open lots take or give the difference at their own cost
(AssetLotLedger.adjust_open_shares); it is named in repairs_applied and
logged. Anything worth more still halts, and so does every order
discrepancy, whatever its size.

Step 5 still holds: this module has no code path that creates a lot, a
fill, or a cash movement from anything other than a broker-confirmed
fill matched to a known local order. A small difference only resizes lots
that exist; a position the broker holds with no local lot is never
imported (one too small to halt for is noted instead).
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from enum import StrEnum

from engine.core.ledger import SHARE_EPSILON
from engine.core.persistence import LEDGER_CASH_KEY
from engine.execution.order_lifecycle import TERMINAL_STATES, OrderState

logger = logging.getLogger("Optimizer")

# The gap between the broker's cash and the ledger's when it was last noted.
CASH_GAP_KEY = "reconcile.cash_gap"

# What a fill of a known order does to the broker's position.
_POSITION_SIGN = {"buy": 1.0, "sell": -1.0}


class ReconciliationOutcome(StrEnum):
    """Terminal outcome of one reconciliation pass."""

    READY = "READY"
    RECONCILIATION_REQUIRED = "RECONCILIATION_REQUIRED"


@dataclass(frozen=True)
class Discrepancy:
    """One specific unexplained difference.

    `detail` must name the actual delta -- the acceptance criterion
    requires "an actionable diagnostic naming the specific unexplained
    delta", not a generic "state mismatch".
    """

    kind: str
    detail: str
    auto_repairable: bool = False


@dataclass
class ReconciliationReport:
    """Outcome of one reconciliation pass.

    discrepancies are the UNRESOLVED differences that force a halt;
    repairs_applied are the unambiguous ones already adopted from
    broker-confirmed evidence. A report can carry both.
    """

    outcome: ReconciliationOutcome
    discrepancies: list = field(default_factory=list)
    repairs_applied: list = field(default_factory=list)
    # Differences that are real, worth telling an operator about, and
    # NOT evidence of an unresolved divergence. Distinct from a repair,
    # which changed local state, and from a discrepancy, which halts.
    observations: list = field(default_factory=list)

    @property
    def ready(self) -> bool:
        """Whether trading may resume: true only with zero unresolved
        discrepancies. Observations never gate this."""
        return self.outcome is ReconciliationOutcome.READY

    def diagnostic(self) -> str:
        """Operator-facing summary naming every specific delta.

        Deliberately enumerates the actual numbers rather than saying
        "state mismatch" -- whoever is paged at 3am needs to know which
        symbol and how many shares, not that something is wrong.
        """
        notes = (
            ""
            if not self.observations
            else "\nNoted, not blocking:\n"
            + "\n".join(f"  - [{o.kind}] {o.detail}" for o in self.observations)
        )
        if self.ready:
            return "READY -- local and broker state agree." + notes
        lines = [f"  - [{d.kind}] {d.detail}" for d in self.discrepancies]
        return "RECONCILIATION_REQUIRED -- unresolved differences:\n" + "\n".join(lines) + notes


@dataclass(frozen=True)
class BrokerSnapshot:
    """What the broker says. Supplied by the caller's adapter -- this
    module does not talk to Alpaca itself (that's the broker adapter's
    job, and fabricating one here would exceed this task's scope).

    positions: {symbol: total_shares}
    orders:    {client_order_id: {"state": OrderState, "filled_qty": float,
                                  "avg_fill_price": float, "symbol": str}}
    """

    positions: dict = field(default_factory=dict)
    orders: dict = field(default_factory=dict)
    cash: float | None = None
    # {symbol: price} the broker marks each position at, when it says: what
    # values a small position difference (Reconciler.auto_reconcile_usd).
    prices: dict = field(default_factory=dict)


class Reconciler:
    """Compares persisted local state against a broker snapshot.

    State ownership: the LedgerStore owns persisted local state and is
    the only thing mutated here, and only via its own methods. The
    CircuitBreaker owns the halt. This object owns neither; it decides
    and delegates.
    """

    QTY_EPSILON = SHARE_EPSILON
    CASH_EPSILON = 0.01  # one cent
    CASH_GAP_NOTED = 1.0  # a change in the cash gap worth a line in the log

    def __init__(
        self,
        store,
        circuit_breaker=None,
        alert_sink=None,
        auto_reconcile_usd: float = 0.0,
        adjust_lots=None,
    ):
        """Bind the reconciler to its collaborators.

        Both circuit_breaker and alert_sink are optional so the
        comparison can be run read-only for inspection; supply the
        breaker for live use, where an ambiguous result must actually
        halt new buys.

        auto_reconcile_usd: a position difference worth less than this
        is reconciled to the broker's count rather than halting (module
        docstring); 0, the default here, halts on any. adjust_lots(symbol,
        delta, reason) applies it: the store's own ledger by default, or the
        ledger a process already holds (an engine readied before its broker
        connects), which must change with it.
        """
        self.store = store
        self.circuit_breaker = circuit_breaker
        self._alert_sink = alert_sink
        self.auto_reconcile_usd = float(auto_reconcile_usd or 0.0)
        self._adjust_lots = adjust_lots

    def _alert(self, report: ReconciliationReport) -> None:
        """Surface an unresolved reconciliation to the alert sink, or to
        ERROR-level logging when none is wired."""
        record = {
            "event": "reconciliation_required",
            "discrepancies": [{"kind": d.kind, "detail": d.detail} for d in report.discrepancies],
        }
        if self._alert_sink is not None:
            self._alert_sink(record)
        else:
            logger.error(f"RECONCILIATION REQUIRED:\n{report.diagnostic()}")

    def reconcile(
        self,
        snapshot: BrokerSnapshot,
        local_orders: dict | None = None,
        expected_cash: float | None = None,
    ) -> ReconciliationReport:
        """Run one reconciliation pass.

        local_orders: {client_order_id: OrderRecord} from Task 7.10.
        Ambiguity halts new buys via the circuit breaker (step 4) --
        never a forced liquidation, per Task 7.8's no-loss shutdown
        invariant.
        """
        local_orders = local_orders or {}
        discrepancies: list = []
        repairs: list = []
        observations: list = []

        in_flight: dict = {}
        self._reconcile_orders(
            snapshot, local_orders, discrepancies, repairs, observations, in_flight
        )
        self._reconcile_positions(snapshot, discrepancies, in_flight, repairs, observations)
        self._reconcile_cash(snapshot, expected_cash, discrepancies)
        if not discrepancies and not local_orders:
            self._note_cash_gap(snapshot, observations)

        if discrepancies:
            report = ReconciliationReport(
                outcome=ReconciliationOutcome.RECONCILIATION_REQUIRED,
                discrepancies=discrepancies,
                repairs_applied=repairs,
                observations=observations,
            )
            self._halt(report)
            return report

        return ReconciliationReport(
            outcome=ReconciliationOutcome.READY,
            repairs_applied=repairs,
            observations=observations,
        )

    def _halt(self, report: ReconciliationReport) -> None:
        """Step 4: enter HALTED_NEW_BUYS and alert. Reuses Task 7.8's
        breaker rather than inventing a second halt mechanism, so there
        is exactly one thing an operator must reset."""
        if self.circuit_breaker is not None:
            self.circuit_breaker.halt_for_reconciliation(report.diagnostic())
        self._alert(report)

    # --- decision table rows ---

    def _reconcile_orders(
        self, snapshot, local_orders, discrepancies, repairs, observations=None, in_flight=None
    ) -> None:
        """Compare orders in both directions, appending findings in place.

        Auto-repairs ONLY the unambiguous case: a broker-confirmed fill
        on an order we already hold as live, under our own client order
        id. Everything else -- a fill on a locally terminal order, a
        broker order we never decided, a fill count that went backwards,
        a live local order the broker has never seen -- is recorded as a
        discrepancy and halts.

        An adopted fill whose side is known goes into in_flight
        ({symbol: signed shares}): the part of the broker's position the
        local lots cannot show yet, because nothing has booked it. The
        trader books it from the broker (its own poll of the orders it
        tracks) before it decides anything; this module books nothing.
        """
        for client_order_id, broker_order in snapshot.orders.items():
            local = local_orders.get(client_order_id)

            if local is None:
                # "Broker has an unknown fill/order -> import/reconstruct".
                # Only safe when it carries OUR stable client order ID
                # (Task 7.4's decision_id), which a trade placed outside
                # this system would not have.
                if self.store.has_processed(client_order_id):
                    repairs.append(
                        f"Imported broker order {client_order_id!r} "
                        f"(known decision, absent from in-memory state)"
                    )
                else:
                    # A TERMINAL unknown order is reported, not blocking.
                    #
                    # It is still a real fact -- something traded that this
                    # system did not decide -- and it is still surfaced. But
                    # a terminal order cannot diverge any further: it will
                    # never fill again, and whatever it did is already
                    # expressed in the position. The position is checked
                    # independently by _reconcile_positions, which DOES
                    # halt, so a genuine state divergence still stops
                    # startup by that route.
                    #
                    # A LIVE unknown order is a different thing entirely:
                    # something is working at the broker right now that this
                    # system has no record of, and it can still fill and
                    # move the position underneath us. That halts, as before.
                    #
                    # Without this split the system could never start against
                    # any account that has a past, which is every real
                    # account -- the Fidelity IRA included. Refusing to run
                    # forever is not a safe default; it is an unusable one,
                    # and it trains an operator to bypass the check.
                    #
                    # Missing or unrecognised state is treated as LIVE, so
                    # the fail-safe direction is to halt.
                    state = broker_order.get("state")
                    terminal = state in TERMINAL_STATES
                    note = Discrepancy(
                        kind="UNKNOWN_BROKER_ORDER",
                        detail=(
                            f"Broker reports order client_order_id={client_order_id!r} "
                            f"({broker_order.get('filled_qty', 0)} filled @ "
                            f"{broker_order.get('avg_fill_price', 0)}, state={state}) that "
                            "this system has no record of deciding. It may have been placed "
                            "outside this system -- not importing it."
                            + (
                                " Terminal, so it cannot change further; the position "
                                "check covers its effect."
                                if terminal
                                else " STILL LIVE -- it can fill and move the position."
                            )
                        ),
                    )
                    if terminal and observations is not None:
                        observations.append(note)
                    else:
                        discrepancies.append(note)
                continue

            broker_filled = float(broker_order.get("filled_qty", 0.0))

            # "Cumulative fill decreases -> never reverse automatically."
            if broker_filled < local.filled_qty - self.QTY_EPSILON:
                discrepancies.append(
                    Discrepancy(
                        kind="FILL_REGRESSION",
                        detail=(
                            f"Order {client_order_id!r}: broker cumulative filled_qty "
                            f"{broker_filled} is BELOW the locally recorded {local.filled_qty}. "
                            "Not reversing prior accounting automatically."
                        ),
                    )
                )
                continue

            broker_state = broker_order.get("state")
            if broker_filled > local.filled_qty + self.QTY_EPSILON:
                # Unambiguous: a broker-confirmed fill on an order we
                # already know, under a known client order ID.
                if local.state in (
                    OrderState.ACCEPTED,
                    OrderState.PARTIALLY_FILLED,
                    OrderState.SUBMITTED,
                    OrderState.CREATED,
                ):
                    repairs.append(
                        f"Order {client_order_id!r}: adopted broker-confirmed fill "
                        f"{local.filled_qty} -> {broker_filled}"
                    )
                    sign = _POSITION_SIGN.get(getattr(local, "side", None))
                    symbol = broker_order.get("symbol") or local.symbol
                    if in_flight is not None and sign is not None and symbol:
                        in_flight[symbol] = in_flight.get(symbol, 0.0) + sign * (
                            broker_filled - local.filled_qty
                        )
                else:
                    discrepancies.append(
                        Discrepancy(
                            kind="FILL_ON_TERMINAL_ORDER",
                            detail=(
                                f"Order {client_order_id!r} is locally {local.state.value} "
                                f"(terminal) but the broker reports filled_qty {broker_filled} "
                                f"vs local {local.filled_qty}. No safe interpretation."
                            ),
                        )
                    )

            # "Local order absent at broker -> query by client order ID;
            # if unresolved, UNKNOWN/halt" -- an order the broker still
            # reports as live while we think it's terminal is ambiguous.
            if (
                broker_state is not None
                and local.state
                in (OrderState.FILLED, OrderState.CANCELED, OrderState.REJECTED, OrderState.EXPIRED)
                and broker_state
                not in (
                    OrderState.FILLED,
                    OrderState.CANCELED,
                    OrderState.REJECTED,
                    OrderState.EXPIRED,
                )
            ):
                discrepancies.append(
                    Discrepancy(
                        kind="STALE_TERMINAL_STATE",
                        detail=(
                            f"Order {client_order_id!r} is locally {local.state.value} but the "
                            f"broker still reports it as {getattr(broker_state, 'value', broker_state)}."
                        ),
                    )
                )

        # Local orders the broker has never heard of.
        for client_order_id, local in local_orders.items():
            if client_order_id in snapshot.orders:
                continue
            if local.state in (
                OrderState.FILLED,
                OrderState.CANCELED,
                OrderState.REJECTED,
                OrderState.EXPIRED,
            ):
                continue  # settled and aged out of the broker's window -- expected
            if local.state is OrderState.CREATED:
                # Written down just before it was sent (LiveTradingLoop._place)
                # by a process that then died, and the broker has no order by
                # its id: it never left. Nothing diverged, and the loop drops it.
                if observations is not None:
                    observations.append(
                        Discrepancy(
                            kind="ORDER_NEVER_SENT",
                            detail=(
                                f"Order {client_order_id!r} was recorded before being sent and "
                                "the broker has no record of it: it never arrived."
                            ),
                        )
                    )
                continue
            discrepancies.append(
                Discrepancy(
                    kind="ORDER_ABSENT_AT_BROKER",
                    detail=(
                        f"Local order {client_order_id!r} is {local.state.value} but the broker "
                        "has no record of it. Query by client order ID before resubmitting; "
                        "unresolved means UNKNOWN."
                    ),
                )
            )

    def _reconcile_positions(
        self, snapshot, discrepancies, in_flight=None, repairs=None, observations=None
    ) -> None:
        """ "Position quantity mismatch -> RECONCILIATION_REQUIRED; never
        invent a fill." Reuses the store's own comparison so there is
        one definition of a position mismatch, not two.

        The local lots are compared with the broker's position LESS the
        adopted fills not yet booked (in_flight): exactly what the lots
        must hold until the trader books them. A gap worth less than
        auto_reconcile_usd is reconciled to the broker's count (module
        docstring); any other gap still halts.
        """
        positions = dict(snapshot.positions)
        for symbol, shares in (in_flight or {}).items():
            positions[symbol] = positions.get(symbol, 0.0) - shares
            if abs(positions[symbol]) <= self.QTY_EPSILON:
                del positions[symbol]  # the whole position is the unbooked fill
        report = self.store.compare_with_broker(positions)
        if report.agrees:
            return
        for symbol, sides in report.quantity_mismatches.items():
            delta = sides["broker"] - sides["local"]
            if self._reconciled(snapshot, symbol, sides["local"], delta, repairs):
                continue
            discrepancies.append(
                Discrepancy(
                    kind="POSITION_MISMATCH",
                    detail=(
                        f"{symbol}: local open lots total {sides['local']} shares, broker reports "
                        f"{sides['broker']} (delta {delta:+}{self._worth(snapshot, symbol, delta)}). "
                        "Not inventing a fill to close the gap."
                    ),
                )
            )
        for symbol, qty in report.missing_locally.items():
            value = self._value(snapshot, symbol, qty)
            if value is not None and value < self.auto_reconcile_usd and observations is not None:
                # No lot to give the shares to, and none is invented: noted.
                observations.append(
                    Discrepancy(
                        kind="POSITION_ONLY_AT_BROKER",
                        detail=(
                            f"{symbol}: broker holds {qty} shares this system has no local lot "
                            f"for, worth ${value:,.2f} -- under the ${self.auto_reconcile_usd:,.2f} "
                            "a difference halts for, so not halting; not importing them either."
                        ),
                    )
                )
                continue
            discrepancies.append(
                Discrepancy(
                    kind="POSITION_ONLY_AT_BROKER",
                    detail=(
                        f"{symbol}: broker holds {qty} shares this system has no local lot for"
                        f"{self._worth(snapshot, symbol, qty, lead=', ')}. "
                        "Possibly traded outside this system -- not importing."
                    ),
                )
            )
        for symbol, qty in report.missing_at_broker.items():
            if self._reconciled(snapshot, symbol, qty, -qty, repairs):
                continue
            discrepancies.append(
                Discrepancy(
                    kind="POSITION_ONLY_LOCAL",
                    detail=(
                        f"{symbol}: local records {qty} open shares the broker does not report"
                        f"{self._worth(snapshot, symbol, qty, lead=', ')}. "
                        "Not deleting local lots to match."
                    ),
                )
            )

    def _price(self, snapshot, symbol) -> float | None:
        """What a share of SYMBOL is worth: the broker's mark, else the
        dearest open lot's buy price (the higher value, so the further from
        reconciling on its own), else unknown."""
        price = (snapshot.prices or {}).get(symbol)
        if price is not None and float(price) > 0:
            return float(price)
        bought = [
            lot.buy_price for lot in self.store.load_ledger().open_lots if lot.symbol == symbol
        ]
        if bought:
            return max(bought)
        # A second instrument (the cash instrument) keeps its own lots.
        instrument_price = getattr(self.store, "instrument_lot_price", None)
        return instrument_price(symbol) if callable(instrument_price) else None

    def _value(self, snapshot, symbol, shares) -> float | None:
        price = self._price(snapshot, symbol)
        return None if price is None else abs(shares) * price

    def _worth(self, snapshot, symbol, shares, lead: str = ", ") -> str:
        value = self._value(snapshot, symbol, shares)
        return "" if value is None else f"{lead}worth ${value:,.2f}"

    def _reconciled(self, snapshot, symbol, local, delta, repairs) -> bool:
        """Reconcile SYMBOL's lots to the broker's count when the difference
        is worth less than auto_reconcile_usd. Whether it did."""
        price = self._price(snapshot, symbol)
        if price is None or repairs is None or self.auto_reconcile_usd <= 0:
            return False
        value = abs(delta) * price
        if value >= self.auto_reconcile_usd:
            return False
        note = (
            f"{symbol}: local open lots total {local} shares, broker reports {local + delta} "
            f"(delta {delta:+}, worth ${value:,.2f} at ${price:,.2f}): under the "
            f"${self.auto_reconcile_usd:,.2f} limit, so the lots were reconciled to the "
            "broker's count"
        )
        adjust = self._adjust_lots or getattr(self.store, "adjust_open_shares", None)
        if adjust is None:
            return False
        try:
            changed = adjust(symbol, delta, note)
        except Exception as exc:  # whatever stops it, the difference halts as before
            logger.error(f"AUTO-RECONCILE of {symbol} failed, halting instead: {exc}")
            return False
        lots = ", ".join(getattr(lot, "order_id", str(lot)) for lot in changed or ())
        repairs.append(f"Auto-reconciled {note} (lots changed: {lots or 'none'})")
        logger.warning(f"AUTO-RECONCILED {note}.")
        return True

    def _note_cash_gap(self, snapshot, observations) -> None:
        """Say when the broker's cash and the ledger's have moved APART since
        the last start with nothing in flight.

        The gap itself is no difference: a deployment may trade part of an
        account. A change in it is: a dividend, interest, a fee or a deposit
        the ledger never hears of, or a fill it lost. Noted, never a halt: the
        ledger's cash is what sizes the book, and a human decides whether it
        is wrong."""
        ours = self.store.get_meta(LEDGER_CASH_KEY)
        if snapshot.cash is None or ours is None:
            return
        gap = float(snapshot.cash) - float(ours)
        before = self.store.get_meta(CASH_GAP_KEY)
        if before is not None and abs(gap - float(before)) < self.CASH_GAP_NOTED:
            return
        self.store.set_meta(CASH_GAP_KEY, str(gap))
        cash = f"The broker has ${float(snapshot.cash):,.2f} in cash and the ledger ${float(ours):,.2f}"
        observations.append(
            Discrepancy(
                kind="CASH_GAP",
                detail=(
                    f"{cash}. First compared now; from here a change is noted."
                    if before is None
                    else f"{cash}: the gap moved by ${gap - float(before):+,.2f} since it was "
                    "last noted. A dividend, interest, a fee or a deposit -- or a fill the "
                    "ledger missed."
                ),
            )
        )

    def _reconcile_cash(self, snapshot, expected_cash, discrepancies) -> None:
        """ "Cash mismatch -> RECONCILIATION_REQUIRED; no trading from
        guessed cash." """
        if snapshot.cash is None or expected_cash is None:
            return
        delta = snapshot.cash - expected_cash
        if abs(delta) > self.CASH_EPSILON:
            discrepancies.append(
                Discrepancy(
                    kind="CASH_MISMATCH",
                    detail=(
                        f"Broker cash {snapshot.cash:.2f} vs locally expected {expected_cash:.2f} "
                        f"(delta {delta:+.2f}). Refusing to trade from a guessed cash balance."
                    ),
                )
            )
