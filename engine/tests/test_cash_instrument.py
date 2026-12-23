"""The cash instrument: its config section, its lots, and the two pure
decisions (sweep and funding) the backtest and a later live loop share.

What these pin:
- the section is optional and invisible when absent (serialisation, so the
  configuration hash of every existing config is unchanged);
- a live config cannot name one yet;
- a funding sale is always one the no-loss guard permits, oldest lot first,
  and a shortfall the permitted sales cannot cover sells nothing.
"""

from __future__ import annotations

import pytest

from engine.core.config import BacktestConfig, CashInstrumentConfig
from engine.core.exceptions import ConfigurationError
from engine.core.holdings import InstrumentHoldings
from engine.execution.cost_models import SlippageCommissionModel, ZeroCostModel
from engine.trading import cash_instrument as cash_book
from engine.trading.no_loss_guard import compute_sell_economics

BASE = {
    "strategy": {"strategy_id": "fixed_portfolio_percentage", "strategy_params": {}},
    "grid": {"steps": [0.01], "profit_targets": [0.02]},
}


def _config(cash=None, **extra) -> BacktestConfig:
    data = {**BASE, **extra}
    if cash is not None:
        data["cash_instrument"] = cash
    return BacktestConfig.from_dict(data)


# -- config ---------------------------------------------------------------------


def test_absent_section_is_off_and_not_serialised():
    config = _config()
    config.validate()
    assert config.cash_instrument is None
    assert "cash_instrument" not in config.to_dict()
    assert "cash_instrument" not in config.to_run_sweep_kwargs(object)


def test_section_round_trips_and_reaches_the_sweep():
    config = _config({"symbol": " sgov ", "reserve_pct": 0.05, "whole_shares": True})
    config.validate()
    assert config.cash_instrument == CashInstrumentConfig(
        symbol="SGOV", reserve_pct=0.05, whole_shares=True
    )
    assert BacktestConfig.from_dict(config.to_dict()) == config
    assert config.to_run_sweep_kwargs(object)["cash_instrument"] is config.cash_instrument


@pytest.mark.parametrize(
    ("section", "message"),
    [
        ({"reserve_pct": 0.1}, "needs a symbol"),
        ({"symbol": "SGOV", "reserv_pct": 0.1}, "no setting"),
        ("SGOV", "must be a mapping"),
    ],
)
def test_malformed_sections_are_refused_when_parsed(section, message):
    with pytest.raises(ConfigurationError, match=message):
        _config(section)


@pytest.mark.parametrize(
    ("section", "message"),
    [
        ({"symbol": "TQQQ"}, "traded fund itself"),
        ({"symbol": ""}, "must be a ticker"),
        ({"symbol": "SGOV", "reserve_pct": 1.5}, "reserve_pct"),
        ({"symbol": "SGOV", "reserve_pct": "2%"}, "must be a number"),
        ({"symbol": "SGOV", "min_trade_value": -1}, "min_trade_value"),
        ({"symbol": "SGOV", "slippage_bps": 250}, "basis points"),
        ({"symbol": "SGOV", "whole_shares": "yes"}, "true or false"),
    ],
)
def test_bad_values_are_refused_by_validate(section, message):
    config = _config(section, backtest={"symbol": "TQQQ"})
    with pytest.raises(ConfigurationError, match=message):
        config.validate()


def test_live_only_on_alpaca_paper_in_the_regular_session():
    _config({"symbol": "SGOV"}, live={"enabled": True, "paper_trading": True}).validate()
    for live, message in (
        ({"paper_trading": False}, "paper deployment"),
        ({"broker": "fidelity", "fidelity": {"allowed_accounts": ["X1"]}}, "paper deployment"),
        ({"extended_hours": True}, "regular session"),
        ({"sessions": ["regular", "after_hours"]}, "regular session"),
    ):
        config = _config({"symbol": "SGOV"}, live={"enabled": True, **live})
        with pytest.raises(ConfigurationError, match=message):
            config.validate()


# -- holdings -------------------------------------------------------------------


def test_holdings_keep_a_running_total_and_realise_against_cost():
    holdings = InstrumentHoldings("SGOV")
    first = holdings.buy(100.0, 10.0)
    holdings.buy(101.0, 5.0)
    assert holdings.shares == pytest.approx(15.0)
    assert holdings.cost == pytest.approx(1505.0)
    assert holdings.value(102.0) == pytest.approx(1530.0)

    holdings.sell(first, 4.0, net_proceeds=410.0)
    assert holdings.realized_pnl == pytest.approx(10.0)
    assert holdings.shares == pytest.approx(11.0)
    holdings.sell(first, 6.0, net_proceeds=600.0)
    assert [lot.buy_price for lot in holdings.lots] == [101.0]
    assert (holdings.buy_count, holdings.sell_count) == (2, 2)

    with pytest.raises(ValueError, match="holds"):
        holdings.sell(holdings.lots[0], 6.0, net_proceeds=0.0)
    with pytest.raises(ValueError, match="not an open lot"):
        holdings.sell(first, 1.0, net_proceeds=0.0)


# -- sweep ----------------------------------------------------------------------


def test_sweep_keeps_the_reserve_and_skips_small_amounts():
    config = CashInstrumentConfig(symbol="SGOV", reserve_pct=0.02, min_trade_value=100.0)
    assert cash_book.sweep_value(10_000.0, 100_000.0, config) == pytest.approx(8_000.0)
    assert cash_book.sweep_value(2_050.0, 100_000.0, config) == 0.0  # $50 over the reserve
    assert cash_book.sweep_value(1_000.0, 100_000.0, config) == 0.0  # under the reserve


def test_a_purchase_never_spends_more_than_it_was_given():
    config = CashInstrumentConfig(symbol="SGOV", slippage_bps=10.0)
    costs = config.build_cost_model()
    purchase = cash_book.plan_purchase(5_000.0, 100.0, costs, config)
    assert purchase.outlay == pytest.approx(5_000.0)
    assert purchase.cost_per_share == pytest.approx(100.1)  # 10 bps folded in

    whole = CashInstrumentConfig(symbol="SGOV", whole_shares=True)
    purchase = cash_book.plan_purchase(5_050.0, 100.0, ZeroCostModel(), whole)
    assert purchase.shares == 50.0
    assert purchase.outlay == pytest.approx(5_000.0)

    commissioned = SlippageCommissionModel(commission_per_trade=1.0)
    purchase = cash_book.plan_purchase(5_000.0, 100.0, commissioned, config)
    assert purchase.outlay <= 5_000.0 + 1e-8

    assert cash_book.plan_purchase(50.0, 100.0, ZeroCostModel(), config) is None  # under minimum


# -- funding --------------------------------------------------------------------


def _holdings(*lots):
    holdings = InstrumentHoldings("SGOV")
    for price, shares in lots:
        holdings.buy(price, shares)
    return holdings


def test_funding_sells_the_oldest_lots_first():
    config = CashInstrumentConfig(symbol="SGOV", min_trade_value=0.0)
    holdings = _holdings((100.0, 10.0), (100.5, 10.0))
    plan = cash_book.plan_funding(1_500.0, holdings, 101.0, ZeroCostModel(), config)
    assert plan.covered
    assert [sale.lot.buy_price for sale in plan.sales] == [100.0, 100.5]
    assert plan.sales[0].shares == pytest.approx(10.0)
    assert plan.raised >= 1_500.0


def test_funding_skips_a_lot_under_cost_and_uses_the_next():
    """A lot bought just before a distribution sits under cost: the guard
    refuses its sale, so the plan sells a lot that is above cost instead."""
    config = CashInstrumentConfig(symbol="SGOV", min_trade_value=0.0)
    holdings = _holdings((101.0, 10.0), (99.0, 20.0))
    plan = cash_book.plan_funding(500.0, holdings, 100.0, ZeroCostModel(), config)
    assert plan.covered
    assert [sale.lot.buy_price for sale in plan.sales] == [99.0]
    for sale in plan.sales:
        assert compute_sell_economics(sale.lot, sale.shares, 100.0, ZeroCostModel()).permitted


def test_funding_sells_nothing_when_the_permitted_lots_cannot_cover_it():
    config = CashInstrumentConfig(symbol="SGOV", min_trade_value=0.0)
    holdings = _holdings((101.0, 10.0), (99.0, 2.0))
    plan = cash_book.plan_funding(500.0, holdings, 100.0, ZeroCostModel(), config)
    assert not plan.covered
    assert plan.sales == ()


def test_funding_raises_at_least_the_minimum_trade_and_whole_shares():
    config = CashInstrumentConfig(symbol="SGOV", min_trade_value=100.0)
    holdings = _holdings((100.0, 10.0))
    plan = cash_book.plan_funding(30.0, holdings, 100.0, ZeroCostModel(), config)
    assert plan.covered and plan.raised == pytest.approx(100.0)

    whole = CashInstrumentConfig(symbol="SGOV", min_trade_value=0.0, whole_shares=True)
    plan = cash_book.plan_funding(250.0, holdings, 100.0, ZeroCostModel(), whole)
    assert plan.sales[0].shares == 3.0


def test_spread_paid_on_a_new_lot_makes_it_unsellable_until_the_price_climbs():
    config = CashInstrumentConfig(symbol="SGOV", slippage_bps=1.0, min_trade_value=0.0)
    costs = config.build_cost_model()
    purchase = cash_book.plan_purchase(10_000.0, 100.0, costs, config)
    holdings = _holdings((purchase.cost_per_share, purchase.shares))
    assert not cash_book.plan_funding(1_000.0, holdings, 100.0, costs, config).covered
    assert cash_book.plan_funding(1_000.0, holdings, 100.03, costs, config).covered


# -- the session's rebalance and a buy's funding ----------------------------------


def test_the_session_invests_what_is_spare_or_refills_the_reserve():
    config = CashInstrumentConfig(symbol="SGOV", reserve_pct=0.1, min_trade_value=100.0)
    costs = ZeroCostModel()
    holdings = _holdings((100.0, 50.0))

    spare = cash_book.plan_session(30_000.0, 100_000.0, holdings, 100.0, costs, config)
    assert isinstance(spare, cash_book.InstrumentPurchase)
    assert spare.outlay == pytest.approx(20_000.0)

    refill = cash_book.plan_session(7_000.0, 100_000.0, holdings, 100.0, costs, config)
    assert isinstance(refill, cash_book.FundingPlan) and refill.covered
    assert refill.raised == pytest.approx(3_000.01)

    # Short by more than the instrument holds: refill as much as there is.
    partial = cash_book.plan_session(1_000.0, 100_000.0, holdings, 100.0, costs, config)
    assert partial.shares == pytest.approx(50.0)

    assert cash_book.plan_session(10_050.0, 100_000.0, holdings, 100.0, costs, config) is None
    assert cash_book.plan_session(5_000.0, 100_000.0, holdings, float("nan"), costs, config) is None


def test_a_buy_raises_what_cash_lacks_and_the_reserve_on_top():
    config = CashInstrumentConfig(symbol="SGOV", reserve_pct=0.02, min_trade_value=0.0)
    holdings = _holdings((100.0, 100.0))
    plan = cash_book.plan_buy_funding(
        3_000.0, 1_000.0, 100_000.0, holdings, 100.0, ZeroCostModel(), config
    )
    assert plan.covered
    assert plan.raised == pytest.approx(2_000.0 + 2_000.0 + 0.01)

    # The reserve is best effort; what the buy lacks is not.
    small = _holdings((100.0, 25.0))
    plan = cash_book.plan_buy_funding(
        3_000.0, 1_000.0, 100_000.0, small, 100.0, ZeroCostModel(), config
    )
    assert plan.covered and plan.raised == pytest.approx(2_500.0)
    too_small = _holdings((100.0, 15.0))
    assert not cash_book.plan_buy_funding(
        3_000.0, 1_000.0, 100_000.0, too_small, 100.0, ZeroCostModel(), config
    ).covered

    assert (
        cash_book.plan_buy_funding(
            900.0, 1_000.0, 100_000.0, holdings, 100.0, ZeroCostModel(), config
        )
        is cash_book.NO_FUNDING
    )


# -- persistence and reconciliation -------------------------------------------------


def test_instrument_lots_survive_a_restart_oldest_first(tmp_path):
    from engine.core.holdings import HoldingLot
    from engine.core.persistence import LedgerStore

    path = str(tmp_path / "ledger.db")
    with LedgerStore(path) as store:
        first = HoldingLot("buy-1", "SGOV", 100.0, 10.0)
        second = HoldingLot("buy-2", "SGOV", 100.5, 4.0)
        store.record_instrument_lot(first)
        store.record_instrument_lot(second)
        first.shares = 6.0
        store.record_instrument_shares(first, is_open=True)
        with pytest.raises(Exception, match="already recorded"):
            store.record_instrument_lot(HoldingLot("buy-1", "SGOV", 99.0, 1.0))

    with LedgerStore(path) as store:
        holdings = store.load_holdings("SGOV")
        assert [(lot.lot_id, lot.shares) for lot in holdings.lots] == [
            ("buy-1", 6.0),
            ("buy-2", 4.0),
        ]
        assert holdings.shares == pytest.approx(10.0)
        assert store.instrument_symbols() == {"SGOV"}
        # The grid's ledger never sees them.
        assert store.load_ledger().open_lots == []


def test_the_broker_position_in_the_instrument_is_expected(tmp_path):
    from engine.core.holdings import HoldingLot
    from engine.core.ledger import Lot
    from engine.core.persistence import LedgerStore
    from engine.execution.reconciliation import BrokerSnapshot, Reconciler

    store = LedgerStore(str(tmp_path / "ledger.db"))
    store.record_open_lot(Lot("grid-1", "TQQQ", 50.0, 20.0, 0.1))
    store.record_instrument_lot(HoldingLot("buy-1", "SGOV", 100.0, 30.0))
    assert store.compare_with_broker({"TQQQ": 20.0, "SGOV": 30.0}).agrees
    report = store.compare_with_broker({"TQQQ": 20.0})
    assert report.missing_at_broker == {"SGOV": 30.0}

    # A difference worth under $5 is reconciled into the instrument's own lots.
    reconciler = Reconciler(store, auto_reconcile_usd=5.0)
    ready = reconciler.reconcile(
        BrokerSnapshot(positions={"TQQQ": 20.0, "SGOV": 30.02}, prices={"SGOV": 100.0})
    )
    assert ready.ready
    assert store.load_holdings("SGOV").shares == pytest.approx(30.02)
    assert [lot.shares for lot in store.load_ledger().open_lots] == [20.0]

    # One worth more still halts.
    halted = reconciler.reconcile(BrokerSnapshot(positions={"TQQQ": 20.0, "SGOV": 40.0}))
    assert not halted.ready
