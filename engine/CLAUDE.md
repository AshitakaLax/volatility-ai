# engine/

The trading kernel: what actually executes and records trades, and the
invariants that protect real money. It knows **nothing** about any
concrete sizing algorithm — those live in `research/` and reach the
engine through the `SizingStrategy` port in `core/sizing.py`.

Dependency rule, enforceable and currently true: `engine/` never imports
`research/`, `server/`, `fidelity_gateway/` or `tools/` at module scope.
Everything above may import `engine/`. `core/` is layer 0 and imports no
other engine package at import time.

| Package | Key modules | Owns |
|---|---|---|
| `core/` | `config.py`, `sizing.py`, `market_context.py`, `validation.py`, `ledger.py`, `persistence.py`, `audit.py`, `secrets.py`, `exceptions.py`, `idempotency.py`, `trading_calendar.py`, `venue_sessions.py`, `quotes.py`, `build_info.py`, `risk_report.py`, `risk_overlay.py`, `holdings.py`, `deployments.py` | `BacktestConfig` (the single source of truth, validated front-loaded), the `SizingStrategy` **port**, the `MarketContext`/`SimulationResult` DTOs, lot-based position tracking (`holdings.py`: lots of a second, non-grid instrument such as the cash instrument), where deployments are listed (`deployments.py`: the committed registry and this machine's own), durable SQLite state (the cash instrument's lots in their own `instrument_lots` table), the `TradingSystemError` hierarchy, NYSE sessions (holiday rules; early closes not modelled), each venue's trading windows (`venue_sessions.py`: Fidelity's 07:00-09:28 pre-market, the regular session, after-hours to 20:00; the windows a deployment trades are `live.sessions`), a second data source's quote (`quotes.py`: the port Fidelity's quote reader fills), which code a process runs (a fingerprint; the image has no `.git`), the nightly risk report's parser and audit (`risk_report.py`) and the bounded overlay one session may be told (`risk_overlay.py`: it only takes risk away; the RiskManager and the grid step read it in enforce mode, never in advisory -- docs/daily_risk_report_plan.md) |
| `trading/` | `decision_cycle.py`, `no_loss_guard.py`, `risk_manager.py`, `live_trading_loop.py`, `live_history.py`, `runtime_lifecycle.py`, `control_inbox.py`, `operator_control.py`, `market_feed.py`, `session_clock.py`, `cash_instrument.py`, `tracked_orders.py`, `live_cash_instrument.py` | the canonical per-bar decision sequence, **shared by backtest and live** — see below; and the Live page's commands: queued as files by the server (`control_inbox.py`), applied by the TRADER (`operator_control.py`: the loop between ticks, the supervisor between sessions), so the trader stays the only writer of its ledger; and what the trader reports back each tick (the next buy's price or what blocks it, a shadow of the config file's algorithm while an override trades) and journals (its bars, its fills -- the ledger keeps no sale price -- and each order's life); the loop's market data, Alpaca's bars first and a venue's quote second (`market_feed.py`), and the day's real close for the windows (`session_clock.py`); when idle cash moves into and out of a cash instrument (`cash_instrument.py`: the session's rebalance to a reserve, and a sale of the oldest lots the guard permits for a buy, which then waits for the fill; shared by the backtest and the loop, Alpaca paper only live; `live_cash_instrument.py` is the loop's side of it); and an order in flight as the loop keeps it, written down before it is sent (`tracked_orders.py`, `LiveTradingLoop._place`) |
| `execution/` | `order_lifecycle.py`, `order_management_system.py`, `reconciliation.py`, `fill_accounting.py`, `live_execution.py`, `cost_models.py`, `limit_pricing.py` | order state machine, broker-status mapping, local-vs-broker reconciliation, transaction-cost models (pure — compute and return, never mutate), where a limit order sits by what it is for (`limit_pricing.py`) |
| `data/` | `historical_data.py`, `alpaca_market_data.py`, `data_validation.py`, `tick_validation.py`, `intraday_profile.py`, `implied_vol_signal.py`, `*_calendar.py` | bar fetch/validation (Alpaca intake and live polling; a fetched CSV becomes backtest-visible only once `tools/build_warehouse.py --ingest` loads it), session structure, event/earnings/FOMC calendars, and the CPI / jobs / PPI / PCE release calendar (`macro_calendar.py`: forward from 2026-12-01 only, read by the forecast generator) |
| `warehouse/` | `connection.py`, `schema.py`, `hashing.py`, `ingest.py`, `duckdb_sink.py`, `result_writer.py`, `queries.py`, `bars.py`, `inventory.py`, `lake.py` | the DuckDB/Polars analytical warehouse: bars, sweep results, macro series, `ASOF` joins — see caveat below. **`bars.py` is the only read path a simulation uses**; `inventory.py` reads through it for the UI's Warehouse tab. `lake.py` is how `tools/refresh_warehouse.py` keeps the bars current: the Parquet files read and written directly, never the catalog, each year (or a whole fund) swapped in with one rename. |
| `brokers/` | `alpaca_broker.py`, `broker_selection.py` | the Alpaca `LiveBroker`; `broker_selection` imports each SDK **inside** `build_broker()` so picking one never loads the other (Fidelity lives in `fidelity_gateway/`) |
| `ui/` | `dashboard.py` | Streamlit view of a running deployment |
| `roadmap.md` | | everything the engine still needs for every ranked-list algorithm to trade: within the owner's rules (multi-asset book, adaptive execution, Level 1/2 data from Fidelity, a point-in-time warehouse for fundamentals and other outside data, a stock universe, live text, model registry, library-id readiness, sub-minute loop), then the owner decisions (loss exits, shorts, options, futures, market making, crypto) and compute |
| `promotion.py`, `promotion_record.py` | | the paper→live gate, and a paper trial's record read from the trader's journals inside the trial's window (its incident counters come from the `incidents` journal, and count as measured only for sessions the trader marked `watching`; otherwise *unmeasured*, and they fail it) |
| `tests/` | | this section's own suite — see `tests/CLAUDE.md` for what stays here versus moves to the root `tests/` |

## The canonical decision cycle (`trading/decision_cycle.py`)

Backtest and live execution call **the same functions**, in this order,
every bar — not a convention, a tested assertion:

```
1. record_tick(context)        — every bar, unconditionally
2. harvest eligible lots        — sell before buy; how much of each lot:
                                  collect_liquidations(as_orders=True) and
                                  harvest_orders (core/exit_policy.py shapes
                                  the quantity; all of it unless a strategy
                                  overrides harvest_quantity)
3. _check_grid_trigger()
4. calculate_trade_value()
5. risk clamp                   (trading/risk_manager.py)
6. no-loss guard                (trading/no_loss_guard.py) ← exits only
```

Steps 1 and 3 are deliberately separate: `record_tick` fires at the top of
the bar, the grid trigger is evaluated only *after* that bar's harvest
sells. A stateful `SizingStrategy` accumulates rolling state in
`record_tick` (fires every bar) and must not rely on `calculate_trade_value`
for that (fires only on a confirmed trigger — a sparse, downward-biased
sample if used for state).

## No-loss guard

`trading/no_loss_guard.py` is the **only** place a sell is checked against
cost basis (`net_sell_proceeds >= allocated_cost_basis - 1e-8`). Two
independent inline copies existed once and had begun to drift; they were
folded into this one, and a test scans for any reintroduced duplicate.
Never reimplement this comparison elsewhere.

## `strategy_id` has no registry lookup at the config layer

`research/strategies/strategy_registry.py` maps `strategy_id` → `SizingStrategy`
class; `BacktestConfig` itself does not resolve one. When adding a
strategy, register it there, not by hand-wiring `STRATEGY_REGISTRY` in a
script.

## `research/ml/` is research, not a trading input — by default

`research/ml/reachability_sizing.py` changes only *how much* a confirmed grid buy
is worth (confidence can shrink size toward zero, never grow past
`max_trade_pct`); it cannot decide whether to buy, move a profit target,
or sell. It is wired into the backtest engine as a real, selectable
strategy (see `strategy_registry.py`), but nothing defaults to it and no
live config enables it without deliberately setting `strategy_id`.
`ml_meta_label` (`research/ml/meta_label_sizing.py`) is the same kind of
lever on the champion grid: a walk-forward-trained model may skip or shrink
a buy the trigger chose, never grow it, move a target or sell. The rest of `ml/` (`features.py`, `labels.py`, `sources.py`) feeds
`tools/build_ml_dataset.py` and `server/ml_insights.py`'s read-only UI
tab, not the trading path.

**Causal-transform rule, everywhere in `research/ml/`:** every rolling statistic is
computed on a trailing window and then shifted, so the value at bar D
uses only bars < D. This is the easiest way to leak the future into a
backtest and it fails silently — don't add a feature that violates it.
`research/ml/rolling.py`'s `IncrementalBarFeatures` exists specifically because a
`SizingStrategy` sees the run bar-by-bar with no "whole DataFrame" hook —
it must agree with `features.py`'s offline computation by construction,
not by two implementations kept in sync by hand.

## `warehouse/` is the second optional-dependency package

`requirements.txt`'s rule is that the live loop and the Raspberry Pi must
never need an optional dependency to start, and that only `research/ml/` may
import one. `warehouse/` is the **second** exemption: it needs `duckdb`
and `polars` from `requirements-warehouse.txt`, and nothing in `src/`
outside it may import it.

The seam that keeps that true is `optimization/result_sink.py` — a
stdlib-only `Protocol`. `run_sweep` gained one keyword, `result_sink=None`,
and calls it in the parent process in both the sequential and parallel
branches. With no sink the behavior is byte-for-byte what it was, and
neither optional dependency is imported. `DuckDBResultSink` satisfies the
Protocol **structurally** — it never imports it — so the dependency arrow
only ever points one way.

Two rules a sink implementation must honor, both learned from real
incidents recorded in `optimization_controller.py`: it must not raise
(a storage fault must not destroy a multi-hour sweep), and it must not
retain the `SimulationResult` it is handed (retaining them is what
exhausted RAM on a 1,260-combination run). The blotter itself is built
unconditionally by `_simulate_single` because `trade_metrics` needs it,
so writing it out costs no extra memory — only holding it does.

`parameter_hash` builds on `core/artifacts.py`'s `canonical_hash` rather
than adding a third hashing scheme. Its `UNIQUE` constraint is the dedup
mechanism, so `dataset_version` and `broker_id` are inside the hash:
the same parameters against different data, or a different cost model,
are different experiments and must not collide.

The `external` lake (FRED/CBOE/Yahoo macro series from `data/external/`,
manifest-driven) carries a per-series `lag_days`. The lag-aware query in
`queries.py` shifts every observation forward by it before the `ASOF`
match, so a backtest bar only ever joins a macro value that had actually
been *published* by then — joining on the raw observation timestamp
leaks a print weeks early, the same silent lookahead `ml/`'s
causal-transform rule guards against.

## Exception hierarchy

All domain errors descend from `core/exceptions.py`'s `TradingSystemError`:
`ConfigurationError`, `DataValidationError`, `StrategyError`, `RiskError`,
`ExecutionError` (→ `NoLossViolation`, `AmbiguousSubmissionError`),
`ReconciliationError`, `PersistenceError`. `AmbiguousSubmissionError` is
deliberately a distinct type so it can never be caught by the same
`except` as an ordinary failure and routes to reconciliation, not retry.
