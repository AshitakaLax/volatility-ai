"""The cash instrument in the backtest (CashInstrumentConfig;
OptimizationController._simulate_single).

The claims pinned here:
- no cash instrument is today's behaviour, exactly (the regression baseline);
- a cash instrument that never moves and costs nothing, with a reserve that
  pays for every buy, IS cash: every trade and the final equity are the
  baseline's, so the instrument changes where idle money sits, never what
  the strategy decides;
- a buy the reserve cannot pay for sells the instrument and is made on the
  NEXT bar, as the live loop must wait for the sale's fill, and the cash it
  raised is not swept back before that buy is decided;
- idle money earns the instrument's return, less the reserve;
- a funding sale is never below cost, and under T+1 the instrument cannot
  pay for a same-day buy;
- a sweep that names an instrument with no bars fails before it starts.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from engine.core.config import CashInstrumentConfig
from engine.core.exceptions import ConfigurationError
from engine.warehouse.hashing import execution_flags
from research.optimization.optimization_controller import OptimizationController
from research.strategies.size_calculators import FixedPortfolioPercentage
from tests.fixtures.regression_baseline import BASELINE, load_fixture_data

GRID_STEP = BASELINE["Grid Step"]
PROFIT_TARGET = BASELINE["Profit Target"]
STRATEGY_PARAMS = {"allocation_pct": BASELINE["allocation_pct"]}
FREE = {"slippage_bps": 0.0, "min_trade_value": 0.0}
# On the fixture a 10% reserve pays for every buy, so nothing waits.
COVERING = {**FREE, "reserve_pct": 0.1}


def _instrument_bars(index: pd.DatetimeIndex, prices) -> pd.DataFrame:
    prices = np.asarray(prices, dtype=float)
    return pd.DataFrame(
        {"open": prices, "high": prices, "low": prices, "close": prices, "volume": 1_000},
        index=index,
    )


def _flat_bars(df: pd.DataFrame) -> pd.DataFrame:
    return _instrument_bars(df.index, np.full(len(df), 50.0))


def _run(df, instrument=None, bars=None, full=False, **kw):
    controller = OptimizationController(historical_data=df)
    if bars is not None:
        controller.attach_instrument(instrument.symbol, bars)
    result = controller.run_sweep(
        grid_steps=[GRID_STEP],
        profit_targets=[PROFIT_TARGET],
        strategy_class=FixedPortfolioPercentage,
        strategy_params_grid=[STRATEGY_PARAMS],
        cash_instrument=instrument,
        return_full_results=full,
        **kw,
    )
    if full:
        summary, results = result
        return summary.iloc[0], results[0]
    return result.iloc[0]


def _flat_fund(days: int) -> pd.DataFrame:
    """A traded fund that never moves, so nothing ever trades: `days`
    weekday sessions of 390 minute bars from 09:30 ET."""
    ts = pd.DatetimeIndex(
        [
            minute
            for day in pd.bdate_range("2024-01-02", periods=days)
            for minute in pd.date_range(
                day + pd.Timedelta(hours=9, minutes=30),
                periods=390,
                freq="1min",
                tz="America/New_York",
            )
        ]
    ).tz_convert("UTC")
    close = np.full(len(ts), 100.0)
    return pd.DataFrame(
        {"open": close, "high": close, "low": close, "close": close, "volume": 1_000}, index=ts
    )


def test_no_cash_instrument_is_the_baseline():
    row = _run(load_fixture_data())
    assert "cash_instrument" not in row.index
    assert "Cash Instrument Trades" not in row.index
    assert row["Final Equity"] == pytest.approx(BASELINE["Final Equity"], abs=1e-6)


def test_a_flat_free_instrument_is_exactly_cash():
    """The strongest form of "the strategy never sees it": with an
    instrument that holds its price and costs nothing, and a reserve that
    pays for every buy, the run is the baseline's to the cent."""
    df = load_fixture_data()
    instrument = CashInstrumentConfig(symbol="FLAT", **COVERING)
    row, result = _run(df, instrument, _flat_bars(df), full=True)
    baseline_row, baseline = _run(df, full=True)
    assert row["Final Equity"] == pytest.approx(BASELINE["Final Equity"], abs=1e-6)
    assert row["Trade Count"] == baseline_row["Trade Count"]
    assert list(result.trade_blotter["price"]) == list(baseline.trade_blotter["price"])
    assert row["Cash Instrument Trades"] > 0
    assert row["Cash Instrument Funding Sales"] == 0
    assert row["Cash Instrument Unfunded Buys"] == 0
    assert row["Cash Instrument PnL"] == pytest.approx(0.0, abs=1e-6)
    np.testing.assert_allclose(result.equity_curve.values, baseline.equity_curve.values)


@pytest.mark.parametrize("intrabar_fill", ["level", "causal"])
def test_a_flat_free_instrument_is_exactly_cash_under_intrabar_fills(intrabar_fill):
    df = load_fixture_data()
    kw = {"fill_model": "intrabar", "intrabar_fill": intrabar_fill}
    instrument = CashInstrumentConfig(symbol="FLAT", **COVERING)
    row = _run(df, instrument, _flat_bars(df), **kw)
    plain = _run(df, **kw)
    assert row["Trade Count"] == plain["Trade Count"]
    assert row["Final Equity"] == pytest.approx(plain["Final Equity"], abs=1e-6)
    assert row["Cash Instrument Funding Sales"] == 0


def test_a_buy_the_reserve_cannot_pay_for_is_made_on_the_next_bar():
    """No reserve: every buy needs a funding sale, and each buy lands one
    bar (here one daily session) after the bar its trigger first held. The
    next session's rebalance must not sweep the raised cash back first."""
    df = load_fixture_data()
    instrument = CashInstrumentConfig(symbol="FLAT", reserve_pct=0.0, **FREE)
    row, result = _run(df, instrument, _flat_bars(df), full=True)
    _, baseline = _run(df, full=True)
    buys = result.trade_blotter[result.trade_blotter["side"] == "buy"]
    first_baseline_buy = baseline.trade_blotter[baseline.trade_blotter["side"] == "buy"].iloc[0]
    assert row["Cash Instrument Funding Sales"] == len(buys) > 0
    position = df.index.get_loc(first_baseline_buy["timestamp"])
    assert buys.iloc[0]["timestamp"] == df.index[position + 1]


def test_idle_cash_earns_the_instrument_less_the_reserve():
    days = 20
    df = _flat_fund(days)
    growth = 1.0002  # per session
    session = df.index.tz_convert("America/New_York").normalize()
    day_number = pd.factorize(session)[0]
    prices = 100.0 * growth**day_number
    instrument = CashInstrumentConfig(
        symbol="TBILL", reserve_pct=0.05, min_trade_value=100.0, slippage_bps=0.0
    )
    row = _run(df, instrument, _instrument_bars(df.index, prices))
    assert row["Trade Count"] == 0
    assert day_number[-1] == days - 1
    invested = 100_000.0 * 0.95
    expected = 100_000.0 * 0.05 + invested * growth ** day_number[-1]
    assert row["Final Equity"] == pytest.approx(expected, rel=1e-9)
    # One sweep; afterwards cash stays within $100 of the reserve.
    assert row["Cash Instrument Trades"] == 1
    assert row["Cash Instrument Avg Weight %"] == pytest.approx(95.0, abs=0.1)


def test_a_lot_under_cost_is_never_sold():
    """The instrument drops below what every lot cost (a distribution day),
    so the guard refuses every sale -- for a buy or for the reserve -- and
    the buys the reserve cannot pay for go unmade."""
    df = load_fixture_data()
    prices = np.full(len(df), 100.0)
    prices[len(df) // 10 :] = 99.0
    instrument = CashInstrumentConfig(symbol="TBILL", reserve_pct=0.0, **FREE)
    row = _run(df, instrument, _instrument_bars(df.index, prices))
    assert row["Cash Instrument Unfunded Buys"] > 0
    assert row["Cash Instrument Funding Sales"] == 0
    assert row["Cash Instrument Trades"] == 1  # the first sweep; never a sale


def test_under_t_plus_one_the_instrument_cannot_pay_for_a_same_day_buy():
    df = load_fixture_data()
    instrument = CashInstrumentConfig(symbol="FLAT", reserve_pct=0.02, **FREE)
    row = _run(df, instrument, _flat_bars(df), settlement_days=1)
    assert row["Cash Instrument Funding Sales"] == 0
    assert row["Cash Instrument Unfunded Buys"] == 0  # never offered as buying power


def test_the_instrument_is_inactive_before_its_first_bar():
    df = load_fixture_data()
    start = len(df) // 2
    later = df.index[start:]
    instrument = CashInstrumentConfig(symbol="LATE", **COVERING)
    row, result = _run(
        df, instrument, _instrument_bars(later, np.full(len(later), 50.0)), full=True
    )
    _, baseline = _run(df, full=True)
    np.testing.assert_allclose(
        result.equity_curve.values[:start], baseline.equity_curve.values[:start]
    )
    assert row["Cash Instrument Avg Weight %"] < 60.0


def test_the_row_names_the_instrument_and_it_joins_the_hash():
    df = load_fixture_data()
    instrument = CashInstrumentConfig(symbol="FLAT", **COVERING)
    row = _run(df, instrument, _flat_bars(df))
    assert row["cash_instrument"] == instrument.to_dict()
    assert execution_flags(row.to_dict())["cash_instrument"] == instrument.to_dict()


def test_a_sweep_naming_an_instrument_without_bars_fails_up_front():
    controller = OptimizationController(historical_data=load_fixture_data())
    with pytest.raises(ConfigurationError, match="no bars attached"):
        controller.run_sweep(
            grid_steps=[GRID_STEP],
            profit_targets=[PROFIT_TARGET],
            strategy_class=FixedPortfolioPercentage,
            strategy_params_grid=[STRATEGY_PARAMS],
            cash_instrument=CashInstrumentConfig(symbol="SGOV"),
        )


def test_the_instrument_travels_to_worker_processes():
    df = load_fixture_data()
    instrument = CashInstrumentConfig(symbol="FLAT", reserve_pct=0.0, **FREE)
    parallel = _run(df, instrument, _flat_bars(df), n_jobs=2)
    sequential = _run(df, instrument, _flat_bars(df))
    assert parallel["Final Equity"] == pytest.approx(sequential["Final Equity"], abs=1e-9)
    assert parallel["Cash Instrument Funding Sales"] > 0
