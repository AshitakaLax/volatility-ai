# tools/

Scripts that are **not** part of the trading or backtesting path —
nothing in `engine/` or `research/` imports anything here, and a live run
never calls one.

They live here rather than in the repository root because the root is
for what you run routinely (`cli.py`, `run_hf_sweep.py`,
`analyze_annual.py`, `resample_uniform.py`, `analyze_har.py`,
`fidelity_recon.py`, `dashboard.py`). These you run once, occasionally,
or only when a specific question comes up.

> This file previously described the directory as "one-off
> data-preparation scripts" and tabled three of them. There are now
> thirty-six, in three quite different categories with different risk
> profiles — the **operations** group touches live trading, the rest
> cannot. The directory was fine; its map was wrong, which is the more
> misleading of the two.

They are deliberately kept flat rather than split into subdirectories:
roughly 130 command lines across `README.md`, `plan.md` and `docs/`
name these paths, and several scripts import each other
(`stage2_grid.py` ← `indicator_sweep`, `probe_stage3_engine`,
`probe_regime_integrated`). A tidier tree is not worth invalidating the
documentation that makes them findable.

---

## Operations — these touch a live or paper deployment

| Script | Does |
|---|---|
| `preflight.py` | Verify a machine can actually run the live loop, **before** it trades. Also warns when an event calendar a configured sizing boost reads has run out, and shows a governed strategy's reading and any stale warning. |
| `market_hours_supervisor.py` | Run the live loop for one trading session, then exit. |
| `adopt_broker_position.py` | Write an existing broker position into the local ledger so startup can reconcile. |
| `docker_session_loop.sh` | The trading containers' entrypoint (`docker-compose.yml`): one supervised session, a wait, the next; passes `docker stop` on as a graceful stop. |
| `docker_backup_loop.sh` | The `backup` container's entrypoint: `backup_databases.py` daily at `VAI_BACKUP_AT`, over every ledger it finds and the warehouse catalogs. Then `mirror_files.py`. |
| `mirror_files.py` | One-way, incremental copy of `output/` and `warehouse/` into the backup disk's `mirror/`: new and changed files only, nothing deleted, databases left to the archive, stopping at a free-space floor (`VAI_MIRROR_MIN_FREE_GB`). |
| `refresh_warehouse.py` | Keep every tracked fund's minute bars in the warehouse current, straight from Alpaca into the bar lake: new sessions appended, a fund whose adjusted prices moved (a dividend or split) downloaded again whole, a missing fund downloaded from its start, URSP_SIM extended from URSP's daily bars on RSP's minutes. The compose `market-data` service runs it daily (`--daily 20:30`). Writes only the lake (`engine/warehouse/lake.py`), never the catalogs. |
| `paper_account.py` | Another Alpaca paper account in one command: asks for its keys, checks them, writes its config and registry line and starts its trader; `list`, `check`, `start`, `remove` ([ALPACA_SETUP](../docs/ALPACA_SETUP.md#adding-a-paper-account)) |
| `track_live.py` | Live against backtest, session by session, for every deployment in `config/deployments.yaml`: whether its trader was watching (and, for Fidelity, how long the bridge was not ready and why, over the day it trades and over the regular session alone), what it bought and sold, each filled order's price against its limit beside what the config's cost model charges for that bar, and a shadow backtest of the algorithm in force over the same days -- for a deployment that takes risk reports, also each report's score, whether its suggestion was followed, and the as-suggested and no-report shadows (`tools/score_risk_reports.py`). Keeps its own record in `output/tracking/` (a trader's journals hold ten sessions). `--all --daily 20:40` is the compose `tracking` service; `--report` prints what is stored. |
| `forecast_morning.py` | Each trading morning's risk report with nobody at the page: `research/forecast_generator/` makes it (Chronos-2, or `--engine bootstrap`), it is kept through `web`'s own Check route (`POST /api/live/risk-forecasts`) and applied through its Apply route to every paper deployment that takes that fund's reports and is up -- never real money. A run that does not finish is retried every 10 minutes until 09:15 ET, a report already made that morning is left alone, and each Apply carries an idempotency key. `--daily 07:45` is the compose `forecast` service (its own image target, with torch and chronos-forecasting); `--dry-run` makes and audits one, `--no-apply` keeps it only. |
| `refresh_external.py` | Keep every outside series in `research/ml/sources.py` current (volatility indices, rates, credit, the OFR stress index, CFTC positioning, dealer gamma, sector and factor closes): each fetched whole and checked before it replaces the stored file in `data/external/`, then the warehouse's external lake rewritten without the catalog's writer. Prints the risk governor's reading for the next session and any FOMC meeting the engine's calendar lacks. With `VAI_SEC_CONTACT` set it also reads earnings releases from SEC EDGAR, appends the new ones to the earnings calendar (`--earnings-file`) and reports the reaction sessions the engine's list lacks. `--daily 20:45 07:30` is the compose `market-inputs` service; `--status` shows every series' age. No keys. |
| `backup_databases.py` | Snapshot every local database (SQLite ledger + `warehouse/*.duckdb`), archive it under `/workspace/backups` (`$VAI_BACKUP_DIR`; `backups/` where that disk is absent), optionally scp it off the machine, and (`--restore`) pull one back down and write it into place. The compose `backup` service schedules it; `--install-daily` is the cron alternative. See below. |

### Database backups and restores

`backup_databases.py` is one file doing snapshot → archive → push → prune,
and the reverse trip back. Each engine gets the right method on the way
out: SQLite via `sqlite3`'s online `.backup()` (safe while the live loop
writes every tick), DuckDB by copying the file while holding a read-only
handle open (which blocks a sweep from starting mid-copy; if one already
holds it, that DB is skipped with a non-zero exit rather than a torn
copy). On the way back in, the same DuckDB guard applies to the
destination, and every snapshot's sha256 is reverified against
`MANIFEST.json` before anything is written.

    python tools/backup_databases.py --local-only            # just the archive
    python tools/backup_databases.py --remote-host pi@172.16.0.137
    python tools/backup_databases.py --install-daily --at 03:30
    python tools/backup_databases.py --restore                          # newest from the remote
    python tools/backup_databases.py --restore backups/volatility-ai-db_host_2026-01-01_000000Z.tar.gz

The push is `scp` (Git ships it; `rsync` it does not) over
`BatchMode=yes` SSH, so key auth must be non-interactive. Set the target
once with `$VAI_BACKUP_REMOTE` / `$VAI_BACKUP_REMOTE_DIR` or pass
`--remote-host` / `--remote-dir`; `--install-daily` bakes the resolved
values into a Windows Scheduled Task (`VolatilityAI-DbBackup`) or a cron
line. `--keep N` (default 14) trims old archives at both ends. The
Parquet lakes are left out by default as regenerable — `--include
warehouse/executions` folds the non-regenerable trade blotters back in.

`--restore` (with no path) fetches the newest archive from `--remote-host`;
a local path or a bare remote filename both work too. It writes each
database back to the absolute path recorded in `MANIFEST.json` at backup
time unless `--restore-into DIR` overrides that. Whatever it replaces is
renamed to `<name>.pre-restore-<timestamp>` rather than deleted.
Interactive runs must type `restore` to confirm; a script must pass
`--yes` (there is no ambiguous default for overwriting a live database).

`cli.py backup` / `cli.py restore` are the warehouse-scoped front door to
the same machinery — see `cli.py backup --help` / `cli.py restore --help`.

## Data preparation — produces inputs the rest of the project consumes

| Script | Produces |
|---|---|
| `build_earnings_calendar.py` | `data/earnings_releases_derived.csv`. **Load-bearing for a fresh checkout** — `data/` is git-ignored, so this is absent after a clone and `engine/data/event_calendar.py` needs it. Makes network requests; slow. |
| `build_tft_inputs.py` | `data/ml/inputs/s_{news,macro,earnings}.csv`, the TFT's three outside series, from the warehouse: the SF Fed's news sentiment, a policy-uncertainty shock (daily EPU) and the earnings announcement return of the calendar's reporters (`research/ml/tft_inputs.py`). Run `fetch_market_inputs.py` and `build_warehouse.py --external` first. |
| `precompute_tft_forecasts.py` | `<model>/forecasts.npz`: a trained TFT's forecast for every bar of its fund from `valid_from`, made once across all cores (about 10 minutes for 280k bars) so `ml_tft` / `tft_take_profit` sweeps look them up (`forecast_cache`). Exact: keyed by the inputs, a miss runs the model (`research/ml/tft_cache.py`). Needs `requirements-dl.txt`. |
| `pull_extended_history.py` | Extended-hours minute datasets under `data/`, year by year. |
| `export_strategy_curves.py` | One JSON blob of every strategy measured here, for the dashboard and the artifact. |
| `simulate_ursp.py` | `data/simulated/URSP_simulated_daily.csv` (and, with `--minutes`, warehouse-format `URSP_simulated_1Min.csv`): a simulated URSP (2× daily S&P 500 Equal Weight) from RSP since 2003 — 2× RSP's total return less financing (fed funds + a spread calibrated to the real fund) and the 0.95% fee — spliced with the real fund from 2025-08-27. Makes network requests (Yahoo, FRED). See `docs/research/ultimate-ursp.md`. |
| `algorithm_index.py` | The machine-readable layer over `docs/algorithms/`: every page's YAML frontmatter validated against `docs/algorithms/schema.yaml` (and its `implemented` against `implementation_status.csv`), and `docs/algorithms/INDEX.md` built from it (`build`, `build --check`, `validate`). Lookups for agents: `query` (by role, input, asset class, fit, tier), `show RK1`, `related RK1` (overlap candidates), `inputs <keys> --symbols …` (where each input structure lives and whether this checkout has it). Used by the `algo-research` skill; `tools/tests/test_algorithm_index.py` holds every page valid and the index current. |
| `build_warehouse.py` | `warehouse/` — two DuckDB catalogs plus ZSTD Parquet lakes for bars (`ticker/year`), macro series (`provider/series_key`) and trade executions (`simulation_id`). Needs `requirements-warehouse.txt`; prints an install hint and exits 2 without it, so a core-only checkout is unaffected. See below. |

### The warehouse

Every fund in `KNOWN_DATA` is kept current by `refresh_warehouse.py`
(Operations, above), which writes the lake directly; `--ingest` is for a
CSV of a fund it does not track. **Do not `--ingest` a tracked fund's old
CSV**: it APPENDs, and the bars it repeats would be in the lake twice.

`build_warehouse.py --ingest-all` turns the CSVs in `data/` into a
queryable store: ~7.4M bars compress to ~87 MB of Parquet plus ~0.7M
`data/external/` macro rows to ~6 MB, and the `.duckdb` files stay ~2 MB
because they are catalogs, not data stores.

    python tools/build_warehouse.py --ingest-all --events   # bars + events + external
    python tools/build_warehouse.py --external              # just data/external/
    python cli.py backtest --config C --warehouse
    python tools/build_warehouse.py --top 20
    python tools/build_warehouse.py --explain-execution <simulation_id>
    python tools/build_warehouse.py --explain-series fred_DGS10 TQQQ

The `--warehouse` flag on `cli.py backtest` / `cli.py search` records
every combination *and its trade blotter* — the blotter that
`cli.py:150` used to say it had no writer for. `--explain-execution`
runs an `ASOF JOIN` matching each fill to the market bar in force at
that instant, which is what makes recorded slippage checkable against
`engine/execution/cost_models.py`'s assumptions. `--explain-series` does the
same for a macro series, but **lag-aware**: `external_series.lag_days`
(from `data/external/manifest.json`) shifts each observation to its
publication time before the match, so a bar never joins a FRED print
that did not exist yet.

Unlike every other script here, this one has a library behind it
(`engine/warehouse/`) because `cli.py` imports the sink too. The
`tools/`-scripts-are-never-imported-by-the-library rule still holds:
nothing in `engine/` or `research/` imports *this file*.

## Research — measurements and probes. Read-only; they answer questions

`algo_eval.py` is the isolated evaluation of one algorithm across a spread of
assets, for the `algo-research` skill
(`.claude/skills/algo-research/references/evaluation-protocol.md`): an adapter
function's decisions traded causally (next open or next close, costs on
turnover), a truncation audit that fails any lookahead, buy-and-hold and an
exposure-matched circular-shift null, QQQ correction windows, and a scorecard
with a suggested influence tier. Writes `docs/algorithms/evals/<slug>/`
(`run.json`, `causality.json`, `metrics.json`, `scorecard.json`, `report.md`);
fetches nothing. Tests: `tools/tests/test_algo_eval.py`.

Shared plumbing: `harness.py` (probe scaffolding) and `session_bars.py`
(session aggregation). `check_syntax.py` asserts every `.py` in the repo
parses.

**Use `harness.py` rather than re-typing what is in it.** It holds the
dataset paths and `load_bars()` (parquet-cached, ~12x faster than a bare
`read_csv` of the 1M-row TQQQ file), the `Escalating` strategy, the
`escalation()` formula, and `DrawdownEscalation` -- a mixin for probes
that are a *different* strategy but embed the same escalate-into-drawdown
mechanism. Two tests in
`tools/tests/test_tools_are_importable.py` enforce this: one pins that
`Escalating` has a single definition, the other scans every script's
executable code (docstrings stripped, since several legitimately
describe the formula in prose) and fails if the formula or the
trailing-peak update is written anywhere but `harness.py`.

**The staged indicator sweep** — see `plan.md`, which records each
stage's result and the prediction it was read against:

| Script | Question |
|---|---|
| `indicator_sweep.py` | Stages 1–2 in a long/cash shell: brute-force every TA-Lib indicator over two instruments. |
| `indicator_exit_study.py` | What each indicator says about *selling* — when, and for how much. |
| `probe_stage3_engine.py` | The shell's survivors through the real engine on minute bars. Found the shell was answering a different question. |
| `stage1_grid.py` | Stage 1 redone inside the grid engine, where the strategy actually lives. |
| `stage2_grid.py` | Are the grid-native leaders ridges, or single lucky cells? |
| `stage3_grid.py` | Is the leader about the signal, or about the exit policy? (Matched-random control.) |
| `stage4_leverage.py` | Does the effect track leverage? A falsifiable prediction, recorded before the run. |

**Instrument and regime selection:**

| Script | Question |
|---|---|
| `screen_instruments.py` | Which candidates suit this strategy's real constraints? |
| `screen_daily_fitness.py` | Which instruments suit a volatility-harvesting grid, on daily bars? |
| `probe_rsp_alternatives.py` | RSP: is there anything that beats simply holding it? |
| `probe_feed_coverage.py` | How often does Alpaca's feed (IEX; `--compare sip`) have a bar in each of Fidelity's windows -- the pre-market and after-hours minutes the second source (`live.secondary_feed`) would fill? |
| `probe_tft_composite.py` | The TFT as a buy (`ml_tft`) and as a sell (`tft_take_profit`), each paired with the composition library's other policies, on TQQQ and RSP over the models' out-of-sample window -- does a TFT improve any pairing? See `docs/research/tft-composite.md`. |
| `probe_regime_signals.py` | Which regime indicator actually gets you out of 2022, and at what cost? |
| `probe_regime_integrated.py` | The regime strategy as ONE simulation rather than two spliced return streams. |
| `probe_regime_combo.py` | Trend-follow in bull, deep-dip escalate in bear. |
| `probe_vol_filtered_regime.py` | Hold the trend only when trend and volatility agree. |
| `probe_bull_capture.py` | Why the regime book captures ~1/3 of the benchmark in every bull year. |
| `probe_downturn_tactics.py` | TQQQ: which tactic actually makes money *through* a drawdown? |
| `probe_escalating_risk.py` | Lot size scaling with the underlying's drawdown. |
| `probe_daily_ultimate.py` | Which fund, buy and sell reach +0.1% of equity a session? (TQQQ; Ultimate's buy and regime exit; `docs/research/daily-ultimate.md`) |
| `probe_daily_reserve.py` | +0.1% a session at the least drawdown with the most cash, stress-tested on bears worse than 2022's (0.25% compounded lots, cash while turbulent, the goal pause and a drawdown throttle; `docs/research/daily-ultimate-reserve.md`) |
| `stress_paths.py` | Bears deeper than 2022's (`deeper`, `grind`, `twice`, `fast`) built from a fund's own minute bars, the 2021-peak start, and one shock kept out of `SCENARIOS`: `crash`, a 60% day inside a calm session (2024-12-18 deepened); imported by `probe_daily_reserve.py` and `probe_daily_harvest.py` |
| `probe_risk_overlay.py` | The nightly risk report's overlay, measured (docs/daily_risk_report_plan.md Phase 2): every stage of the plan -- constant tiers, the oracle, the day-type x dose matrix, mapping v1 on the proxy in four forms, grid spacing, the weekly cap, 40 shifted nulls per lever, robustness, stress paths, perturbed and inverted reports, catalyst blackouts, the report's priority over the governor and boosts, an operator following suggestions, and the value-of-accuracy curves on synthetic reports -- on the champion grid, Ultimate and Daily Ultimate; `--report` reads them. `docs/research/risk-overlay.md` |
| `build_proxy_reports.py` | The proxy risk reports for a fund (the report's schema built causally from the outside lake and the fund's bars, `research/risk_overlay/proxy.py`) as an archive a backtest's `risk.overlay` reads; `--baselines` freezes the fund's baselines into `research/risk_overlay/baselines.json`, `--calibrate` prints the tier thresholds set by frequency on 2011-2018 |
| `score_risk_reports.py` | The nightly scorecard of the risk reports: coverage, PIT, pinball loss against a naive normal at VXN's implied move, and accuracy on the synthetic reports' scale, from the tracking service's rows; `followed()` says whether a suggested pause was made. `--forecasts` is the forecast database's nightly step: each report's next session and, once each one's last session has closed, its week, month, quarter and year (`score_horizon`) |
| `probe_risk_governor.py` | Do outside series improve the Daily Ultimate reserve, and in what form? As a veto on the regime or an override of it they cost return; as a consensus pause on new buying (four of five warnings) they trim the drawdown about two points at the same return. Stages `forms`, `frontier`, `robust`, `null` (the pause map moved in time) and `stress`; `docs/research/risk-governor.md` |
| `probe_daily_harvest.py` | Four TQQQ books at drawdown budgets of 40/50/60/70%, banking daily, read from the morning forecast (`daily_harvest_dd`): stages `frontier` (the grid's own levers), `core` (a calm-regime core, plain and forecast-managed), `budget` (the Grossman-Zhou overlay), `fresh` ($250,000 started at the worst moments, the calm-session crash among them), `forecast` (each report source and lever), `refine --budget B` (one budget's book changed one thing at a time, then its choice's neighbours) and `robust` (synthetic reports, paper-ultimate's throttle, bears deeper than 2022, entries after a 43% fall); every run scored to one pinned last session; `docs/research/daily-harvest.md` |
| `build_forecast_paths.py` | The Dec 12, 2026 forecast's four branches as funds `FTQQQ_{BULL,RANGE,BEAR,CRASH}_2027`: TQQQ's real minutes to 2026-12-11, then one seeded synthetic draw of each branch to 2027-04-30 (a bridge through the branch's anchors, conditioned on its stated ranges; real QQQ minute sessions; 3x priced as STQQQ is); `--report`, `--ingest`; `docs/research/forecast-window-2027.md` |
| `probe_ultimate_blend.py` | Every live profile and `ultimate_blend` under one protocol on a TQQQ that lived through 2000 and 2008: fresh accounts opened each January from 1999 to 2021, one continuous account, the regime's lookback moved, stress paths, other funds (`docs/research/ultimate-blend.md`). |
| `screen_daily_exposure.py` | A fast daily screen of exposure rules over 1999-2026 (hundreds in seconds), the deflated Sharpe and PBO of the one chosen, and each timing signal against shifted copies of itself on indices no study used. A screen, never a result. |
| `probe_forecast_window.py` | Every TQQQ book and the `forecast_window` profiles on many draws of each branch (`--seeds`) and on 17 real correction and stress windows (`--analogs`), the way the server runs a windowed backtest; `--variant NAME=JSON` for ad-hoc books; `--daily` for each book's session-by-session statistics (the live profile's evidence); writes to `--out` (scratch) |
| `submit_forecast_window.py` | The study's browser runs: every book on the four branch funds from 2026-12-14, and the forecast books on six real windows, queued at the front of the web server's queue |
| `backfill_chronos_reports.py` | The morning forecast service's Chronos-2 report for every past session (the production generator at 08:00 ET from data before it), for `probe_daily_harvest.py --chronos`; run in the forecast image |
| `probe_sqqq_stop.py` | Does a stoppable SQQQ hedge work now that a loss can be realised? (No.) |

**Costs and signals the backtest does not model:**

| Script | Question |
|---|---|
| `measure_cash_drag.py` | What is the 0%-cash assumption costing the measurement? |
| `probe_settlement_drag.py` | What does T+1 settlement cost the strategies under consideration? |
| `measure_hedge_conditions.py` | Under what conditions can a hedge leg be bought and later sold at a profit? |
| `measure_event_effects.py` | Does a candidate event class actually move volatility? |
| `measure_vol_signal.py` | Does forward-looking implied vol beat the backward-looking measure? |
| `measure_regime_filter.py` | Can a strategy be positive in every calendar year, including the worst? |

`experiments/` holds the shell wrappers that drove earlier sweep
batches; see its own README.

---

## Running them

Both forms work:

    python tools/build_earnings_calendar.py
    python -m tools.pull_extended_history

Scripts that import from `engine/` or `research/` need the repo root on `sys.path`, and
Python puts the *script's* directory on `sys.path[0]` rather than the
working directory — so `python tools/x.py` would fail on `from engine...`
while `python -m tools.x` succeeded. Each carries a small repo-root
bootstrap so neither invocation surprises anyone.
