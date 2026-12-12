#!/usr/bin/env python
"""Export a MultiFundBacktestReport as JSON, for the web UI.

--------------------------------------------------------------------
WHY THIS EXISTS BEFORE THE SERVER DOES

The React app needs realistic data to be built against, and the API in
server/ is Phase 2. Writing the same payload to disk first means the
frontend is developed against real numbers from the real engine rather
than hand-made fixtures that agree with nothing -- and it stays useful
afterwards, since a static export is the one way to look at a run on a
machine that is not running the server.

The shape here IS the wire contract. server/backtest.py serialises the
same structure from the same helpers, so the two cannot drift into
disagreeing about what a BacktestExecution looks like.

--------------------------------------------------------------------
WHERE A FILL'S `lot` COMES FROM

The engine's blotter carries `lot_id` on BOTH sides -- the buy row gets
the id register_buy is about to assign, the sell row gets the id of the
lot it closed. They are the same value, and that is the entire mechanism
behind cycle connectors, the open-vs-closed filter, and per-trade
metrics. So a Fill carries it once, as `lot`, on both sides: a sell joins
its buy on `lot`, and (`lot`, `side`, `i`) is a fill's unique key.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.core.config import BacktestConfig
from research.optimization.optimization_controller import OptimizationController
from research.strategies.strategy_registry import resolve_strategy

# Every instrument with a full-history minute file in data/. Kept here
# rather than discovered by glob so a half-downloaded file cannot
# silently become a fund in the comparison view.
KNOWN_DATA = {
    "TQQQ": "data/TQQQ_1Min_sip_all_2016-01-01_2026-08-21.csv",
    "QQQ": "data/QQQ_1Min_sip_all_rth_2016-01-01_2026-09-05.csv",
    "RSP": "data/RSP_1Min_sip_all_rthuniform_2016-01-01_2026-08-30.csv",
    "SOXL": "data/SOXL_1Min_sip_all_rth_2016-01-01_2026-09-03.csv",
    "SQQQ": "data/SQQQ_1Min_sip_all_ext_2016-01-01_2026-09-01.csv",
    # Pacer US Cash Cows 100 -- high free-cash-flow-yield equal-weight
    # value fund. Inception 2016-12-19, so its file starts there rather
    # than 2016-01-01 like the others; every consumer of KNOWN_DATA reads
    # the span from the file itself rather than assuming one.
    "COWZ": "data/COWZ_1Min_sip_all_rth_2016-01-01_2026-09-06.csv",
    # SPDR Portfolio S&P 500 High Dividend ETF -- the specific SPDR fund
    # asked for, not SPY or the sector SPDRs.
    "SPYD": "data/SPYD_1Min_sip_all_rth_2016-01-01_2026-09-06.csv",
    # Alpaca's own history for this symbol starts 2025-08-27 -- ~260
    # trading days total, NOT a fetch artifact (requested back to
    # 2016-01-01; that is simply all there is). Present here so the
    # backtest UI and manual inspection can use it; NOT enough for
    # research/ml/qlib_regime's training pipeline, which needs 250+ TRAIN
    # sessions alone before a held-out test window on top -- see
    # research/ml/regime_scaled_sizing.py's module docstring and
    # ml_regime_ursp's own STRATEGY_DEFAULTS comment below.
    "URSP": "data/URSP_1Min_sip_all_rth_2016-01-01_2026-09-11.csv",
    # URSP's history for research: simulated from RSP (2x the daily index
    # return, less financing and fees) before the fund's 2025-08-27 launch,
    # the real fund after. tools/simulate_ursp.py builds it; ingest with
    # `tools/build_warehouse.py --ingest URSP_SIM --csv <this file>`.
    "URSP_SIM": "data/simulated/URSP_simulated_1Min.csv",
    # STQQQ, the simulated TQQQ: 3x QQQ reset daily, less the fund's fees and
    # financing, from QQQ's 1999 launch; anchored so its 2016-01-04 open is
    # TQQQ's. Before 2016 its minutes are synthetic (Yahoo's daily bars filled
    # by a seeded bridge). tools/build_stqqq.py builds it and, with --ingest,
    # writes it to the warehouse; it is not refreshed daily.
    "STQQQ": "data/STQQQ_1min.csv",
    # TQQQ WITH pre- and after-market bars (Alpaca SIP, adjusted), fetched by the
    # owner 2026-12-10. Its own ticker so TQQQ's regular-session history, and
    # every result measured on it, stays as it was. Not refreshed daily.
    "TQQQ_EXT": "data/alpaca_ext/TQQQ_1min_ext.csv",
    # The Dec 12, 2026 forecast's four branches as funds: TQQQ's real history
    # to 2026-12-11, then ONE seeded synthetic draw of each branch through
    # 2027-04-30 (recovery, range, shallow bear, deep bear). Not price
    # forecasts -- tools/build_forecast_paths.py builds and, with --ingest,
    # writes them; docs/research/forecast-window-2027.md runs many draws.
    # Backtest them from 2026-12-14. Not refreshed daily.
    "FTQQQ_BULL_2027": "data/FTQQQ_BULL_2027_1min.csv",
    "FTQQQ_RANGE_2027": "data/FTQQQ_RANGE_2027_1min.csv",
    "FTQQQ_BEAR_2027": "data/FTQQQ_BEAR_2027_1min.csv",
    "FTQQQ_CRASH_2027": "data/FTQQQ_CRASH_2027_1min.csv",
    # SPDR S&P Biotech -- fetched to fill the volatility gap every other
    # fund here leaves open. The seven funds above cluster at either
    # ~20% annualized vol (RSP/SPYD/COWZ/QQQ, 3-10 deep-drawdown
    # episodes in a decade -- too few events for a crash model to learn
    # from) or ~65-100% (TQQQ/SQQQ/SOXL, 78-140 episodes but leveraged,
    # so decay strands lots the no-loss guard can then never sell).
    # XBI sits between at ~30%: enough events to train on, no leverage
    # decay, and biotech's drawdowns are FDA/trial-driven rather than
    # pure market beta, so its episodes are largely INDEPENDENT of the
    # 2018/2020/2022 events every other fund here shares.
    "XBI": "data/XBI_1Min_sip_all_rth_2016-01-01_2026-09-11.csv",
    # Broad index funds, decades old, kept WITH pre- and after-market bars.
    # Downloaded straight into the warehouse by tools/refresh_warehouse.py,
    # which keeps every fund here current; no file in data/ is ever written
    # for them, and these names are only where `cli.py fetch-data` would put one.
    "SPY": "data/SPY_1Min_sip_all_ext.csv",  # S&P 500
    "IWM": "data/IWM_1Min_sip_all_ext.csv",  # Russell 2000 small caps
    "EEM": "data/EEM_1Min_sip_all_ext.csv",  # MSCI Emerging Markets
}


def executions(blotter: pd.DataFrame) -> list[dict]:
    """Blotter rows as Fill objects.

    Returns [] for an empty blotter rather than raising: a run that
    never traded is a real result, and the UI should render "no
    executions" rather than an error. No ticker per fill: a fund's fills
    live under that fund's key.
    """
    if blotter is None or blotter.empty:
        return []

    out: list[dict] = []
    for row in blotter.itertuples():
        side = str(row.side).upper()
        record = {
            # The lot id is not unique across a lot's rows -- one buy and
            # possibly several partial sells share it -- so a fill's key
            # is (lot, side, i), derived client-side rather than sent.
            "lot": str(getattr(row, "lot_id", None)),
            "side": side,
            "i": int(getattr(row, "bar_index", 0)),
            "px": round(float(row.price), 6),
            "qty": round(float(row.qty), 6),
            "ts": pd.Timestamp(row.timestamp).isoformat(),
        }
        # OMITTED, not zeroed, while the 14-period window is seeding. A
        # zero would filter as "extremely oversold" and put the run's
        # first trades in every RSI<30 query -- exactly backwards.
        rsi = getattr(row, "rsi", None)
        if rsi is not None and not pd.isna(rsi):
            record["rsi"] = round(float(rsi), 2)
        if side == "SELL":
            # economics.realized_pnl -- the no-loss guard's own figure,
            # negative on a signal exit. Not (target - basis) * qty, which
            # would report every trade as a winner.
            profit = getattr(row, "profit_realized", None)
            if profit is not None and not pd.isna(profit):
                record["pnl"] = round(float(profit), 6)
            reason = getattr(row, "sell_reason", None)
            if reason is not None and not pd.isna(reason):
                record["why"] = str(reason)
        out.append(record)
    return out


def _count(value) -> int:
    """A count, read as zero when it is missing -- None, or the NaN a
    summary frame holds for a row without that column -- as fund_metrics
    reads every missing figure. int(NaN) raises."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return 0
    return int(number) if math.isfinite(number) else 0


def fund_metrics(metrics: dict) -> dict:
    """The engine's metrics dict as a Metrics object.

    Read by .get with defaults so an older result file -- one produced
    before the UI metrics were added -- still renders, with the missing
    figures as zero rather than crashing the page.
    """
    return {
        "net_yield_pct": round(float(metrics.get("Total Return %", 0.0)), 4),
        "cagr_pct": round(float(metrics.get("CAGR %", 0.0)), 4),
        "max_drawdown_pct": round(float(metrics.get("Max Drawdown %", 0.0)), 4),
        "sharpe_ratio": round(float(metrics.get("Sharpe", 0.0)), 4),
        "sortino_ratio": round(float(metrics.get("Sortino", 0.0)), 4),
        "profit_factor": round(float(metrics.get("Profit Factor", 0.0)), 4),
        "win_rate_pct": round(float(metrics.get("Win Rate %", 0.0)), 4),
        "max_consecutive_losses": _count(metrics.get("Max Consecutive Losses", 0)),
        "stuck_capital_value": round(float(metrics.get("Stuck Capital Value", 0.0)), 2),
        "capital_velocity_index": round(float(metrics.get("Capital Velocity Index", 0.0)), 4),
        "harvest_to_stuck_ratio": round(float(metrics.get("Harvest to Stuck Ratio", 0.0)), 4),
        "avg_hold_duration": round(float(metrics.get("Average Hold Duration", 0.0)), 2),
        # CALENDAR-YEAR EXTREMES. The worst year is the one this project
        # keeps coming back to: a strategy is judged on what it does in
        # the year it does worst, not on a ten-year average that a single
        # 2020 can carry. It is also the metric a ranking most needs and
        # the one an average hides.
        "worst_year_pct": round(float(metrics.get("Worst Year Return %", 0.0)), 4),
        "best_year_pct": round(float(metrics.get("Best Year Return %", 0.0)), 4),
        "avg_annual_pct": round(float(metrics.get("Average Annual Return %", 0.0)), 4),
        "return_over_drawdown": round(
            float(metrics.get("Return/Drawdown", 0.0)),
            4,
        ),
        "total_trades": _count(metrics.get("Trade Count", 0)),
        "closed_trades": _count(metrics.get("Closed Trade Count", 0)),
        "open_trades": _count(metrics.get("Open Trade Count", 0)),
        "signal_exits": _count(metrics.get("Signal Exit Count", 0)),
        "final_equity": round(float(metrics.get("Final Equity", 0.0)), 2),
        # THE BAR THAT MATTERS: buying this fund at the window's first
        # close and never selling. Absent (0.0) only for a result
        # produced before this existed -- see OptimizationController._buy_hold.
        "buy_hold_cagr_pct": round(float(metrics.get("Buy-Hold CAGR %", 0.0)), 4),
        "buy_hold_return_pct": round(float(metrics.get("Buy-Hold Return %", 0.0)), 4),
        "buy_hold_max_drawdown_pct": round(float(metrics.get("Buy-Hold Max Drawdown %", 0.0)), 4),
    }


def equity_series(curve: pd.Series) -> dict:
    """Daily equity as two parallel arrays.

    The overlay chart's rebased-to-100 form is derived client-side
    (equity / equity[0] * 100) rather than sent as a third array.
    """
    if curve is None or len(curve) == 0:
        return {"dates": [], "equity": []}
    try:
        daily = curve.resample("1D").last().dropna()
    except (TypeError, ValueError):
        daily = curve.dropna()
    return {
        "dates": [pd.Timestamp(ts).strftime("%Y-%m-%d") for ts in daily.index],
        "equity": [round(float(v), 2) for v in daily.to_numpy()],
    }


def year_end_closes(close: pd.Series) -> dict:
    """The fund's close at its first bar and at each calendar year's last,
    as two parallel arrays: buy-and-hold year by year, for the Results
    page's annual table beside the strategy's own equity.

    Years split on the series' own index, as `equity_series` and the
    engine's `annual_returns` split theirs, so a hold year and a strategy
    year cover the same bars. About thirty numbers for a 27-year run,
    where sending the daily closes would double the equity curve's size.
    """
    close = close.dropna() if close is not None else close
    if close is None or len(close) == 0:
        return {"dates": [], "close": []}
    try:
        by_year = close.groupby(close.index.year)
        ends = by_year.tail(1)  # each year's last bar, its timestamp kept
    except (TypeError, ValueError, AttributeError):
        return {"dates": [], "close": []}
    dates = [pd.Timestamp(close.index[0]), *(pd.Timestamp(ts) for ts in ends.index)]
    values = [float(close.iloc[0]), *(float(v) for v in ends.to_numpy())]
    return {
        "dates": [ts.strftime("%Y-%m-%d") for ts in dates],
        "close": [round(v, 6) for v in values],
    }


def _native(value):
    """A pandas/numpy scalar as a plain Python one -- duplicated from
    server/backtest.py's own `_native` rather than imported: this module
    must stay importable from `cli.py` without FastAPI installed, and
    `server/` depends on this side of the boundary, never the reverse."""
    return value.item() if hasattr(value, "item") else value


def build_search_report(
    config: BacktestConfig,
    symbol: str,
    results: pd.DataFrame,
    top_sim_result,
    frame: pd.DataFrame,
    run_id: str,
    name: str | None = None,
) -> dict:
    """A Report dict for a completed `cli.py search`/`backtest` run, in
    the exact shape server/backtest.py serves from the job queue -- so a
    sweep run directly against the warehouse (which the queue path
    cannot record results into, see engine/warehouse/duckdb_sink.py)
    still appears in the web UI's Run History exactly as if it had been
    submitted through the form.

    `results` is the same ranked DataFrame `cmd_search`/`cmd_backtest`
    already print and write to CSV: one row per combination, each
    either full engine metrics or an `error` key from a failed
    combination (see optimization_controller._run_one_combination). A
    failed row has no metrics to report and is skipped, not zeroed --
    `cells[0]` is still the engine's actual top pick either way, since
    `results` is pre-sorted by the search's own rank_by.

    `top_sim_result` supplies the one fund-level `fills`/`equity` this
    shape carries (cells[0]'s), matching the queue path's own "the
    engine's top pick, not every cell" memory discipline -- pass None
    if every combination failed.
    """
    strategy_param_keys = set(config.strategy.strategy_params)
    cells = []
    for _, row in results.iterrows():
        if "error" in row.index and pd.notna(row.get("error")):
            continue
        cells.append(
            {
                "grid": float(row["Grid Step"]),
                "target": float(row["Profit Target"]),
                "params": {key: _native(row[key]) for key in strategy_param_keys if key in row},
                "m": fund_metrics(dict(row)),
            }
        )
    bars = {
        "start": pd.Timestamp(frame.index[0]).isoformat(),
        "end": pd.Timestamp(frame.index[-1]).isoformat(),
        "count": len(frame),
    }
    fund = {
        "cells": cells,
        "fills": executions(top_sim_result.trade_blotter) if top_sim_result is not None else [],
        "equity": (
            equity_series(top_sim_result.equity_curve)
            if top_sim_result is not None
            else {"dates": [], "equity": []}
        ),
        "bars": bars,
    }
    return {
        "id": run_id,
        "name": name,
        "model": config.strategy.strategy_id,
        "fill": config.execution.fill_model,
        "no_loss": config.execution.enforce_no_loss,
        "params": dict(config.strategy.strategy_params),
        "grid": config.grid.steps[0] if config.grid.steps else None,
        "target": config.grid.profit_targets[0] if config.grid.profit_targets else None,
        "start": bars["start"],
        "end": bars["end"],
        "interval": "1Min",
        "funds": {symbol: fund},
    }


def write_run_history(run_id: str, report: dict) -> Path:
    """Write a completed run's report into output/runs/, in the exact
    shape server/history.py's store uses, so it appears in the web UI's
    Run History. Duplicates that module's tiny save() rather than
    importing server: cli.py must keep working without FastAPI
    installed, and server/ depends on this side of the boundary, never
    the reverse (see server/history.py's own module docstring for why
    JSON files under output/runs/ are the format at all).
    """
    import os

    root = Path(os.environ.get("VAI_RUN_HISTORY_DIR") or "output/runs")
    root.mkdir(parents=True, exist_ok=True)
    snapshot = {
        "id": run_id,
        "status": "complete",
        "progress": 1.0,
        "report": report,
    }
    path = root / f"{run_id}.json"
    staging = path.with_suffix(".json.tmp")
    staging.write_text(json.dumps(snapshot), encoding="utf-8")
    staging.replace(path)
    # No pruning: history keeps every run (see server/history.py, "NO
    # RETENTION CAP"). The server builds this run's derived files the
    # first time it reads it.
    return path


def run_one(ticker: str, config: BacktestConfig, limit: int | None) -> dict:
    from engine.warehouse.bars import load_frame

    frame = load_frame(ticker)
    if limit:
        frame = frame.tail(limit)
    kwargs = config.to_run_sweep_kwargs(resolve_strategy(config.strategy.strategy_id))
    kwargs["return_full_results"] = True
    kwargs["symbol"] = ticker
    _, full = OptimizationController(historical_data=frame).run_sweep(**kwargs)
    result = full[0]
    return {
        "cells": [
            {
                "grid": float(config.grid.steps[0]),
                "target": float(config.grid.profit_targets[0]),
                "params": dict(config.strategy.strategy_params),
                "m": fund_metrics(result.metrics),
            }
        ],
        "fills": executions(result.trade_blotter),
        "equity": equity_series(result.equity_curve),
        "bars": {
            "start": pd.Timestamp(frame.index[0]).isoformat(),
            "end": pd.Timestamp(frame.index[-1]).isoformat(),
            "count": len(frame),
        },
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default="config/staging.yaml")
    parser.add_argument("--tickers", nargs="+", default=["TQQQ"])
    parser.add_argument("--out", default="web/public/data/backtest_report.json")
    parser.add_argument("--run-id", default=None)
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Use only the last N bars. One full run is ~23s on 10y of minute data.",
    )
    args = parser.parse_args(argv)

    config = BacktestConfig.from_yaml(args.config)
    config.validate()

    from engine.warehouse.bars import available_tickers

    have_bars = available_tickers()
    funds: dict[str, dict] = {}
    for ticker in args.tickers:
        if ticker not in have_bars:
            print(f"[export] SKIP {ticker}: no bars in the warehouse", flush=True)
            continue
        print(f"[export] {ticker} ...", flush=True)
        funds[ticker] = run_one(ticker, config, args.limit)
        print(f"[export]   {len(funds[ticker]['fills'])} executions", flush=True)

    # A Report (web/src/types/backtest.ts) -- the shape server/backtest.py
    # serves, run-level fields flat and stated once.
    report = {
        "id": args.run_id or f"local-{pd.Timestamp.now('UTC'):%Y%m%d-%H%M%S}",
        "name": None,
        "model": config.strategy.strategy_id,
        "fill": config.execution.fill_model,
        "no_loss": config.execution.enforce_no_loss,
        "params": dict(config.strategy.strategy_params),
        "grid": config.grid.steps[0] if config.grid.steps else None,
        "target": config.grid.profit_targets[0] if config.grid.profit_targets else None,
        "start": min((f["bars"]["start"] for f in funds.values()), default=None),
        "end": max((f["bars"]["end"] for f in funds.values()), default=None),
        "interval": "1Min",
        "funds": funds,
    }

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\n[export] {len(funds)} fund(s) -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
