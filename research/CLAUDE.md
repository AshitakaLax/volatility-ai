# research/

Algorithm development: the sizing strategies themselves, the machinery
that searches their parameter space, and the metrics that judge the
result. Open a session **here** for strategy work and you get the
algorithms without the order state machine, the broker adapters, the
live loop, the queue, or the web stack.

| Package | Key modules | Owns |
|---|---|---|
| `strategies/` | `size_calculators.py`, `high_frequency_sizing.py`, `signal_gates.py`, `signal_gated_sizing.py`, `signal_library.py`, `library_sizing.py`, `allocators.py`, `allocator_library.py`, `portfolio_book.py`, `bayesian_sizing_calculators.py`, `sizing_indicators.py`, `indicator_library.py`, `strategy_registry.py`, `param_schema.py`, `live_algorithm.py`, `live_profiles.py` | every concrete `SizingStrategy` (and the multi-asset allocators with the backtest book that runs them), plus the registry mapping `strategy_id` → class; each strategy's parameter schema and committed defaults (shared by the backtest form and the live algorithm editor); the live deployment's algorithm as the browser extension or the Live page changes it (`live_algorithm.py`, one grant per channel); and the committed profiles a deployment may switch to (`config/live_profiles/`, `live_profiles.py`) |
| `composition/` | `composed_strategy.py`, `entries.py`, `exits.py` | any buy algorithm with any sell policy, as one strategy (`strategy_id: composed`, params `{buy: {id, params}, sell: {id, params}}`); a buy policy is a registered strategy used for its buying alone, so `composed(X, fixed_target)` is X exactly — `docs/research/buy-sell-composition.md` |
| `optimization/` | `optimization_controller.py`, `search_strategies.py`, `walk_forward.py`, `monte_carlo.py`, `intraday_validation.py`, `trailing_target.py`, `worker_pool.py` | sweep orchestration (`_simulate_single` runs one combo), grid/Bayesian/random search, out-of-sample validation; `worker_pool.py` is the one process pool every sweep in the web server shares (`VAI_SWEEP_POOL_WORKERS`), with a fund's bars sent once per worker as a dataset file |
| `analysis/` | `performance_analyzer.py`, `analyze_annual.py` | result metrics, annualized vs. buy-and-hold |
| `ml/` | `features.py`, `labels.py`, `rolling.py`, `live_features.py`, `reachability_sizing.py`, `regime_scaled_sizing.py`, `qlib_regime.py`, `sources.py`, `meta_features.py`, `meta_dataset.py`, `meta_training.py`, `meta_model.py`, `meta_label_sizing.py`, `tft_features.py`, `tft_sizing.py`, `tft_model.py`, `tft_training.py`, `tft_inputs.py`, `tft_cache.py` | the learned-sizing research line — read-only research, not a trading input by default; the `meta_*` modules are the meta-label model `cli.py train` trains walk-forward and `ml_meta_label` trades (one feature class shared by the dataset builder and the strategy; `docs/ml_plan.md`, Phase ML-3); the `tft_*` modules are the Temporal Fusion Transformer `ml_tft` sizes buys with — only `tft_model.py` and `tft_training.py` import torch, lazily (`requirements-dl.txt`; Phase ML-4); `tft_inputs.py` builds its outside series from free warehouse data, and `tft_cache.py` makes its forecasts once per history for sweeps (exact: keyed by the inputs) |
| `risk_overlay/` | `mapping.py`, `baselines.py`, `inputs.py`, `archive.py`, `control.py`, `live.py`, `preview.py`, `schedules.py`, `proxy.py`, `synthetic.py`, `forecasts.py` | the nightly risk report as a session's overlay (docs/daily_risk_report_plan.md): the versioned mappings, each fund's frozen baselines, the trader's archive and the week's cap, the two commands as the trader applies them, the Live page's preview, a backtest's schedule, the proxy reports and the reports at a chosen accuracy; and the forecast database (`forecasts.py`, SQLite in `warehouse/forecasts/`): every report checked, each session's closes and each report's score |
| `forecast_generator/` | `generator.py`, `market_data.py`, `market_inputs.py`, `model.py`, `scenarios.py`, `events.py` | the pre-market forecast generator ported in (the Forecast tab): Yahoo and Cboe over HTTP, a training frame of daily log returns and close-known covariates, Chronos-2 quantiles (optional, `requirements-dl.txt`, imported lazily) or the historical baseline, block-bootstrapped paths, and a risk report `parse_report` passes; the overnight inputs (futures since the close, overnight VIX, Cboe closes, IV rank) are snapshot values, never covariates. `events.py`: the session's scheduled events (FOMC, a megacap earnings reaction from the engine's list and the EDGAR file, CPI / jobs / PPI / PCE from `engine/data/macro_calendar.py`) as the report's `next_day_catalysts`, and the FOMC / earnings factor -- each forecast session's quantiles scaled about the median by how its class has moved the fund over the last 1,260 sessions, measured each run and shrunk by sample. Writes nothing |
| `run_hf_sweep.py` | | the parallel sweep driver (`--n-jobs`, per-combination progress, checkpointed CSV) |
| `tests/` | | this section's own suite, including the regression baseline (`test_regression_baseline.py`) — see `tests/CLAUDE.md` for what stays here versus moves to the root `tests/` |

## The one direction that matters

`research/` imports `engine/`. **`engine/` never imports `research/`** —
that edge was removed deliberately and the split depends on it holding.
The engine calls a strategy only through `engine.core.sizing.SizingStrategy`
(the port); every class here is an adapter behind it, and
`strategies/strategy_registry.py` is the single place that knows the
concrete set exists.

If you find yourself needing an engine module to import something here,
that is the signal to move the shared thing down into `engine/core/`
(as `market_context.py` and the `SizingStrategy` ABC both were), not to
add the import.

## Adding a strategy

Subclass `SizingStrategy` (import it from `strategies.size_calculators`,
which re-exports the port) and register it in
`strategies/strategy_registry.py`. `BacktestConfig` stores `strategy_id`
as an opaque string and never resolves one itself, so nothing else needs
editing — `resolve_strategy` is the single mapping. To trade it live, give
it `live_history_sessions()` if its state spans sessions (the live loop
replays that much history before each session) and `resume(open_lots)` if
it keeps per-lot state; see `ultimate_sizing.py`.

## Two rules the engine enforces on you

- **Never reimplement the no-loss comparison.** `engine/trading/no_loss_guard.py`
  is the only place a sell is checked against cost basis, and a test
  scans both `engine/` and `research/` for a reintroduced duplicate.
- **`record_tick` fires every bar; `calculate_trade_value` does not.**
  A stateful strategy must accumulate rolling state in `record_tick` —
  using `calculate_trade_value` for that gives a sparse, downward-biased
  sample, because it only runs on a confirmed trigger. See
  `engine/CLAUDE.md`'s decision-cycle section.

## Causal-transform rule, everywhere in `ml/`

Every rolling statistic is computed on a trailing window and then
shifted, so the value at bar D uses only bars < D. This is the easiest
way to leak the future into a backtest and it fails silently — don't add
a feature that violates it. `ml/rolling.py`'s `IncrementalBarFeatures`
exists specifically because a `SizingStrategy` sees the run bar-by-bar
with no "whole DataFrame" hook: it must agree with `features.py`'s
offline computation by construction, not by two implementations kept in
sync by hand.

## Where the rest of the research lives

Not everything research-shaped is in this directory, on purpose:

- `docs/research/` — the design log of every study. **Start a new algorithm
  at `docs/research/README.md`**: the owner's brief, the measurement
  protocol the studies share, what has been built and learned, the open
  leads, and `TEMPLATE.md` for the write-up. `docs/algorithm_ledger.md` is
  the prior-art check (published algorithms and their verdicts).
- `tools/` — the one-off probes and measurements (`probe_*`, `measure_*`,
  `stage*`). Left where they are because ~130 command lines across
  `README.md`, `plan.md` and `docs/` name those paths; see
  `tools/README.md`.
- `config/` — the sweep YAMLs each experiment was run from, and the
  reproduction index in `README.md`'s "Simulations run to date".
