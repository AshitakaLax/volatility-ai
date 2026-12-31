# Changelog

## Paper accounts in one command, and notes on candidates

- **`tools/paper_account.py add NAME` adds a paper account.** It took edits in about eight places: a
  key file, a config, the registry, a service, two volumes, and mounts in four other services, which
  then had to be recreated. Now every added account lives in one pair of volumes mounted once, its
  trader extends `paper-ultimate`'s service with its own keys and folders, and this machine's accounts
  are listed in a git-ignored `config/deployments.local.yaml` beside the committed registry. The tool
  checks the keys with Alpaca first, and refuses live keys, an account something here already trades,
  and one that holds positions.
- **One reader for the registry** (`engine/core/deployments.py`). The web server and the phone notifier
  each had a copy. The tracking service now finds an account added while it runs.
- **An exposure book can be tried on paper.** `ultimate_blend` and its kind never sell at a target, so
  their backtests carry one out of reach (10.0). The check on a live change took that for a percentage
  typed as a fraction and refused it, so no candidate of one could start a trial. They alone may now
  carry it (`target_out_of_reach`).
- **Notes on a candidate.** The Algorithms page keeps your own words about each one, editable at every
  stage. A save over a note changed in another tab is refused. They stay in the library, out of the
  published profile, which is committed.

## The Fidelity check leaves a sign-in alone

- **A check no longer reloads the sign-in page.** The change below dropped every captured header at a
  sign-out. A check with none loads Trader+ to get some, and that path did not look at where the tab
  was: on December 29 and 30 it reloaded the sign-in page every two minutes for as long as Fidelity was
  signed out, which wipes a form being filled in. `FidelitySession.prime` now refuses to move a tab off that
  page, whoever asks. The test for this had used a tab that still had headers.
- **Signing out forgets the token only.** Each backend's `appid` names Fidelity's own software, not a
  session. On December 29 a sign-in at 08:02 ET was followed by ten hours of `400 Bad Request` on the
  order list. A missing `appid` is a possible cause and not a proven one: a freshly loaded page is now
  given ten seconds to show it, and a refusal says when it was sent without. Needs the
  `fidelity-bridge` service redeployed.

## A new sign-in reaches the Fidelity trader

- **The bridge forgets a session's headers when Fidelity signs it out.** On 2026-12-23 the tab was
  signed in at 09:36 ET and the trader stayed "waiting for the broker" until midnight. The bridge
  keeps the last request headers the extension reported and replays them into every account check;
  the new session's page made no request of that kind, so each check sent yesterday's token and was
  refused, and never took its own step of loading a page for new ones, because it had some. They are
  now dropped when the tab reaches the sign-in page.
- **A failing check loads the tab afresh.** When a read fails on a signed-in tab with nothing trading,
  the check reloads Trader+, takes the headers it sends and reads once more, at most every ten
  minutes. That covers a token the venue no longer takes and a tab that has stopped answering, which
  280 plain retries that day did not. It never moves the tab under a trading loop or on the sign-in
  page. Needs the `fidelity-bridge` service redeployed.
- **Buy and sell pairs walk only the lots that can answer**, as the live books do since yesterday:
  `ComposedStrategy` passes `lots_to_retarget` to its sides, and the trailing and scale-out sells
  answer it. Those pairs simulate about twice as fast, with the same trades (20 pairs on real bars).
- **A sweep in which every combination fails says why.** It used to report `rank_by column 'Total
  Return %' not found`, naming the metric no run had reached instead of what stopped them. The sweep
  and the web server share the one check (`require_ranking_columns`).
- **A run of one configuration no longer simulates inside the web server.** Only sweeps went to the
  shared worker pool, so 900 one-configuration runs shared the server's interpreter 16 at a time: one
  core busy out of 64, 72 runs done in five hours, and pages timing out meanwhile. Every run now uses
  the pool; `jobs: 1` still asks for the server's own process.
- **A reader waits longer for a warehouse being written, and says when it gives up.** While the server
  saved a busy book's trade log, another process waited 10 s and then reported a warehouse with no
  funds in it. It now waits up to a minute and logs why it could not open.
- **The study is in Run History.** `tools/queue_ultimate_blend.py` queues its books, the race's
  finalists and the library as browser runs, which the server records in the warehouse.
- **Every algorithm raced against `ultimate_blend`**
  ([study](docs/research/ultimate-blend.md#results)): 2,797 configurations tried and 1,955 measured,
  57 buy rules crossed with 16 sell rules among them, on accounts opened each January from 1999 to
  2021; the rest need a trained model or data the warehouse lacks. Two beat it on both
  numbers fixed beforehand, Ultimate-URSP's buying with `signal_take_profit` or `regime_exit_partial`,
  and their neighbouring settings do too. The blend stays the pick: they lose 58-61% at worst against
  its 44%, and held to its drawdown they earn 16-19% a year against 23%.
- **A study keeps its bars.** A dividend rescaled TQQQ's whole history in the middle of that race and
  moved results by up to 2.6 points of CAGR in one window. `tools/probe_ultimate_blend.py` now saves
  the bars it first loads beside its results, and its `rescaled` stage measures how much of a gap is
  only that. `SignalTakeProfit`'s description said it sells a high; it sells the first bounce out of a
  dip.

## One simulator, a faster walk, and a book tested on every year since 1999

- **`ultimate_blend`, a daily exposure book on two timing signals under one bear gate**
  ([study](docs/research/ultimate-blend.md)). Every book a deployment may run was chosen on
  2017-2026. Measured on fresh accounts opened each January from 1999 to 2021, their median CAGR is
  8-17%, and their calm regime turns out to sit on one lucky lookback. The blend's median is 30.8% at
  a similar drawdown, and moving its settings barely moves it. Seventeen candidates for a third signal
  were tested by a rule fixed beforehand, and none earned a place. It is not the best book on 2017-2026
  alone, its drawdowns are deep (42-44%), and a crash on a calm day costs it more than the grids.
  Nothing trades it: a deployment needs an image that has it, then a paper trial.
- **`tools/probe_ultimate_blend.py`** reruns the comparison for every live profile, and
  **`tools/screen_daily_exposure.py`** screens hundreds of daily exposure rules in seconds, with the
  selection statistics and a shifted-signal null.
- **One simulator.** `research/optimization/simulation.py` holds the bar-by-bar loop, split into the
  phases the live tick has; it was an 855-line method of `OptimizationController`. The second replay
  engine, `intraday_validation.py`, is gone: it computed its own buy level, so it ignored every
  strategy's, and it skipped the risk clamp. `validate_finalists_intraday` now runs the one simulator,
  which gained the only thing the other could do (`intrabar_priority: buy_first`). Results are
  unchanged: 39 runs of thirteen books on real bars, 2007 to 2026, match trade for trade.
- **`SizingStrategy.lots_to_retarget`.** On a retargeting walk every open lot was asked for a new
  target, though only a lot not seen before or just part-sold can answer: 19 million calls in three
  years of bars, about 70% of a simulation's time and the same waste on each live tick. A strategy
  now names the lots that can answer. The slowest books simulate up to three times faster, with the
  same trades. A test stops a subclass from inheriting its parent's answer for its own rule.
- **The live loop survives an exchange that behaves badly.** `engine/tests/test_live_loop_fuzz.py` runs
  it against one that fills late, in pieces and at moving prices, refuses, goes unreachable, and
  kills the process at any write or with an order taken and not yet answered. After every tick the
  books must be the exchange's, and every restart must pass the real reconciliation. It found these,
  all fixed:
  - **A crash could forget a payment.** A fill's lot was saved at once and its cash at the tick's end.
    The lot, the cash and the order are now one write (`LedgerStore.atomic`).
  - **A crash while sending lost the order.** It was recorded only after the broker answered, so one
    whose process died in between filled with nobody tracking it. Every order now leaves through
    `LiveTradingLoop._place`, which writes it down first; the next start finds it at the broker by its
    id, or drops it when it certainly never left (Fidelity answers that from the confNum it writes
    before committing: an order that may be live is never dropped).
  - **The same cash could be spent twice.** A buy still unfilled at the next tick held nothing back
    outside the venue-window deployments; the broker refuses the second, which stops the trader.
  - **The $5 rule could stop the trader for good.** Reconciliation trimming a lot by a hair while a
    sell for its old size rested made that fill raise, and raise again at every restart. A fill now
    takes what the lot holds.
  - **Two open lots could share an id.** A partial fill's lot was numbered by how many lots were open,
    so a sale between two fills repeated a number and the second lot overwrote the first in the store.
  - **Lots changed places at every restart.** They were reloaded in order of their last write, so one
    retargeted or part-sold went to the back, and oldest-first and newest-first sales took other lots
    live than in a backtest.
  - **Lots of a billionth of a share stayed open.** A share count under a millionth is now none
    (`SHARE_EPSILON`): one number for closing a lot, booking a fill and comparing positions.
- **A start says when the broker's cash and the ledger's have moved apart** since the last one: a
  dividend, a fee, a deposit, or a fill the ledger lost. Logged, never a halt. Reconciliation's other
  notes, gathered before and never shown on a start that succeeded, are logged too.
- **One way out for an order.** Five copies of the code that sends one are `LiveTradingLoop._place`.
  The in-flight order (`engine/trading/tracked_orders.py`) and the cash instrument's side of the loop
  (`live_cash_instrument.py`) have their own modules, so the loop is no longer than before it had one.
- **CI is green-able again.** It had failed on `main` since at least December 12: lint ran over
  installed third-party skills, and a test assumed this machine's 64 cores. The bridge test that failed
  locally waited for a `close` event Node 22.23 no longer sends for a refused socket.
- **A backtest says when idle cash earns nothing** because the rate history is missing. It fell back to
  0.01% without a word.
- **The Live page, the phone app's book and its notices know the cash instrument.** They valued a book
  at its cash plus the traded fund's lots, so 98% of it parked in a T-bill fund would have read as a
  98% loss, and its purchases as trades in the fund.

## A book can hold its idle cash in a second fund

- **`cash_instrument`, the first slice of a book with more than one instrument** (`engine/roadmap.md`
  item 1). The books sit in cash on most sessions: no fill on 54% of them, and paper-ultimate held
  about 83% of its account in cash in December. Interest on idle cash was the one slow-day lever
  that paid (+1.2 points of CAGR and 1.5 points less drawdown on Forecast Harvest), and every
  untested idea on the "Fund" axis needs a second instrument first. A book now keeps
  `reserve_pct` of equity as cash and holds the rest in a named fund (a T-bill ETF such as SGOV),
  brought back to the reserve at each session's first bar. A buy the reserve cannot cover sells
  that fund's oldest lots, each sale permitted by the no-loss guard, and waits a bar for the
  proceeds; when the permitted sales cannot cover it, nothing is sold and the buy is not made.
  Under T+1 only the session's refill can use a sale's proceeds.
- **The buy waits a bar, in the backtest too.** The live loop learns of a fill when it polls on a
  later tick, so a sale placed this minute cannot pay for a buy this minute; the backtest keeps the
  same timing so the two decide alike. The cash a funding sale raised is held out of the next
  session's rebalance until the buy has been decided again: without that, a sale on a session's
  last bar was swept straight back at the next open and the buy never came (found on daily bars,
  where every buy stalled).
- **The strategy never sees it.** The fund's value counts as cash in the context a strategy sizes
  from, so every strategy's sizing and its `equity - cash` exposure are unchanged. A test pins
  this: with a fund that never moves and costs nothing, a run is the run without it, to the cent.
- **Live on Alpaca paper only.** The trader reads the fund's price each tick, places the session's
  rebalance and the funding sales (instrument orders tracked like any other, under their own
  symbol), books their fills to a new `instrument_lots` table, and reconciles that position with
  the $5 rule; its report gains a `cash_instrument` part. `BacktestConfig.validate` refuses it on
  real money, Fidelity and the extended-hours windows. No deployment config names one yet.
- No result changes: without the section, configs serialise, hash, simulate and trade as before.
  `cli.py backtest`/`search` load the fund from the warehouse; the web form and the Live page do not
  show it yet. Rows gain `Cash Instrument *` metrics, and the warehouse hash includes the setting
  when it is present.

## A rounding difference no longer halts a trader

- **A position difference worth less than $5 is reconciled, not halted for** (the owner's rule,
  `live.auto_reconcile_usd`, default 5.0; 0 halts on any). paper-ultimate's lots summed to 3e-9
  shares fewer than Alpaca's position: a float residue worth a millionth of a cent. Every start
  halted on it, from the 12-16 open through the 12-17 open, and a manual reset could not help,
  because the next start found the same residue. The newest open lots now take or give such a
  difference at their own buy price and exit target (`AssetLotLedger.adjust_open_shares`, an
  `auto_reconcile` revision in the store). It is valued at the broker's price (Alpaca's
  `current_price`), or at the dearest open lot's price where the broker gives none (Fidelity). The
  rule applies at startup and in the after-window audit; an engine readied before its broker
  connects has its own ledger adjusted. Unchanged: every order discrepancy halts, a larger
  difference halts, and a position with no local lot is never imported (one too small to halt for
  is noted).

## A refused order no longer stops the trader, and the phone names what trades

- **Alpaca's wash-trade refusal skips that order, not the session.** The Forecast Window's paper
  trial leaves many short-target sells resting just above the price and buys small dips; on its
  first morning (2026-12-15) a buy came due while one of those sells rested under the ask, Alpaca
  refused it as a "potential wash trade", and the loop exited: five times in 26 minutes, until the
  supervisor gave up for 30 minutes. `AlpacaBroker` now raises `OrderRefusedError` for that refusal
  alone (its code 40310000 is shared with insufficient buying power, which still stops: it may mean
  local state is wrong). The loop skips the order, says why on the Live page, and decides again on
  a later bar; a refused sell leaves its lot to be offered again.
- **The app shows the algorithm in force** on its home screen: its name, what it does, and when and
  why it was switched. An account's label says what the deployment was set up for ("Ultimate
  (paper)"); paper-ultimate has traded a Live-page switch since 12-15. The trader notifier relays it
  from the web server's deployment view (`fidelity_gateway/bridge/algorithm_feed.py`, the status's
  `algorithm` part, `algorithm-part-v1.json`), so it holds between sessions, when the trader reports
  nothing. The Fidelity bridge host relays the same part for the Fidelity account (`host
  --web-url`, `--no-algorithm`).

## The run history backed up, and the earnings list brought up to date

- **`output/` and `warehouse/` live on a 4 TB drive now** (`/mnt/hgst`, linked from the checkout).
  `/home` had 4 GB left. `.gitignore` matches the links, which a trailing-slash pattern does not.
- **The backup service mirrors them** (`tools/mirror_files.py`, after the nightly archive): every
  run, the queue's checkpoints, the candidates and each simulation's trades into
  `/workspace/backups/mirror/`. They had no copy anywhere; the archive holds the databases only.
  New and changed files only, nothing deleted, databases left to the archive. It stops at a 50 GB
  free-space floor, as that disk also holds Docker's data and the ledgers' volumes.
- **The earnings list gains 2026-11-18 (NVDA) and 2026-12-10 (AVGO)** from EDGAR. The traders
  already flagged both from market-inputs' file; backtests of those sessions, the tracking
  service's shadows included, did not. The tests of the live file are now relative to the list's
  end, so adding sessions no longer breaks them.

## Forecast Window: a book for the Dec 12, 2026 forecast, and the forecast's branches as funds

**Asked for a custom forecast algorithm making the most profit from the Dec 12 reports, built from
the existing strategies, the ledger reviewed for what fits, and backtests in the browser.**
`docs/research/forecast-window-2027.md`.

- **`forecast_window`** (`research/strategies/forecast_window_sizing.py`): Daily Harvest with a cap
  on the capital the grid may commit, by which of the forecast's branches the index's crossings
  leave live (range, recovery, shallow bear, deep bear) and by its level, read from TQQQ's own price
  net of its daily-reset decay. Winners are trimmed back to the cap; inside the window nothing is
  sold below cost (`window_regime_exit: profitable`), and the turbulent grid buys there only. With
  no window it is `daily_harvest_dd` exactly (pinned).
- **The cap counts what the lots cost, not what they are worth.** Capped on market value, the cap
  refilled as lots fell and the book averaged a bust down to −80% (2000, 2008).
- **`FTQQQ_{BULL,RANGE,BEAR,CRASH}_2027`** (`tools/build_forecast_paths.py`): TQQQ to 2026-12-11,
  then one draw of each branch, conditioned on the report's stated ranges, on the backtest page
  (`KNOWN_DATA`) and kept out of the daily refresh (`STATIC`). They are draws, not forecasts.
- **Result.** +11.1% expected over the window (fresh draws) against −2.3 to +0.8% for the
  committed books and −5.3% buy-and-hold; it rests on the forecast's levels (+2.3% with them 3%
  off) and trails Ultimate on real corrections, losing 39–46% in busts past the forecast's floor.
  A balanced profile gives up 2.8 points for 13 fewer points of worst drawdown.
- **A run may ask for causal fills** (`RunRequest.intrabar_fill`, mirrored in
  `web/src/types/backtest.ts`). The first browser runs, on the server's default `level` booking,
  came back at +4.6% expected against the study's +11%. The book's turbulent grid sized a buy at a
  stale level 16% above the market, read the index from that price, capped itself shut and sat out
  weeks. The committed books barely move between the two bookings. Omitted, the field stays
  `level`, so every recorded run reproduces. A report names it when it is not `level`, and the
  detail re-run carries it. The 56 causal runs expect +12.1% (aggressive) against +2.2% for the
  best committed book.
- **A live profile, `forecast-window-aggressive-tqqq`** (`config/live_profiles/`), at the committed
  defaults, with its session-by-session statistics as evidence (`tools/probe_forecast_window.py
  --daily`). If the forecast holds: +0.102% a session, up on 53% of sessions and flat on 2%, where
  the committed books are flat on 45–70%. On real stress windows: −0.471% a session.
- **A restarted trader counts its open lots toward the cap** (`ForecastWindowSizing.resume`). The
  committed cost was built from lot walks, and a cold start whose first bar walked nothing would
  have bought past the cap. Backtests never resume, so no measured number moves.

## Year by year on the Results page, beside buy and hold

**Asked for a table and graph of each year's return and the fund's balance at each year end, then
for buy and hold beside it.** The Results page now has a "Year by year" section
(`web/src/components/backtest/AnnualPerformance.tsx`): a grouped bar chart of each calendar year's
return, strategy beside buy and hold; a chart of the balance at each year end, logarithmic once
the balances span more than 20x; and a table with both balances, both returns, the difference
in points and the deepest fall within each year.

- **Derived, not sent, where it can be.** The strategy's years come from the daily equity curve
  the report already carries (`web/src/lib/annual.ts`), by the engine's own `annual_returns`
  arithmetic: on an STQQQ run the worst and best rows equal `worst_year_pct` / `best_year_pct`.
- **Buy and hold needs the fund's price, which the report did not carry.** Each fund now has
  `hold`: its close at the first bar and at each year's last (`tools/export_ui_data.py`
  `year_end_closes`, about thirty numbers for 27 years). Years split on the bars' own index, as
  the equity curve's do. A report archived before it shows the strategy alone.
- **Two charts, not two axes.** A percent and a dollar balance on one chart's two scales invite
  comparing heights that mean nothing to each other.

## One process pool for every sweep the web server runs

**Asked whether configurations over the same dataset could share the CPU better and use less
memory.** On 2026-12-11 the web server ran 8 lanes, each run with its own pool of 7 workers. Load
was 14 on 64 cores: a run of 9 configurations runs 7, then 2, while 5 workers wait for the
slowest. On STQQQ that wait is hours. The 20 idle workers of 42 held 47 GB (PSS), more than the
22 busy ones (39 GB).

- **`research/optimization/worker_pool.py`: one pool, fed by every lane.** A run queues up to the
  pool's size of its configurations (`server/backtest.choose_jobs`), so another run's work fills
  its tail. A Bayesian run keeps its lane's share in flight, since it learns from what finishes.
  `VAI_SWEEP_POOL_WORKERS` (compose: 56, the lanes' old total; 0 restores a pool per run).
- **The bars go once per worker, not once per configuration.** A sweep writes its controller once
  to a file named by the hash of its bytes; a task carries the name, and each worker keeps one
  dataset with the per-bar caches it builds (`VAI_SWEEP_WORKER_DATASETS`, default 1). Measured on
  STQQQ: 181 MB pickled and 2.2 s of cache building saved per configuration. Small beside a
  configuration's minutes, but queueing 56 configurations no longer means 56 pickled copies.
- **Memory.** Workers start from a forkserver, so a long-lived one does not pin the server's heap
  as it was when forked. Each returns freed heap after every configuration (`malloc_trim`).
  A worker waits to start a configuration while the container has less than
  `VAI_SWEEP_MIN_FREE_GB` (6) free, unless nothing else is running.
- **What a stop and a lost worker do.** A pause cancels the run's configurations still waiting in
  the shared queue; they were never checkpointed and run on resume. A worker that dies breaks the
  pool for every run: the pool is replaced once, each lost configuration resubmitted once, and
  lost again it becomes an error row rather than a crash loop.
- **Unchanged:** the simulation, the rows, and the full result each configuration returns. The
  owner wants every simulation's execution reproducible, so returning only a summary from the
  workers was left out.

## Docs: research organised around studies; the algorithm catalog cut to what can be built here

**Asked to review `docs/`, find a cleaner way to manage the research so that new algorithms,
different from the current ones, are easier to create, remove what has no value and simplify.**
The research itself was sound: fourteen design logs, each a question answered by measurement.
But nothing indexed them, each restated the owner's brief and the measurement protocol, and
`docs/` was 846 files and 105,000 lines, 822 of the files a catalog of published algorithms the
owner's rules mostly exclude. A search of `docs/` for any idea returned the catalog first. It is
now 206 files and 32,000 lines.

- **`docs/research/README.md` is where a study starts.** It says where each kind of research
  artifact lives, the eight steps from a question to a pinned profile, the brief (once), and the
  measurement protocol the recent studies share (causal intrabar fills, dynamic slippage, the
  window and its splits, stress paths, nulls, the selection rule). It lists the two families built
  so far (the TQQQ grid books, all Ultimate plus additions, and the RSP exposure books) with each
  one's headline, the lessons the studies measured, and the axes along which nothing different
  has been tried, each with where to start. It ends with one row per study. `TEMPLATE.md` is the
  shape the recent logs converged on, answer first.
- **The roles are explicit.** `docs/research/` records the project's own algorithms; the
  algorithm ledger is prior art, the check before building. The ledger stopped following the
  studies after Daily Ultimate (Ultimate-RSP, the governor, Forecast Harvest and Daily Harvest are
  not in it), so it now says so at the top instead of reading as the index.
- **The catalog keeps every verdict and drops the pages that cannot become an algorithm here.**
  Removed: 275 pages of specific algorithms with no form inside the owner's rules (short legs,
  options, futures, crypto, execution at institutional size, quantum hardware; every one the
  triage called "not useful" is among them); 349 concept pages, 269 out of scope and 80 the triage
  found no evidence for; the 14 pages listing 13,800 title-generated names ("Quantum Scholarly
  Regime Switching Allocator Mod-3520") by rank; the 400 KB CSV import; and
  `tools/build_algorithm_ledger.py` with its test. Every algorithm and concept page had been edited
  by hand since the import, so the tool generated only the rank pages and the indexes; it has
  nothing left to build. Kept: the 150 in-scope specific algorithms, 29 concepts (the 16 in-scope
  ones researched in depth, the 13 the triage found in use or worth testing),
  `implementation_status.csv`, and every ledger entry with its reason. `docs/algorithms/README.md`
  went from 1,007 lines, which repeated the ledger's §8C tables row for row, to 244: an index with
  the worth-testing entries first.
- **History.** `QUICK_START.md` (stale: 807 tests, deployment names that no longer exist) and the
  finished web UI roadmap are gone. The implementation ledger stays: its architectural decisions
  (D1 onward) are recorded nowhere else.
- **Stale status lines corrected.** The composition plan said "not yet implemented" above seven
  phases marked done; the risk report plan said Phase 2's runs were pending after they had run and
  no lever passed.
- **Tests.** `tests/test_docs_links.py` (new) fails when a relative link in `docs/`, a top-level
  guide or a section's `CLAUDE.md` points at nothing; there were none before this change and none
  after it. `research/tests/test_catalog_registry.py` takes over the retired builder test's checks
  worth keeping (every code reference in `implementation_status.csv` resolves; every ledger ID it
  cites is registered) and adds one (each page is a registered entry). `test_catalog_concepts.py`
  checks each kept concept page against the code instead of requiring a page for all 34.
- **Not done, on purpose.** `research/catalog/` (about 19,000 lines of reference code and 36 test
  files for every ledger entry, crypto, options and quantum included) is untouched. It is code, and
  retiring its out-of-scope modules is a decision of its own. `ml_plan.md` and
  `daily_risk_report_plan.md` stay in `docs/`, where 41 files cite them by path.
- **Anything removed comes back with** `git checkout 034c813 -- docs/algorithms docs/history
  tools/build_algorithm_ledger.py tools/tests/test_build_algorithm_ledger.py`.

## Feature: the Android app keeps its accounts across an uninstall

**Asked for the app to keep its connection info when it is uninstalled, and
to check for it at start-up after it is installed again.** Android gives an
app no moment at uninstall: it wipes the app's storage without running any
of its code. So the app keeps its accounts, all the time, in two places an
uninstall does not reach, and its first start looks for them.

- **Android's own backup** (`AccountsBackupAgent`). It holds the accounts
  (each listener's address, key, name and broker, and what it notifies
  about), and only those.
  - Only into a backup end-to-end encrypted with the phone's screen lock, or
    a transfer straight to a new phone. Into any other, nothing, and what an
    earlier one put in is taken out. A key in a backup Google can read would
    break the app's rule that keys stay private.
  - Key/value backup, not Auto Backup. Auto Backup stops the app to back it
    up and waits while it is in the foreground, and the watching service
    always is. Key/value runs beside it every few hours while the phone
    charges.
  - Android restores it before the app first opens, and only into an app
    with no account of its own (`AccountBackup.restore`). It needs the same
    signing key, so it covers a release after a release, a reset phone and a
    new phone.
- **The backup file**, kept on the Connect page under **Keep your accounts**,
  for every reinstall Android's backup cannot restore: a debug build (each
  has a throwaway key), a phone with backup off or no screen lock.
  - The file is chosen once in Android's picker, opened on Documents.
  - A passphrase of at least 8 characters seals it: PBKDF2-HMAC-SHA256 at
    600,000 rounds (OWASP's 2023 count), then AES-256-GCM. The tag also
    covers the plain header (when it was written, how many accounts), so no
    part of the file can be changed unnoticed.
  - The app keeps the derived key, never the passphrase. `Keeper` writes the
    file again whenever an account changes, so it is never behind the
    accounts. A change neither backup keeps (a notification's "Mute 1 h")
    writes nothing.
  - Each start checks the file is still there and says so on the Connect
    page if it is not.
- **The start-up check.** Installed again, the app opens on Connect:
  - **Your accounts are back** when Android's backup restored them (they
    are watched at once);
  - **Restore from a backup file** when there are none.

  Restoring a file over existing accounts replaces them, after asking, and
  that file becomes the one kept.
- **Not "Keep app data".** Android 10's uninstall dialog can keep an app's
  data (`hasFragileUserData`). But kept data blocks installing a build signed
  with another key, which is exactly the debug-to-release switch that loses
  the accounts today.
- **Checked off-device.**
  - Core: `BackupTest.kt`, 10 tests. Its vector, `backup-file-v1.json`, was
    sealed by an independent implementation (Python's `cryptography`,
    written from the format's description), so the PBKDF2 and AES-GCM
    parameters and the header the tag covers are checked across two
    implementations.
  - The app module compiles against Robolectric's Android 15 framework jar,
    with core as a jar of its own.
  - The Connect page's new states and the passphrase dialogs were rendered
    in light and dark.
  - The backup agent, the picker and the restore at install need a phone:
    the PR's "Android app" check builds the APK.

## Feature: News and Forecast pages in the Android app

**Asked for a News tab with the day's items that move the forecast, and a
Forecast tab with the day's forecast, in the Android app, looking clean.**
The app hears only its listeners, never the web server, so the trader
notifier now relays both in each deployment's status, as a new `forecast`
part (the app's PROTOCOL.md).

- **The notifier's forecast feed** (`fidelity_gateway/bridge/forecast_feed.py`).
  It relays the coming session's calendar (FOMC, megacap earnings, CPI, jobs,
  PPI, PCE) and the risk report in force for each deployment's fund. That is
  the same report and calendar the web UI's Forecast tab shows.
  - It reads them from `web`'s own read routes, GETs only and over HTTP.
    `fidelity_gateway` still imports nothing from `research/` or `server/`,
    and the server stays the forecast database's one owner.
  - It refreshes every 60 s on a thread of its own, so a slow web server never
    delays the journals' poll.
  - A failure keeps the last forecast read and says since when it failed.
  - Nothing in the part changes with the clock alone, so the phone is sent
    the status again only when the forecast changes.
  - `--web-url` / `VAI_WEB_URL` sets the address (default
    `http://127.0.0.1:8000`; compose's `VAI_NOTIFIER_WEB_URL`), and
    `--no-forecast` turns the relay off.
- **One shape, two sides.** `core/src/test/resources/vectors/forecast-part-v1.json`
  holds the part. `test_forecast_feed.py` checks that the feed makes exactly
  it, and the app's `ForecastTest.kt` reads it. The root
  `tests/test_notifier_forecast_seam.py` runs the feed against the real server
  routes, with a report the real generator made.
- **News page.**
  - The coming session's events, each at its New York time, with its kind
    and impact.
  - How the FOMC / earnings factor widened or narrowed that day's forecast,
    with the effect measured on the fund's history.
  - The market readings the forecast was made from.
  - The next four sessions. A later day is never called quiet when its
    megacap earnings are not known yet.
- **Forecast page.**
  - The expected move in percent and dollars.
  - The day's range: 5%, median and 95%, drawn about zero by a small
    `RangeBar` view.
  - The regime, volatility, gap risk and skew.
  - Every horizon from a day to a year, as returns or prices.
  - The model that made it, when, and from which close.
  - Before the morning's report, it says one is to come.
- **Accounts without a forecast.** A Fidelity account, whose bridge sends no
  forecast, shows the one an Alpaca account sends for the same fund, and
  says which.
- **Two new tabs**, News and Forecast, after Activity, with icons drawn like
  the others.
- **Figures** on the new pages use the sans-serif face with tabular digits
  (`Ui.text(tabular = true)`): columns line up without monospace's wide
  punctuation. The existing pages are unchanged.
- **Light and dark.** Every colour comes from the app's tokens, so both
  themes work.
- **Checked off-device.** The Android SDK cannot be fetched here, so the app
  module was compiled against Robolectric's Android 15 framework jar, with a
  generated `R` and core as a jar of its own: the module boundary the real
  build has, where a core property is never smart-cast. Its News and Forecast pages were rendered with Robolectric's
  native graphics: light and dark, the $ view, the empty states, a borrowed
  forecast and a failing feed. CI's `assembleDebug` / `assembleRelease` is
  the authoritative build.

## Feature: the forecast knows the day's events: FOMC, megacap earnings, CPI, jobs, PPI and PCE

**Asked whether TQQQ's earnings could be a factor in the forecast, and for the
day's inputs on the Forecast page.** TQQQ has no earnings of its own. Its
index does: the nine megacaps the engine's earnings calendar follows carry
about half of the Nasdaq-100. Using them is plausible on three counts:

- **The effect is real.** The calendar's own measurement on ten years of TQQQ
  minute bars: intraday volatility 11% higher on a reaction session (t = 2.89),
  34% higher on an FOMC day. The reporting company gaps 3.5–8.2% on average at
  that open.
- **It is known in advance.** A release date is public before the session, and
  EDGAR names the reaction session the evening before (20:45 ET, or 07:30 ET
  before the 07:45 morning report). Labelling past sessions with it reads no
  future.
- **The forecast cannot see it yet.** Chronos-2 is given calendar columns and
  close-known series only, and the historical baseline is the same
  distribution every day.

So the factor is added. It is measured, not assumed: each run measures it again
on the 1,260 sessions the forecast already downloads.

- **The event factor** (`research/forecast_generator/events.py`). Each past
  session is labelled FOMC, earnings or quiet. Each class's mean absolute
  deviation is compared with the window's. Each ratio is shrunk toward ×1 by
  its sample size, so 30 sessions count for half. Each forecast session's daily
  quantiles are then scaled about their median by its class. The median never
  moves: an event changes how wide the day is, not which way it goes. The
  target session uses its known class. A later session uses FOMC or not-FOMC
  only, because the next release dates are not known here. A session past the
  FOMC calendar keeps ×1. The factor applies to both engines. The
  diagnostics show the ratios, their samples and the target session's
  multiplier.
- **Gap risk is high on an earnings reaction session** when no pre-market move
  was read (an evening run): the proxy report's rule. A morning run still uses
  the pre-market move it reads.
- **The report's `next_day_catalysts` are filled.** They were always `[]`.
  They now list the FOMC statement (14:00 ET), the earnings reaction (with the
  companies when EDGAR names them), and CPI, jobs, PPI and PCE (08:30 ET). The
  overlay mapping already added FOMC and earnings itself, so only the macro
  releases are new to it. On a CPI or jobs day its catalyst component reads
  high, and on a PPI or PCE day medium. Every deployment's overlay is advisory,
  so this changes what is suggested and logged, not what trades.
- **A macro release calendar** (`engine/data/macro_calendar.py`): CPI,
  Employment Situation, PPI (BLS) and PCE (BEA), from 2026-12-01 through
  December 2027. The dates were read from the agencies' published schedules
  through web search, because the build network reaches neither host. A
  second, separate search confirmed each schedule, and a test checks that every
  date is an NYSE session. It has no history, so it is not part of the factor and the
  proxy cannot use it.
- **The Forecast page shows the day's inputs.** The Next session card lists what
  is on the calendar for the coming session and the four after it
  (`GET /api/forecast/status` → `calendar`). A report's view leads with its
  session's events, what the factor did to that session, the measured effect
  behind it, and the market readings it opened on. A report made elsewhere (an
  LLM's, a pasted file) shows its own catalysts. A note appears when a calendar
  cannot speak for the session: it has run out, or the EDGAR refresh has not
  run since the last close.
- **The `forecast` service mounts `./data/external` read-only**, for the EDGAR
  reaction file. Without it, the morning report could not know a reaction
  session after 2026-11-03.
- **Generator v2** (`prompt_version` `forecast-generator-v2`, and the report's
  `model` ends "FOMC and megacap-earnings sessions scaled"). The backfilled v1
  reports in `docs/research/daily-harvest.md` are unchanged. A v2 backfill
  needs an output folder of its own.
- **Not measured here:** the factor's size on real TQQQ history. This
  environment reaches no market data. The first real run will show it on the
  page.

## Research: Daily Harvest, four TQQQ books at drawdown budgets of 40, 50, 60 and 70%

**Asked for four algorithms that hold a drawdown of 40, 50, 60 and 70%, take
daily profits from TQQQ's volatility and let the forecast set how much is
bought and sold.** In a cash account the history never comes near those
budgets: the whole Forecast Harvest family tops out at about 0.15% a session
with a 25–30% drawdown. Every way found to spend more budget bought drawdown,
not return: bigger or compounding lots, holding through turbulence, a
turbulent grid, a calm-regime core, bigger capitulation bets.

The budgets bind for an account started fresh at the worst moment. The worst
measured is a 60% crash inside a session the regime reads as calm, which takes
Forecast Harvest 67.6% from a fresh start. A Grossman–Zhou floor holds each
budget: no buy past a multiple of the cushion over (1 − B) × the peak.
`docs/research/daily-harvest.md` has the whole study.

| Profile | Floor | Per session | CAGR | History DD | Worst fresh account | Banking |
|---|---|---|---|---|---|---|
| `daily-harvest-40-dd-forecast` | 40% at 1.6× | 0.087% | 24.5% | 21.3% | 39.4% | 33% |
| `daily-harvest-50-dd-forecast` | 50% at 1.6× | 0.116% | 33.7% | 22.1% | 49.3% | 41% |
| `daily-harvest-60-dd-forecast` | 60% at 1.64×, day parts from +0.1% | 0.142% | 42.8% | 23.0% | 59.7% | 50% |
| `daily-harvest-70-dd-forecast` | 70% at 1.6× | 0.144% | 43.4% | 24.4% | 66.5% | 54% |

Banking is the share of invested sessions that bank a profit.

- **New strategy `daily_harvest_dd`** (`research/strategies/daily_harvest_dd_sizing.py`):
  Forecast Harvest plus a drawdown budget (`dd_budget`, `dd_multiplier`, `dd_tail_k`), with
  every addition off by default (all off is Forecast Harvest, blotter for blotter). The
  additions measured: a calm core (plain and forecast-managed), a buy floor from the
  forecast's 5% quantile, a turbulent grid, regime-exit variants, forecast volatility
  targeting, banking ahead of a wide day, and a day-fraction tilt. The budget only stops
  buying. The one loss path is still the regime exit behind `allow_signal_exit`.
- **The 60% book was refined** (`--stage refine --budget 60`, 161 runs, each in its own
  fresh accounts). Day parts sold from +0.1% rather than +0.2% hand cash back to the grid
  sooner, which helps return, banking and drawdown together. A floor at 1.64× (survives a
  61% day) buys a little more. A smaller day part earns up to 0.0055% a session more but
  banks on far fewer sessions. None of the choice's six neighbours beats it by more than
  0.002% a session.
- **The forecast sizes the day, not the direction.** Chronos-2 was backfilled for 2,490
  sessions (`tools/backfill_chronos_reports.py`). Its direction calls carry no skill, and its
  σ ranks like the VXN proxy but runs narrow. No book depends on it being right: wrong,
  useless and good synthetic reports move the 60% book by at most 0.001% a session.
- **`tools/probe_daily_harvest.py`** has the stages frontier, core, budget, fresh, forecast,
  refine and robust. Every run is scored to 2026-11-27 (`END`): the warehouse gains a
  session a day, and stages run on different days must compare.
- **`tools/stress_paths.py`** gains the `crash` shock: a 60% fall spread through a calm
  session.
- **A spent budget is a stop.** After a crash takes a book to its floor it holds its cash
  until an operator resumes with `reset_drawdown_baseline`.
- **paper-ultimate's own drawdown throttle stays when a profile is switched in.** Under it the
  60% book trades at 0.132% with a 19% drawdown. Widening it is the owner's call.
- **Not promoted:** paper only until a paper trial passes.

## Feature: the Forecast tab shows every horizon ahead and every report's record

**The tab showed one report, the last made in this browser, and forgot it on a
restart.** From the morning service on, the report that matters is made in
another container, so the tab could not see it at all. Past reports were only
on the Live page, next session only and the newest per session, and a report's
week-to-year forecasts were a table nobody could check.

- **Next session:** the report the traders will read for the coming session,
  from the forecast database: when it was made, by whom (the forecast service,
  a name, a file, a trader's archive), the model and which traders it went to.
  If there is none yet, it says so. Generate sits beside it.
- **Looking ahead:**
  - A fan of the report's 90% range, middle 50% and median, from the base
    close through a week, a month, a quarter or a year, in % or in dollars.
  - One horizon's whole distribution, drawn from the report's bins, with its
    5%, median and 95% marked.
  - Any other kept report laid over both in gray, to compare.
  - Once a horizon's close is in, where the fund actually was, with the Live
    page's marks.
- **Track record:**
  - How often each horizon's close landed inside its ranges, for the report
    in force each session and for each model.
  - The Live page's forecast-against-the-close chart.
  - Every report, a session's evening and morning ones both. A click on a
    row or a column opens it above.
- **Longer horizons are scored.** The nightly step (`tracking`, or
  `score_risk_reports.py --forecasts`) now scores each week, month, quarter
  and year forecast against the close of its last session, once that has
  closed. That close is measured from the same prior close as the next
  session's score, and the report's own session counts as the first, so a
  week ends four sessions later. The scores are kept in a new
  `horizon_scores` table.
- **What a report read is kept.** The Forecast tab's Keep and the forecast
  service send the generator's snapshot, diagnostics and sources beside the
  report (`inputs`, a new table), so "What it read" still shows a week later.
  Inputs that name another fund or session are refused (422). The service
  keeps the report without its inputs rather than lose it.
- **Every report kept before this is included.** All were stored whole, so
  their horizons, outcomes and longer scores show like any other. What they
  read was never recorded, since they were made elsewhere (an LLM, the public
  Chronos-2 service), so their "What it read" says so and nothing is
  reconstructed.
- **Server routes:** two new read-only routes, `GET
  /api/live/risk-forecasts/reports` and `.../report?sha256=`. The database
  gains its two tables the next time it is opened (`user_version` 2); nothing
  already stored is rewritten. `upcoming_session` moves into
  `engine/core/trading_calendar.py` for the Live route and the Forecast tab
  to share.
- **One new colour token:** `--series-1`, a blue for the report shown when a
  gray reference is beside it. It passed the dataviz palette validator's
  colour-blind and normal-vision checks against the page's gray in both
  themes.

## Feature: the risk report is made, kept and applied each trading morning

**A `forecast` service now does each morning what the owner did by hand**
(Nov 25: a report at 07:44 ET, then Check and Apply at 08:37). At 07:45 ET on a
session day, `tools/forecast_morning.py` makes the TQQQ report with Chronos-2
through the Forecast tab's generator. It keeps the report in the forecast
database, where `forecast_from_db` reads it at the open and `tracking` scores
it, and applies it to every paper deployment that takes TQQQ reports and is
up.

- **Through the Live page's own routes:**
  - Check: `POST /api/live/risk-forecasts`.
  - Apply: `POST .../commands`, `apply_risk_report`.

  `server/risk_forecasts.py` stays the one writer of the forecast database,
  and the trader stays the one that applies. The service mounts nothing but
  the model's weights.
- **Never real money.** Such a command needs the id typed back, and the
  service never sends it. Each Apply's idempotency key is the deployment plus
  the report's hash, so a retry or a restart never queues the same report
  twice. The report travels in the page's JSON form (`as_the_page_sends`), so
  the database, the command and the trader's archive hash it alike.
- **When:**
  - Session days only, from the engine's calendar.
  - A run that does not finish is tried again every 10 minutes from when it
    was due, until 09:15, and only the step that failed is retried: a report
    already made is never made again.
  - A start inside the window (a deploy, a restart) runs at once.
- **A report made that morning stands.** One from the Forecast tab or a
  paste, or the service's own from before a restart, is left alone. An
  evening report does not count, because the morning's carries the pre-market
  move (`overnight_gap_risk`) and the evening's cannot.
- **Its own image:** the Dockerfile's `forecast` target, the app plus torch on
  CPU and chronos-forecasting. The app's own packages are held at their
  versions by a constraints file. The weights download once into the
  `hf_cache` volume. A bare `docker build` is still the deployed app, and a
  test pins it.
- **Tests:**
  - `tools/tests/test_forecast_morning.py` drives the tool through the real
    routers. It covers who gets an Apply (paper and up, not real money, not
    a trader that is down, not a config without an overlay) and the trader
    applying it. It also covers retries that finish only what failed, a
    server refusal that is not asked again, the idempotency key, this
    morning's report standing and an evening's not, and the schedule
    (Thanksgiving and weekends skipped, the 10-minute cadence to 09:15, a
    start inside the window).
  - `test_compose_deployment.py` pins the service's mounts, routes and
    command.

## Feature: a Forecast tab that makes the risk report itself

**The pre-market forecast generator
(github.com/AshitakaLax/pre-market-session-forecast-report-generator) is ported in, and a new
Forecast tab runs it.** Until now the report reached the Live page only by pasting JSON made
elsewhere. The tab fetches the fund's daily history and the overnight inputs, runs Chronos-2, and
shows the report beside what it read. "Open in Live" hands the report to the risk report panel,
where Check and Apply work exactly as for a pasted one, so sending a report to a trader still
happens in one place.

- **The pipeline** (`research/forecast_generator/`) is the generator's, moved onto this
  repository's own pieces:
  - the engine's trading calendar instead of pandas_market_calendars;
  - `research/ml/sources.py`'s HTTP getter instead of yfinance, so no new dependency;
  - `parse_report` as the audit.
- **Every report is rounded so the audit's sums hold.** Probabilities are whole basis points
  summing to 10,000, and quantiles are taken straight from the 10,000 simulated paths. Each run is
  seeded by fund and session, so a rerun reproduces itself. Reports are about 5.5 KB, under
  `MAX_REPORT_BYTES`.
- **What can make a report, and when:**
  - Chronos-2 is optional, like the TFT: `requirements-dl.txt` now carries `chronos-forecasting`.
  - Where it is not installed (the Pi's image) the historical baseline still runs, and is labelled
    as such in the report's `model`.
  - A run inside regular hours, or in the quarter hour after the close, is refused, because the
    parser refuses such a report.
  - A run whose latest daily bar is not the session before the target session is refused, because
    the source has not posted that close yet.
- **The overnight inputs are display only:**
  - the index futures since the 16:00 close;
  - the overnight VIX from 03:15 ET;
  - Cboe's VIX9D/VIX3M/VXN/RVX closes;
  - IV rank;
  - the 04:00-04:05 pre-market window.

  Each is shown with where and when it was read, and none is a model covariate: no history exists
  at the same pre-market clock time.
- **Three departures from the generator:**
  - Chronos-2 forecasts at most 64 sessions directly (`VAI_CHRONOS_DIRECT_HORIZON`).
    chronos-forecasting 2.3 reports a native horizon of 1,024, and the generator's own cap is 64.
  - `^TNX` is read in either Yahoo convention. Yahoo now quotes the yield itself (4.84), so the
    generator's `/ 10` showed 0.48%.
  - Confidence counts only the outside series that loaded: underlying, SPY, index futures, VIX,
    the fund's volatility index, the 10-year yield, the dollar and crude. The generator's
    `len(covariates) / 22` counted calendar and fund-derived columns too, so with every outside
    source down it still scored 0.64 and "mixed", above the mapping's 0.6 abstain line. Coverage
    is now degraded when under half load.
- **`server/forecast_generator.py` writes nothing.**
  - `GET /api/forecast/status` reports what can run here and for which session.
  - `POST /api/forecast/runs` starts one run in the background, one at a time.
  - `GET /api/forecast/runs` returns the last five.
  - "Keep" stores a report through `server/risk_forecasts.py` like Check does.
  - The capability test pins all of this: no ledger, inbox, store or shell, the cross-site guard
    on its POST, and no route taking a path.
- **Tests:**
  - `research/tests/test_forecast_generator.py` runs offline against synthetic bars and a fake
    Chronos-2, and every report it makes passes the audit.
  - `server/tests/test_forecast_generator_api.py` covers the routes.
  - `web/src/lib/forecast.test.ts` covers the tab's helpers.

## Fix: a shutdown cancels the orders still resting, so a session's close no longer halts buys

**paper-ultimate halted new buys after the Nov 23 close ("In-flight state did not settle within
30.0s"), with nothing wrong.** The session ended with limit sells resting at their targets,
unfilled, as targets often are; Friday's (Nov 20) ended with four more still open, cleared only at
Monday's start. Alpaca expired them as DAY orders 35-90 s after the 16:00
close (Nov 23: 21:00:35, 21:01:18, 21:01:29 UTC). The shutdown waited 30 s for its open-order table
to empty, then halted into RECONCILIATION_REQUIRED, which only a manual reset clears.

- **The shutdown cancels what still rests** (`LiveTradingLoop.settle_in_flight`), once, before it
  polls:
  - Alpaca confirms a cancel within a poll.
  - A part that filled first is booked as any fill is.
  - A cancel is not a sale: the lot stays open and the next session offers it again.
  - A refused cancel (Alpaca's 422 for an order it is already ending) never raises; the polls book
    whatever the venue reports.
- **The window is 150 s** (`SHUTDOWN_SETTLE_SECONDS`, passed by `cli.py live`), up from 30 s. That
  is long enough for an expiry the venue will not cancel, and inside the traders' 4-minute
  `stop_grace_period`.
- **Unchanged:** the halt itself. An order that genuinely does not settle still exits into
  RECONCILIATION_REQUIRED, and only a person clears it.
- **Tests:** four in `engine/tests/test_live_trading_loop.py`, the last the incident end to end
  through `RuntimeLifecycle`: a cancel refused and the order expired 90 s later ends STOPPED, with
  buys allowed.

## Research: Forecast Harvest, a whole-share TQQQ book that banks most sessions

**A new TQQQ algorithm, `forecast_harvest`, built for the owner's ask:**
- whole shares;
- mostly daily profits;
- dynamic buying and selling;
- the reward set by the nightly risk report;
- the best way to start $250,000 after TQQQ has fallen 43%.

It is Daily Ultimate with each calm lot split into a day part and a swing part. It makes 0.144% a
session (43.5% CAGR) at a 24.5% drawdown, and banks a profit on 54% of the sessions it is
invested in, against Daily Ultimate's 0.158%, 29.9% and 12%. Details in
docs/research/forecast-harvest.md.

- **The strategy** (`research/strategies/forecast_harvest_sizing.py`, `strategy_id:
  forecast_harvest`):
  - Daily Ultimate's regime, reversal lots and regime exit are unchanged.
  - **Whole shares.** Buys are rounded down to whole shares at their fill price.
  - **The split.** A whole-share fraction of each calm lot sells at the session's level: the
    previous close × (1 + k × the report's p75), at least +0.2% over cost, or at the market from a
    closing minute. The rest sells at the swing target.
  - **The report** may also size the lots.
  - **A seed ladder** for the opening.
  - With every addition off it is Daily Ultimate, blotter for blotter. Nothing new can sell below
    cost.
- **The report reaches it** from a research schedule or, live, from the forecast database
  (`forecast_db`).
- **The sweep** (`tools/probe_forecast_harvest.py`): 432 runs with causal fills, slippage, no
  cash yield and $250,000. Its findings:
  - Whole shares cost nothing at this size.
  - Selling whole lots day by day halves the return.
  - A ¾ day part with a closing sale keeps most of it and takes the drawdown from 29.9% to 24.8%.
- **Fake reports at chosen accuracy, worst to best.** Read the gentle way the configuration does,
  the report moves it by under 0.002% a session from "confidently wrong" (ρ −0.3) to perfect. Read
  boldly, a perfect report would make 0.161% at a 15.4% drawdown. The break-even accuracy is
  about ρ 0.2.
- **The start.** From the four real −43% crossings and three synthetic bears deeper than 2022,
  seeds and ladders raised the median a little and cut the worst outcomes a lot. The chosen start
  is no seed, with reversal lots of 10% × 2 instead of 20% × 4: a year on, 1.60× the start at the
  median and 0.88× at the worst (2022), never below 0.72× in the deeper bears (0.38× with
  20% × 4).
- **The long history** (`tools/probe_crash_entries.py`): a daily 3× Nasdaq-100 from 1985 shows
  18 crossings. Three were followed by a 55–98% fall within a year (2000, 2008, 2022), which is
  what the opening must survive.
- Pinned as `config/forecast_harvest_tqqq.yaml`, with a paper profile
  `config/live_profiles/forecast-harvest-tqqq.yaml` (not promoted).
- **The aggressive profile** (`config/live_profiles/aggressive-forecast-harvest-tqqq.yaml`, pinned
  as `config/forecast_harvest_aggressive_tqqq.yaml`) is the base leaning on the report:
  - the day level at 2.5 × the report's p75;
  - day parts allowed +0.3% to +8%;
  - lots tilted by the report's median;
  - each session's report read from the forecast database (`forecast_from_db`).

  It makes 0.145% a session at a 25.4% drawdown, and its day parts make 25% of the profit against
  the base's ~10%. It loses about 0.003% a session to a wrong report, gains 0.006% with one right
  at ρ 0.5, and reaches 0.161% / 14.4% with a perfect one.
- **paper-ultimate mounts `warehouse/forecasts/` read-only**, so a profile can read the reports. Registered in the backtest
  form (`param_schema.py`, `server/backtest.py`) and the Live page's summary.

## Feature: every risk report kept, and charted against its close

**Every nightly risk report checked on the Live page is now kept in a
database, and the panel charts each forecast beside where the session's
close landed.** Without this, a report was saved only inside a deployment's
control directory, and only once applied. Judging whether the reports are
worth anything needs every one of them and every outcome, apart from any
deployment.

- **The forecast database** (`research/risk_overlay/forecasts.py`): SQLite
  at `warehouse/forecasts/risk_reports.db` (`VAI_FORECAST_DB`). It holds
  each report once by its SHA-256 (the traders' archive id), a receipt each
  time it is added, each finished session's closes, and each report's score.
  A report that fails the audit is not stored. The nightly `backup` service
  now includes it. The browser writes `-22.0` as `-22` when the page sends a
  report, which changes its hash, so the store keeps every report in that
  form: a file's copy, the page's copy and a trader's archived copy are one
  report.
- **Kept on Check.** `server/risk_forecasts.py`, the database's one server
  writer, takes `POST /api/live/risk-forecasts`, and Check sends it before
  the previews: applied or not, the report is kept.
  `GET /api/live/risk-forecasts` serves a symbol's last sessions.
- **Scored every night.** After the deployments, the `tracking` service
  copies in any report a trader archived, records the close of each
  finished session with a report, and scores each report with the existing
  `score_session`. The closes are the warehouse's regular-hours ones, so
  every deployment sees the same numbers. A close is written once and only
  for a finished session: the last bar at 15:45 or later, or a later
  session in the warehouse. `tracking` mounts `./warehouse/forecasts`
  read-write for this; the rest of the warehouse stays read-only.
  `tools/score_risk_reports.py --forecasts` runs the step by hand, and
  `--import` stores report files.
- **The chart** (`ForecastChart`, `lib/forecastChart.ts`): each session's
  90% range, middle 50% and median, with the close marked green inside the
  middle 50%, amber inside the 90% range, and red outside it (a triangle
  pointing the way it missed). A session waiting for its close is dashed.
  Check refreshes it.
- **The two reports so far are stored**: Thursday's for Fri Nov 20 and
  Saturday's for Mon Nov 23 (now `tests/fixtures/risk_reports/
  tqqq_2026-11-23.json`). Friday closed -16.3% (48.99 to 40.99), below its
  90% range of -13.4% to +12.0%.
- `engine/warehouse/bars.load_frame` takes an optional `since`, so the
  nightly step reads days, not TQQQ's decade of minutes.

## Research: the risk overlay measured (Phase 2 of docs/daily_risk_report_plan.md)

**Every stage has now run on the real data, across about 7,700 full-history backtests of the champion
grid, Ultimate and Daily Ultimate. No lever driven by the proxy passes its gate, so every
deployment stays advisory.** The results are in `docs/research/risk-overlay.md`, and the
probe's full report is in `docs/research/risk-overlay-results.md`.

- **The proxy's timing is chance.** No real schedule beats 36 of its 40 time-shifted copies. The
  closest is Daily Ultimate's grid spacing, at 30.
- **The bar for a report.** It must beat the proxy by λ 0.2 to 0.3 on the Ultimate books and 0.5
  on the grid. At λ 0.3 that is a 0.67 rank correlation with the session's move, against the
  proxy's 0.40, and 0.57 with the month's drawdown, against 0.25.
- **Mapping v1 costs the grid a quarter of its return even with a perfect report.** A report
  about the fund's path does not pick out the grid's costly sessions. One that flags fewer days
  still gives up 16% of the return.
- **An alarmist report pays on the Ultimate books** once it is right at ρ 0.5 or better. At the
  proxy's tier frequencies, even a perfect report flags too few sessions for them.
- **The ρ scale overstates a report like the proxy.** The proxy's fields correlate 0.16 to 0.40
  with what followed, yet its schedule loses on every book, worse than random tiers on both
  Ultimate books. So the write-up suggests the LLM's gate use λ\*, not λ > 0, for the owner to
  decide.
- **Fixed: the synthetic bias knob changed nothing.** z + β is lost to a quantile map, which keeps
  only ranks. β now moves each rank's quantile, in the fields and the tiers. The bias runs were
  redone under new names, and the report leaves out the old ones.
- **The probe's report** now tables the error knobs beside plain noise, the advisory operator by
  setting, and the stress paths against the real path, not the first run that finished.


## Feature: the nightly risk report, advisory first (docs/daily_risk_report_plan.md, Phases 0-2)

**The evening's LLM risk report can now be pasted on the Live page, checked,
and applied to any deployment that takes reports. Each trader archives it
for the next session and shows it as that session's suggestion: advisory,
so nothing trades differently.** Every lever is built for enforce mode, and
measured before any deployment enforces one.

What a report reaches:
- **The engine seam.** One parser and audit (`engine/core/risk_report.py`)
  and a bounded overlay (`engine/core/risk_overlay.py`). The overlay can
  only take risk away: a pause, a buy multiplier at most 1, an exposure
  ceiling, a grid step that only widens, catalyst blackouts.
- **The clamp and the step.** `RiskManager` takes an `OverlaySchedule`, and
  its clamp applies the lot cap, then the pause, the blackout, the
  multiplier and the ceiling's min. The grid step and an opt-in target widen
  through `session_step`/`session_target` at every call site, in backtest
  and live alike.
- **Bit-for-bit with no schedule.** With no schedule, an advisory one, or a
  buy the strategy exempts, nothing changes: the regression baseline is
  untouched, and `tests/test_risk_overlay_parity.py` gives the same buys in
  backtest and live under one schedule.
- **The strategies' own day-level levers.** `MarketContext.report_supersedes`
  makes the risk governor and the FOMC and earnings boosts stand down on a
  session an enforced report set. Ultimate's turbulent reversal buys are
  exempt from a pause (`SizingStrategy.risk_overlay_exempt`).
- **The mapping decides, not the LLM.** `research/risk_overlay/mapping.py`
  holds mapping v1: the plan's abstentions, five components, the tier
  thresholds set by frequency (S 0.1002, 0.30075 and 0.4618, frozen on the
  TQQQ proxy over 2011-2018), grid spacing (lever B) and the weekly cap
  (lever G).
  It is pure, versioned and monotone, and tonight's report maps to tier 3
  with the step x1.7-2.4, as the plan pins.

Getting a report in:
- **Two commands, applied by the trader.** `apply_risk_report` and
  `clear_risk_report` need `live.control.risk_reports`. The trader (loop or
  supervisor) parses and maps the report again and writes
  `risk_reports/<session>.json`, under the plan's rules: one session per
  report, and once a session opens a report may tighten it, never loosen it.
  Real money takes one report a session and needs its id typed back.
- **The Live page.** A panel to paste or drop the report, Check it (a
  preview that writes nothing) and Apply it to the deployments ticked. Each
  deployment gets a history card, and the overview card carries the
  trader's line ("in force", "suggested" or "none"). A refused report is an
  attention item; a missing one is not.
- **The config.** `risk.overlay` is frozen and validated up front, and
  enforce mode is refused on real money until a lever passes its paper
  gate. It and the grant are written into a config's `to_dict()` only when
  set, so every existing config keeps its hash. The paper, paper-ultimate
  and production configs take reports in advisory mode; so does the
  Fidelity example.

Scoring it:
- **Every night.** The tracking service scores each forecast: [p05, p95]
  coverage, PIT and pinball loss against a naive normal at VXN's implied
  move (`tools/score_risk_reports.py`). It records whether a suggested pause
  was followed, and runs the as-suggested and no-report shadows.

Phase 2's tools, built and tested, **not yet run on the real data**
(docs/research/risk-overlay.md says why and gives the commands):
- **The proxy.** `research/risk_overlay/proxy.py` and
  `tools/build_proxy_reports.py` build the proxy reports, freeze each
  fund's baselines and calibrate the tiers by frequency.
- **Reports at a chosen accuracy.** `research/risk_overlay/synthetic.py`
  builds them, holding the proxy's tier frequencies at every accuracy.
- **The probe.** `tools/probe_risk_overlay.py` runs every stage on the
  champion grid, Ultimate and Daily Ultimate, and its report reads the
  nulls and the value-of-accuracy curves.

TQQQ's baselines are frozen in `research/risk_overlay/baselines.json`: a
3.56% median expected move, and a -33.1% and -56.2% median 21- and 63-session
ES5. A fund without an entry still abstains. The calibration keeps a tied
score on one side of a threshold. A plain quantile had taken the whole tie
into the higher tier and given 36/37/17/10% where the plan asks 50/25/15/10%.
The measurement so far is in `docs/research/risk-overlay.md`. The proxy's S
ranks the grid's bad sessions only weakly (AUC 0.57) and neither Ultimate
book's.

A result row now carries its risk section (`risk_*`) when one is set, and an
enforced schedule's hash. Runs that differ only in risk no longer collide in
the warehouse, so runs with risk limits hash differently from before. Runs
without risk limits are unchanged.

**Deploy order:** today's code rejects `live.control.risk_reports`. Rebuild
the image before the main checkout's `config/` takes these files, or the
next session start refuses its config. `fidelity_live.yaml` is git-ignored:
add its `risk.overlay` and grant by hand. The Fidelity deployment trades
RSP, so a TQQQ report abstains for it.

## Feature: the phone app shows each account's value and what it has free to trade

**Each account's Home in the Bridge Notifier app now shows what it is worth,
what it can spend, and what share of its value that is; All accounts shows
the same per account and in its real-money and paper totals.** The figures
were already in the ledger the book reads (`load_state`'s cash and
unsettled), so `fidelity_gateway/bridge/book.py` adds them to the book both
listeners send, as `funds`:

- **`value`** is the cash and the open lots at the last price, by
  `DeploymentState.equity`'s rule: with lots open and no price it is unknown
  (`null`), never the cash alone dressed up as the account's worth.
- **`available`** is the cash less sales still settling (T+1 at Fidelity),
  floored at 0: `DeploymentState.buying_power`, the figure the trader itself
  can spend. `cash` and `unsettled` are sent too: the unsettled amount sits
  beside what is available, on Home and on All accounts, and Home says what
  is in open lots.
- **The share free to trade** is `available / value`, worked out in the app
  (`Funds.availableShare`), shown as a bar and a percentage; "<1%" and ">99%"
  rather than a rounded 0% or 100% that is not true.
- **It is the deployment's money, not the brokerage account's.** The card
  says so: at Fidelity the ledger tracks the budget the trader was given,
  and the account may hold more.
- An older listener sends no `funds`; the app shows a dash and says it is
  waiting for the ledger's cash. A ledger that never recorded its cash sends
  `null`.

## Feature: Alpaca accounts in the phone app, yellow beside Fidelity's green

**The Bridge Notifier app watched one Fidelity bridge; it now watches any
number of accounts, Alpaca deployments among them.** An Alpaca trading loop
opens no bridge, so nothing told the phone about it -- yet everything worth
saying was already in the files its trader keeps: `status.json`, the fill
and order journals, the ledger. `fidelity_gateway/bridge/trader_notifier.py`
reads them, read-only, and serves them in the bridge's own protocol and
notification kinds:

- **What it says:** a buy with where its lot sells, a sale with what it made
  after costs (a loss -- only ever a regime exit -- as a warning), an order
  placed, cancelled, expired or rejected, the engine starting, running,
  paused or stopped, a window's summary, and a trader that stops reporting
  (server/live.py's staleness rule), then reports again. Plus the book: open
  lots, the last sales, today's profit, through `book.py` as Fidelity's.
- **One listener, a path per deployment:** port 8767,
  `/notifications/<id>`, the first deployment also at `/notifications`.
  `NotificationServer` gained routes for it. Each hello now names its
  account (`id`, `label`, `broker`, `paper`, `symbol`) -- the Fidelity
  bridge's too -- so the app knows which broker it is looking at.
- **Its own key,** `VAI_NOTIFIER_KEY` (`keygen --notifier`); it refuses
  either of the bridge's, so the two listeners prove nothing to each other.
- **Only what changes after it starts is news.** A restart is a new stream
  with nothing kept, so a phone is never told the same fill twice; a fill
  journaled while it was down is missed, not replayed.
- The compose service `trader-notifier`, behind the `notifier` profile,
  mounts every state and control volume read-only.

**In the app** (`fidelity-bridge-notifier-android/`): a list of accounts on
the Connect page (the old single bridge becomes the first), one connection
each, a chip per account over the pages, and each notification headed
with its account's name. The page shown wears its broker's colour --
**Alpaca yellow, Fidelity green** -- as do its badge and notifications. An
Alpaca account's Home says what its trader reports (trading, buys paused,
waiting for the open, not reporting), where a Fidelity one shows its
readiness chain.

**What to be told about is now each account's own.** One list of kinds for
every bridge stopped making sense once a paper deployment that fills ~220
times a day sat beside a real-money one: switching off its buys silenced
Fidelity's too. Each account keeps its own kinds and a **Mute** switch (no
phone notifications at all, link alerts included; its Activity page and a
requested test still get through). The service reads them as each
notification arrives, so a change needs no reconnect. The old shared list
is copied to every account once, then dropped.

**Reconnecting no longer buries the phone.** An app back from being offline
was replayed everything it missed, and posted each -- a stack of a dozen
for a paper deployment's morning. The hello now says how many replays
follow (`backlog`); the client holds them until the last has come (or, from
a bridge older than that, until something else arrives or a second passes)
and hands them over as one. The app lists every one and shows only the
latest the account would notify about, headed "and N more while away".

**The app locks itself.** It asks for a fingerprint, face or the screen lock
when it opens and after a minute away (`LockGate.kt`, `AppLock.kt`):
Android's BiometricPrompt from Android 10, weak biometrics allowed since
nothing is decrypted with them, the screen lock as the fallback; on 8 and 9
the system's screen-lock check. On by default; a phone with no screen lock
opens as before, and says why. It locks the pages, not the service: the
keys must be usable with nobody there for notifications to keep arriving,
so tying them to the owner's presence (a Keystore key needing
authentication) was decided against.

**The app, easier to live with across several accounts.**
- **End-of-day summary.** paper-ultimate makes about 220 fills a day, and
  muting was all-or-nothing. With "Trades in one end-of-day summary" on, an
  account's info-level trades stop buzzing, and one note sums up the day.
  Warnings still come through, such as a sale below cost or a window that
  needs a look. The app works the note out itself from the book, so the
  protocol gains no kind and both listeners get it.
  - **When:** 16:05 New York once the trader has stopped, or 20:05 if it is
    trading after hours.
  - **Waiting:** while the listener is out of reach, nothing is decided
    before 20:05. A morning start therefore can't mark yesterday done before
    the book arrives, which the emulator test caught.
  - **Away for days:** the phone gets one note for the latest day that
    traded.
- **Profit history.** The book gains `days`, each journal day's totals
  (`book.py`). The trader keeps only 10 sessions of fills, and the ledger
  keeps no sale times, so the app keeps the longer history itself
  (`History.kt`). It replaces its own figures with the listener's for the
  days the listener still has, since those are complete. Home charts it over
  2 weeks to a year.
- **Notifications open where they are about.** Each one gets its own pending
  intent (Android matches pending intents by request code, not by extras),
  so a tap opens:
  - a buy or sale on Lots, a sale on its recent sales;
  - a problem on Activity;
  - readiness on Home.
  
  Each has a Mute 1 h button (`Account.mutedUntil`), and a trade has a Lots
  one. Android groups an app's notifications: tapping the collapsed group
  opens the app as it was, and tapping one notification in the expanded
  group opens its page.
- **All accounts.** A page with every account at once. Real money and paper
  are totalled apart and never summed. With more than one account, the app
  opens on it.
- **Freshness.** "Live", or "Last heard 4 minutes ago" when an account's
  listener is out of reach, on Home and All accounts. It is kept across
  restarts, and the page redraws every 30 seconds.
- **Update check.** The app asks GitHub for the latest release twice a day
  at most, and says once per version that a newer one is out. It downloads
  nothing. A release's tag is the app's version (the dark-mode change below
  builds v1.2.3 as 1.2.3), so the check compares tags. A release with no APK
  attached is not offered, and a `0.1.0-dev` build is never told it is old.
- **Merged with "the app in the dark":** that change was made on the
  single-bridge app. Its features now work per account:
  - a phone offline or away from a listener's network (`AWAY` depends on
    each account's address);
  - the kept Activity list (`Recents.kt`, a file per account, the old one
    becoming the first account's);
  - the readiness line in the ongoing notification.
  
  The broker page colours gained dark versions.

Decided against: putting Alpaca keys on the phone and asking Alpaca
directly. Alpaca's API keys can trade, which would end the app's promise
that it only listens, and Alpaca knows positions, not the lots and targets
the engine trades by.

## Fix: a buy the session's last tick placed no longer halts the trader

On 2026-11-16 the paper trader's last tick placed a buy and the loop
stopped at once, its tick budget spent. Alpaca filled it 3 s later. Two
gaps turned that into a halt nothing could clear:

- **The shutdown never asked the broker.** Off the venue's windows it
  waited on `in_flight_settled`, which reads only the loop's own table, so
  an order in flight could not settle: 30 s, then RECONCILIATION_REQUIRED.
  Every shutdown now waits on `settle_in_flight`, which asks the broker
  about the orders still in flight (every 5 s) and books what they did as
  a tick does. It no longer needs a venue calendar.
- **Startup reconciled share totals only.** `cli.py` passed no local
  orders, so the fill the ledger had kept as in flight read as
  shares nobody booked, and every start halted again; resetting the
  breaker could not help. Startup now passes the orders the store holds
  in flight (`live_trading_loop.in_flight_orders`, Alpaca only: Fidelity's
  snapshot names our client order id only for orders the same process
  placed). A fill the broker confirms on one of them, under our id and
  with a known side (`OrderRecord.side`), explains exactly its own shares
  in the position check (`reconciliation.py`); any other gap still halts.
  Nothing is booked by reconciliation: the loop books the fill from the
  broker at its first poll, before it decides anything.
## Fix: a paper trial counts only its own algorithm, and can pass

Three trials had been started on one paper deployment; only the last one
traded, yet the evaluation counted every fill the deployment made since a
trial was queued, so the first two would have been credited with the
third's 115 buys. And four of the gate's counters were never journaled,
so no trial could pass without the owner's sign-off.

- **A trial's window** (`server/algorithms.py` `_trial_window`): from the
  moment its switch was APPLIED (the command's result -- a next-session
  switch leaves the old algorithm trading until then) to the next
  algorithm change applied after it, by another trial or by hand. The
  evaluation counts bars, orders, fills and incidents in that window only,
  refuses a trial whose switch is still queued or never applied, and
  every candidate carries `trial.window` (pending, running, ended,
  never_ran). An ended trial can be evaluated on its window, tried again
  or removed.
- **The incidents journal** (`engine/trading/control_inbox.py`
  `incidents/`): the trader records a sale the no-loss guard refused to
  book, a fill the ledger could not place, a window audit or startup
  reconciliation where venue and ledger disagree, a decision met again
  whose first submission never confirmed, an ambiguous submission, and
  an aborted loop. The counters are MEASURED only when every session the
  trial traded carries the journal's `watching` row -- a trader from
  before this build leaves them unmeasured, and the trial still fails
  closed on them (`engine/promotion_record.py`).
- **The Live page's journals poll incrementally**: `?since=` on
  `/fills` and `/orders` (`server/live.py`) returns only newer rows, the
  hooks append them, and Trades and Orders show a page at a time (50 and
  25) instead of every row -- a busy paper trial books hundreds of fills
  a session, which the page had downloaded and rendered again every 15 s.

## Feat: the website opens on what matters, and reads on a phone

A review of the site as it runs found it opened on the parameter form,
selected a paper deployment while real money said "Not ready" in a small
pill, showed nothing over time, and was 757 px wide on a 390 px phone.

- **It opens on Live, and the address says where you are** (`#live`,
  `#live/fidelity`, `#backtest`; `web/src/lib/nav.ts`): a reload or a
  bookmark returns there. Backtesting stays the first tab. `runUrl` drops
  the opener's hash so a run still lands on its result.
- **What needs attention is said first** (`lib/attention.ts`): a banner
  on Live with the deployment, what is wrong and the fix; the same thing
  in the browser tab's title, which otherwise says how real money stands;
  and the deployment shown by default is real money that something
  reports for, not the first listed.
- **Performance over time** on Live: realised profit by session and
  running, from the trader's journal, beside the shadow backtest, the
  share of orders that filled and a bridge's minutes not ready where the
  `tracking` service recorded them -- the new read-only
  `GET /api/live/deployments/{id}/tracking` (`server/live.py`), which
  slims that tool's `sessions.jsonl`.
- **The Fidelity sign-in's clock** ("Signed in until 18:52 ET · 3 h left")
  on its card and panel, from the bridge host's `sign_in`.
- **Run history folds repeats**: neighbouring rows of one run with the
  same configuration and figures show once with a count (43 of the first
  50 TQQQ rows repeated another). Columns keep their own gutters.
- **The wide-target warning knows a committed profile**: Daily Ultimate's
  12% is the profile's own, so the warning that was always on is gone.
- **Less to scroll past, less red**: the last five commands with "show
  all", build and process folded away, idle shards folded into a count,
  recent runs on an empty Backtest result page; drawdown is no longer red
  in every row, "Not running" is a neutral state with its start command in
  the tooltip, and durations read "4 h 22 min" rather than "15768s".
- **Light and dark** (`lib/theme.ts`, following the system unless the
  header's button chooses), skeletons while loading, and a layout that
  fits a phone: the tabs scroll on their own row.

The page's default tab changed from the brief's Backtesting to Live; the
end-to-end test that pinned the old default now opens `#backtest`.

## Feature: the Fidelity sign-in, watched and assisted

**Fidelity ends a browser session about 10.5 hours after the sign-in,
whatever the tab does** -- 6 of the 10 sign-ins in the bridge's journal
ended 10.34 to 10.50 hours later, the rest sooner by hand. Last night's
sign-in is therefore gone by the open, which is where the bridge's 18% of
hours "not ready" came from. Two things were built; neither stores a
password.

**The bridge host now knows when the session ends, and says so in time**
(`fidelity_gateway/bridge/signin.py`):

- It follows the sign-in the tab is on and reads it back from its journal
  after a restart. The readiness checklist's Fidelity item says "signed in
  since 08:41 ET; Fidelity ends the session about 19:11 ET", and warns
  (never blocks) when that is before the close.
- A phone is reminded 60, 30 and 10 minutes before a regular open when the
  tab is signed out, has no Fidelity tab, or is on a sign-in that will not
  reach the close; told when a sign-in happens and when it will end; and
  warned 30 minutes before a session ends with the market open. A sign-out
  while a session is open is now critical. All as the existing
  `fidelity_signin` kind, so the app needs no change.
- `tools/track_live.py` counts bridge time not ready over the regular
  session apart from the day the deployment trades, so the target --
  under 1% of regular-session minutes -- can be read off the report.

**The extension can press the sign-in button itself** (extension 0.9.0,
off unless switched on in its settings): at a set time on a weekday, when
the tab is on Fidelity's sign-in page and the browser's password manager
has filled the form in. It reads no password, cannot answer a second
factor, looks at most twice and presses at most once a day, and stops
altogether when a press does not sign in. The engine has no command for it;
it is told the outcome as a `signin` event and tells the phone.

Decided against: a stored password or one-time-code secret on the server,
and anything that disguises the click as a person's. The first puts the
account's credentials beside the trading code; the second is evasion of
Fidelity's own controls.

Not established: whether Chrome releases a saved password to the page
without a person's click (the extension reports "needs a click" when it
does not), and what Fidelity's sign-in page does with a scripted press.
Both need a morning's trial in the real browser. The reminders do not
depend on either.

## Feature: live against backtest, session by session

**Every figure a decision here rests on is a backtest, and nothing compared
one with what a deployment did.** `tools/track_live.py` (the compose
`tracking` service, daily) reads each trader's journals and writes
`output/tracking/`: whether it was watching each session, what it bought
and sold, each filled order's price against its limit beside what the
config's cost model charges, and a shadow backtest of the algorithm in
force over the same days. It keeps its own record, because a trader's
journals hold ten sessions.

Its first run, on the journals to 2026-11-12:

- **Fidelity's bridge was not ready for 18% of the hours it trades**, about
  two and a half hours of every day: Fidelity signs the browser out
  overnight, so the pre-market window passes before anyone signs in.
- **Fills were better than the cost model assumes.** 116 of 119 orders
  filled; the median fill was 0.3 bp inside its limit, where the model
  charges 1.5 bp.
- **The shadow backtest and the live book do not trade alike.** On Fidelity
  the backtest of the same algorithm made 951 buys against 115 live, on a
  capital figure (the config's `backtest.initial_cash`, $5,000) smaller
  than the $26,938 the account bought. Why they differ is not established;
  the report now says when a config's capital is not the account's.
- **paper-ultimate placed no order in eight sessions**, while a backtest of
  the algorithm now in force made 354 buys over them and sold them all at a
  loss on a regime exit. The algorithm was changed during those sessions,
  so only the later ones compare.

The shadow starts from cash on the first tracked session and runs today's
algorithm over all of them, so it is exact only for a trial begun on a
fresh ledger; the report says when the algorithm changed.

## Feature: option-market readings collected daily through the Fidelity bridge, and the event calendars extended

**The owner asked for TQQQ's option chain to be collected through the
extension, and for the two event calendars that had run out to be fixed.**

- **The extension has a `get` command (0.8.0)** for three Trader+
  market-data pages: a fund's volatility statistics, its option
  expirations and its option chain. Each path lists the only query
  parameters it may carry; the engine sets no header and no body, the
  order log is not told, and allowing trading widens nothing.
  `session.get_json` mirrors it (`READ_ONLY_GET_ENDPOINTS`), and a test
  holds the two lists equal. `fetch` is unchanged.
- **The bridge host collects once a trading day**
  (`fidelity_gateway/options_live.py`), `after_close_minutes` after the
  close and only with no trading loop attached, for
  `live.fidelity.bridge.options.symbols` (off while empty; an edit does
  not restart the bridge). Readings are appended to
  `data/external/fidelity_<SYMBOL>_<READING>.csv`. It shares the account
  check's lock, never navigates, retries three times and then leaves the
  day.
- **One thing a capture could not settle:** whether Trader+ writes a day
  below ten as `12/04/2026` or `12/4/2026` in the chain's query. The
  padded form is asked first and the other when it comes back empty; the
  host's journal says which worked.
- **No history exists yet**, so nothing trades on these readings.
- **The FOMC list runs to 2027-12-08 and the earnings list to
  2026-11-03.** Both had ended in July 2026, so event-day and earnings-day
  sizing had been off since. A live loop now also reads
  `data/external/earnings_reaction_days.csv`, which `market-inputs`
  rewrites from EDGAR, for sessions after the list's last; a backtest
  reads the list alone, so its flags are the same on every machine.

## Feature: add any engine pick as a candidate from the Algorithms tab

The tab's new "Add an engine pick" card lists the engine's pick (the cell a
stored run ranked first) of every run, best return over drawdown first, and
filters it by fund, algorithm and run name. Picks that never traded are
hidden by default: a book in cash has no drawdown and tops that rank.
`GET /api/algorithms/picks` serves it; adding goes through the existing
`POST /api/algorithms/candidates`, so the figures still come from the stored
run. Candidate ids are now built in one place for both.

## Research: outside data as a risk governor, and a service that keeps it current

**The owner asked what data would give the trading an advantage, and for it
to be collected automatically.** Measured on the Daily Ultimate reserve
through the minute-bar engine (`docs/research/risk-governor.md`,
`tools/probe_risk_governor.py`, 118 runs).

**Outside series help in one form only: a pause on new buying when four of
five warnings agree.** 0.100% a session at an 18.5% drawdown, against
0.098% at 20.6% without it; from 2022, 0.076% at 15.9% against 0.072% at
20.6%. Used as a veto on the NATR regime, or to override it, the same
warnings cost return. It still does not make 0.1% a session from 2022 on,
and the drawdown it removes is one episode, the current one.

- **`daily_ultimate` has a fourth switch, `caution_min_votes`**, off by
  default (`research/strategies/risk_governor.py`). The calm grid buys
  nothing on a paused session; nothing is liquidated. A warning whose data
  is over a week old casts no vote, so a feed that stops returns the
  strategy to the plain reserve. Pinned in
  `config/daily_ultimate_governed_tqqq.yaml`; not a live profile.
- **A null control backs it.** None of 40 copies of the pause map moved in
  time matches the real one on return over drawdown. The form and
  threshold were still chosen after looking at this history.
- **`tools/refresh_external.py` keeps the outside series current**, as the
  compose `market-inputs` service (20:45 and 07:30 Eastern, no keys). Each
  series is checked before it replaces the stored file, and the external
  lake is rewritten without the catalog's writer
  (`ingest_external_series(dimension=False)`). Until now the series were
  pulled by hand.
- **The registry grew from 136 to 170 series**: the OFR Financial Stress
  Index, CFTC positioning in Nasdaq-100 and S&P 500 futures, SqueezeMetrics
  dealer gamma, implied correlation, MOVE, semiconductors and others.
- **The event calendars have run out, and nothing said so.** The FOMC list
  in `engine/data/fomc_calendar.py` ends 2026-07-29 and the earnings dates
  2026-07-31, so event-day sizing has been off since, through the decisions
  of 2026-09-16 and 2026-10-28. The refresh now fetches the Federal
  Reserve's schedule and reports every meeting the list lacks on each run.
  The list itself is not changed here.
- **Earnings releases come from SEC EDGAR** (each reporter's 8-K under Item
  2.02, one a quarter) when `VAI_SEC_CONTACT` is set; the contact is the
  operator's and is never in the repository. New releases are appended to
  `data/earnings_releases_derived.csv`, which had stopped at 2026-08-04
  with its source, and the reaction sessions the engine's list lacks are
  reported: seven since 2026-07-31.
- **Preflight warns** when a calendar a configured boost reads has run out,
  and shows a governed strategy's reading and any stale warning.
- **On Daily Ultimate the governor measures no gain** (0.159% a session at
  30.1% against 0.158% at 29.9%; its null control is at chance). The owner
  chose that book for the paper trial, so the profile
  `daily-ultimate-governed-tqqq` exists to trial the governor running live,
  and its evidence note says so. paper-ultimate's drawdown throttle costs
  Daily Ultimate a fifth of its return (0.124% a session).
- **The test suite no longer reads `data/external/`**: `conftest.py` points
  `VAI_EXTERNAL_DIR` at flat series of its own.
- **TQQQ's option chain can be read from a Trader+ capture**
  (`fidelity_gateway/options_capture.py`): volatility percentiles, put/call
  ratios, at-the-money IV, skew and near-chain gamma, each appended to a
  series stamped at the capture. No history exists, so nothing trades on
  it; unattended collection would need the bridge's allowlists changed.
  `*.devtools` captures are git-ignored like `*.har`.

## Fix: live trading applies the drawdown throttle

**The live loop dropped `risk.dd_exposure_*`.** It built its risk limits
from `max_concurrent_lots` and `max_total_exposure` alone, so a deployment
traded with no drawdown throttle whatever its config said. `RiskManager`'s
docstring claimed the throttle "runs in BOTH live and backtest", and only
the backtest did. No committed deployment set the throttle, so nothing
traded differently. It surfaced when the Daily Ultimate reserve
(`config/daily_ultimate_reserve_tqqq.yaml`), researched with the throttle,
was readied for a paper trial.

- **The loop builds its risk limits with `config.risk.build()`**, the
  backtest's own builder. A config without the throttle builds the same
  limits as before.
- **The Live page names the ceiling** when it holds back a buy: "at its
  exposure ceiling: open lots may hold 10% of equity at a 23.1% drawdown"
  (`RiskManager.exposure_ceiling`).
- **`paper-ultimate` carries the reserve's throttle** (100% of equity at
  a 5% drawdown, down to 10% at 20%), for that trial. A switch of algorithm
  never changes risk limits, so the throttle has to be the deployment's.
  It holds back buys whatever algorithm the account trades, and Ultimate
  and the champion were researched without it.
- **The reserve is a live profile**, `daily-ultimate-reserve-tqqq`, for
  paper-ultimate to switch to from the Live page. It is not promoted, and a
  test holds it and paper-ultimate's throttle to the pinned config. The
  steps are in `docs/research/daily-ultimate-reserve.md`, under "Paper
  trial".

## Research: the TFT trained for TQQQ and RSP, and measured in buy × sell compositions

**The owner asked for TFT models for both funds, run as composite buys and
sells with the other algorithms.** Four models were trained before
2024-01-01 (each fund, with price alone and with outside series). They were
judged to 2026-11-06 in a 242-cell matrix with causal fills
(`docs/research/tft-composite.md`).

**The TFT adds nothing as a buy sizer, and a little, on RSP only, as a sell.**

- Every TFT buy was set beside a **null**: the same sizer fed the model's
  average forecast. On RSP the TFT and its null are within tenths of a point.
  On TQQQ it only moves exposure up or down. The models learned the spread
  of the next 30 minutes (pinball skill +5–6%) but not its direction (rank
  correlation about 0).
- As a sell, the TFT take-profit beats its own null by 1–4 points on RSP and
  matches the fixed target on TQQQ.
- The best cells need no TFT:
  - TQQQ: `ultimate` × `regime_exit`, 171% at a 20.9% drawdown, against
    buy-and-hold's 118% and 62%;
  - RSP: small grid buys × `rsp_rebalance`, 40% at 6.1%, against 44% and
    19.3%.

  Both use parameters tuned on histories that include the window.

- **`ml_tft` is a buy policy, and `tft_take_profit` a new sell policy**
  (`research/composition/entries.py`, `exit_library.py`). The take-profit
  shares `signal_take_profit`'s mechanics, now in a common `_GateTakeProfit`
  base. It sells lots up at least `min_gain` when the forecast turns to a
  fall, always through the no-loss guard. The sizer gained
  `forecast_moments()` so the two can share it.
- **A forecast cache** (`research/ml/tft_cache.py`,
  `tools/precompute_tft_forecasts.py`). It holds each bar's forecast, made
  once across all cores and keyed by a digest of the exact inputs. A miss
  runs the model, so the cache can make a run faster, never different.
  It was checked bit for bit against the live sizer. One `ml_tft` backtest
  went from more than an hour to about two minutes.
- **The TFT's outside series, from free data** (`research/ml/tft_inputs.py`,
  `tools/build_tft_inputs.py`):
  - `s_news`: the SF Fed's daily news sentiment;
  - `s_macro`: a policy-uncertainty shock, from daily EPU;
  - `s_earnings`: the earnings announcement return of the calendar's 16
    reporters.

  Training configs: `config/ml/tft_rsp.yaml` and `tft_{tqqq,rsp}_inputs.yaml`.
  `config/hf_entry_gated_rsp.yaml` is the live RSP profile's algorithm as a
  single-point base config.
- **New free sources** in `research/ml/sources.py`:
  - `fred_USEPUINDXD`;
  - `frbsf_NEWS_SENTIMENT`, a new `frbsf` provider whose `.xlsx` is read
    with the standard library;
  - daily closes of the 16 reporters.

  The warehouse's external lake, stale since 2026-09-04, was refreshed (136
  series).
- **Nasdaq's calendars** carry the consensus that a true surprise index
  needs, but they refuse non-browser clients. They are not used: this project
  does not disguise its client.

## Research: Daily Ultimate Reserve, the goal at the least drawdown with the most cash

The owner asked for +0.1% of equity a session at the least drawdown, with as much of the account
in cash as possible, and still standing in a bear worse than 2022's.

- **`tools/stress_paths.py`**: four falls worse than 2022's, built from TQQQ's own minute bars,
  plus a start at the 2021 peak. The falls are:
  - `deeper`: 2022 ×1.5, −92%;
  - `grind`: −95%, each bar's range unchanged;
  - `twice`: 2022 back to back, −96.5%;
  - `fast`: the 2020 crash made −83.5%.
- **`tools/probe_daily_reserve.py`** (`docs/research/daily-ultimate-reserve.md`):
  - 864 configurations with compounded lots: cash or reversal lots in turbulence, an exposure
    cap, lot, step, target, the goal pause, and a drawdown throttle or tighter bear filter.
  - The candidates are stressed. The choice is the shallowest *worst* drawdown at the goal, with
    ties going to less exposure. Then the lot is trimmed, robustness is checked one change at a
    time, and the configurations at the goal in both halves are stressed.
  - Every later stage ends on the reserve stage's last session. `probe_daily_ultimate.run_one`
    takes an `end` for that.
- **The choice** (`config/daily_ultimate_reserve_tqqq.yaml`): 0.25% lots of the session's
  equity, a 0.4% step, a +12% target, cash while turbulent, the goal pause and the drawdown
  throttle. It makes 0.101% a session (28.8% CAGR) with an 18.5% drawdown, and no stress path
  makes that deeper. It holds 25% of the account in TQQQ on average. Opened at the 2021 top it
  falls 16.4%, against Daily Ultimate's 57.6%.
- **What it costs:**
  - It makes 0.077% a session from 2022 on.
  - No configuration with an exposure cap reaches the goal (the best at 50% makes 0.085%).
  - The configurations that reach the goal in both halves draw down 34–40%.
  - The walk-forward pick made 0.036% a session out of sample.

## Feat: Daily Ultimate, an algorithm swept for +0.1% of equity a session

The owner asked for an algorithm targeting +0.1% of equity a session, and which fund, buy and
sell reach it.

- **`daily_ultimate`** (`research/strategies/daily_ultimate_sizing.py`): Ultimate with three
  switches, each off by default (all off is `ultimate`, blotter for blotter):
  - `compound_lots`: lots from each session's opening equity;
  - `daily_goal` with `goal_pause_buys` / `goal_lock`: once the session is up the goal, pause
    the calm grid, or sell calm lots already in profit at the market;
  - `eod_harvest_minute`: sell calm lots in profit from that minute to the close.
- Both take-profits are profit-target sales, so the no-loss guard checks them. The regime exit is
  still the only loss path.
- As composable halves: the `daily_ultimate` buy, the `daily_ultimate_exit` sell (Ultimate's exit
  plus the take-profits, regime defaults matching the buy) and `daily_harvest` (the take-profits
  for any buyer). The composed pair is pinned identical to the strategy.
- **The sweep** (`tools/probe_daily_ultimate.py`, 734 configurations, causal fills, dynamic
  slippage, no cash yield; `docs/research/daily-ultimate.md`):
  - Only TQQQ reaches the goal inside a 30% drawdown.
  - The choice is Ultimate's buy and regime exit with 0.8% lots and a 12% target, the daily
    switches off: 0.160% a session (49.6% CAGR, 29.9% max DD) against buy-and-hold's 0.128%
    (37.8%, 81.7%).
  - From 2022: 0.099% a session against 0.033%. It was second of 300 when chosen on 2017–2021
    alone.
  - Compounding doubles the drawdown for the same return, and every daily take-profit costs
    return per session. Pinned as `config/daily_ultimate_tqqq.yaml` and
    `STRATEGY_DEFAULTS["daily_ultimate"]`.
- **Why the first selection rule was replaced:** the shallowest drawdown at the goal picked a cell
  that made 0.046% a session out of sample (184th of 300). The highest return within a 30%
  drawdown held its rank.

## Feat: `ml_tft`, a Temporal Fusion Transformer sizer, trained by `cli.py train`

**The owner asked for a deep-learning sizer.** The ledger's verdict on the TFT
(RK301, RK413) is unchanged -- no evidence it beats the LightGBM baseline --
and it is built so that question can now be answered with a backtest.

- **Covariates** (`research/ml/tft_features.py`): target `log_close`; observed
  (encoder) R<sub>t-1</sub>, R<sub>t-2</sub>, macro surprise, earnings and news
  sentiment; known future (decoder) the FOMC decision day and the session clock
  (minutes since the open and to the close). Outside series are CSVs read
  point-in-time (strictly after their stamp; a date-only row from the next day);
  a missing one is 0.0 in training and trading alike. One definition for both:
  the live ring's rows equal the training frame's, bit for bit.
- **Training** (`cli.py train` with `kind: tft`, `research/ml/tft_training.py`,
  `config/ml/tft_tqqq.yaml`): pytorch-forecasting's `TimeSeriesDataSet` with
  those groups, fixed encoder and horizon lengths, `EncoderNormalizer`, and
  `QuantileLoss` at 10/50/90; trained before `validation_start`, validated
  after it. The report gives quantile coverage, pinball loss against a naive
  forecast and the realised return by confidence quintile; the trainer writes
  `backtest.yaml` (from `validation_start`) and `baseline.yaml`.
- **The sizer** (`ml_tft`, `research/ml/tft_sizing.py`): quantiles to mu
  (Swanson's 30-40-30) and sigma ((q90 - q10) / 2 z<sub>0.9</sub>; a normal
  least-squares fit for other levels), a precision-weighted confidence
  clip(kelly_scale mu / sigma^2, 0, 1), an exponential decay in drawdown depth
  and in sessions underwater, all on `_BaselineScaledStrategy`'s cap and
  inverse scaling, so a buy never exceeds `max_trade_pct` of equity. It never
  sells or moves a target. Each bar is an O(1) write into a pre-allocated ring of
  exactly the encoder length; a forecast (about 30 ms) runs only on a trigger,
  at most once per `refresh_bars`. It refuses in-sample bars and a run without
  the series the model was trained on.
- **The artifact** (`research/ml/tft_model.py`): a Lightning checkpoint and the
  dataset parameters, both pickles, SHA-256-checked against the manifest before
  they are opened. torch is imported only here and in training, lazily;
  `requirements-dl.txt` is separate (pytorch-forecasting 1.8 caps pandas below
  3.1).
- Tested with a stub forecaster everywhere, and against a real TFT where
  pytorch-forecasting is installed (train, load, the single-window forecast
  equal to the dataset path, a tampered checkpoint refused). Unmeasured on real
  bars.

## Feat: `ml_meta_label`, the meta-label model, and `cli.py train` to train and run it

**The learned-sizing line had no model that could be trained, backtested and
traded the same way.** The reachability models (V13) trained once to a fixed
cutoff, so a backtest over the training years was partly in-sample, and none
covered TQQQ. Of the learned methods the ledger researched, gradient-boosted
trees used as a meta-labeller fit the owner's rules and the evidence best
(RK291, RK317, RK294; `docs/ml_plan.md`, "Phase ML-3"). The grid's own trigger
picks the buys; the model only skips or shrinks them.

- **Training** (`cli.py train --config config/ml/meta_label_tqqq.yaml`,
  `research/ml/meta_training.py`): every buy the base config's
  `hf_local_reference` trigger would place is labelled by its triple barrier
  (the lot's target touched within `max_hold_days`, before an optional stop),
  weighted by average uniqueness, and learned by an expanding-window
  walk-forward: one LightGBM model per `refit_days`, each fitted only on labels
  resolved before its period (purged, with an embargo), early-stopped and
  isotonic-calibrated on its own held-out tail. The report gives pooled
  out-of-sample AUC, Brier skill against the base rate, hit rate by quintile
  and a shuffled-label control.
- **The artifact** (`research/ml/meta_model.py`): a manifest and one text
  booster per segment, hashed and checked on load. Each bar is answered by the
  segment whose period it falls in, so a full-history backtest is out of sample
  wherever the model speaks; before the first segment the strategy is
  `hf_local_reference` exactly. Live, the newest segment answers. `train` also
  writes `backtest.yaml` and `baseline.yaml`, and `--compare` runs both on the
  out-of-sample window.
- **The strategy** (`ml_meta_label`, `research/ml/meta_label_sizing.py`): the
  champion grid unchanged, each buy multiplied by 0 below `skip_below`, then
  `size_floor` to 1 up to `full_size_at`. It never grows a buy, moves a target
  or sells; it refuses a model trained for another lookback, bar size or grid
  step. The features (`research/ml/meta_features.py`) are one class used by both
  the dataset builder and the strategy, causal under both fill models, and
  pinned equal through the real controller.
- Unmeasured on real bars: train it on the warehouse's TQQQ and compare before
  trading it.
- README: the portfolio-book bullet no longer splits the strategy list.
- `requirements-warehouse.txt` names `pytz`: DuckDB needs it for timestamps with a
  time zone, and it used to come only through alpaca-py, which dropped it in 0.45.0,
  so every fresh install failed the warehouse tests.
- `tools/tests/test_compose_deployment.py` allows the `fidelity-bridge`'s read-only
  mount of its trader's ledger (#44 added it for the book the phone shows) and
  still refuses a writable one or another trader's.

## Feat: the Notifier app in the dark, and easier to live with

The app's dark mode was broken rather than missing: the night theme switched
the system's widgets to dark while every colour stayed light, so typed text
was white on a white card and a blue title bar appeared. And several things
got in the way every day. All in `fidelity-bridge-notifier-android/`.

- **Dark mode.** `res/values-night/colors.xml` gives every named colour a
  dark counterpart, and the night theme has no action bar. A fill (the top
  card, a status mark, a filled button) now has its own colours
  (`*_fill`, `on_fill`) apart from the status colours used as text, so
  each can be right on either ground; every pair is at least 4.5:1 in the
  dark. Inputs and checkboxes name their colours instead of taking the
  theme's.
- **It opens on Home**, not the settings page, once the bridge is set; a
  tapped notification opens the Activity page.
- **The Activity page survives a restart.** The bridge replays only what the
  app has not seen, so the list was empty whenever Android restarted the
  app. The last 200 are kept in the app's private storage (`History.kt`),
  out of backups and device transfers.
- **Away from home is not "Bridge out of reach".** `LinkAlarm` no longer
  alarms while the phone has no network, or is on mobile data alone with a
  bridge at a home-network address (`BridgeAddress.isLocalNetwork`); back on
  a network that can reach it, the bridge has its allowance again.
- **Stale figures say so** ("Not live: as the bridge last said at …"), the
  top card retries when tapped, and Send test says when it cannot.
- **The key**: a Paste button, and the whole `.env` line is accepted
  (`ApiKeys.clean`). Pasted whole it used to pass for a key, every character
  of it being in the key's alphabet, and then be refused by the bridge.
- **Connect page**: buttons to the notification and battery settings when
  either would stop alerts; the kinds grouped as the Activity page filters
  them, with the sign-in kind's label saying it carries the reminders too;
  "Stop watching" is a switch that shows what is so.
- **Smaller**: the phone's 12- or 24-hour clock; a ripple on everything
  tappable; status marks named for a screen reader; turning the phone keeps
  what was typed and the chosen filter; the ongoing notification says
  whether the bridge is ready to trade; a release's tag is the app's version
  (`BRIDGE_NOTIFIER_VERSION`), shown on the Connect page.

Built and linted in a container (no new lint findings); not yet seen on a
phone.

## Feat: the Notifier app's four pages, and the book they show

The Android app was one long screen of settings and status. It now opens on a
**Connect** page (address, key, a three-step connection check, what to be told
about) and then has **Home** (readiness, today's profit, the session), **Lots**
(open lots with their targets, or the last 20 sales) and **Activity** (the last
200 notifications, filtered).

- **The book** (`fidelity_gateway/bridge/book.py`): the bridge host reads the
  open lots from the trader's ledger and the sales from its fill journal, both
  read-only, and puts them in the status apps hear (`book`, every 30 s when it
  changed): open lots, the last 20 sales, today's realised profit and counts,
  the open lots' unrealised figure. Compose mounts the trader's state into
  `fidelity-bridge` read-only for it.
- An older app ignores the new status part; an older bridge leaves the Lots
  page saying so.

## Feat: a buy's notice and the Trades card say where the lot sells

A bought lot's notification said how much and at what price, not where it
would sell.

- **The engine** puts the order's profit target on its `placed` event, and
  `cli.py live` tells the bridge (`buyTargets` in the engine status, the last 20
  buys). The bridge's "Bought" and "Buy partly filled" notices then end with
  "Sells at $X" (average fill price x (1 + target), the lot's registered target)
  and carry `targetSellPrice` in their data, for the extension and the Android
  app. A buy the engine never mentioned (placed by hand) is announced as before.
- **The fill journal** records `target_price` with each buy, and the Live page's
  Trades card has a "Sells at" column (older fills: price x (1 + target)).
- A strategy that later retargets the lot is not reflected in the notice, which
  is the target at purchase.

## Feat: catalog_exposure, the research catalog's long-or-cash signals as one live-capable strategy, and brute force on every fund

**The research catalog's whole-position timing signals could not be
backtested.** The `rk*` library strategies (`library_sizing.py`) and
`hf_signal_gated` use a signal as a gate on the grid. Many catalog entries
are instead a daily fraction of equity to hold, which no registered
strategy executed.

- **`catalog_exposure`** (`research/strategies/catalog_exposure_sizing.py`):
  - 24 single-fund long-or-cash signals run on Ultimate-RSP's daily
    exposure book, one per run, picked by `catalog_signal` (a dropdown in
    the run form), with `catalog_params` ("name=value;...") overriding its
    defaults. The names differ from the library's `signal`/`signal_params`
    because the run form's choices are keyed by parameter name.
    - From the catalog: TSMOM, multi-horizon momentum, Supertrend, MACD,
      Awesome, PSAR, Heikin-Ashi, SMA, Kalman, l1 and spectral trend, KAMA,
      cycle-blended momentum, Bayesian drift, robust momentum, ARFIMA, and
      the POT, wavelet and early-warning risk budgets.
    - Ledger entries as exposure timing: state-filtered momentum (RK10),
      52-week-high nearness (RK14), the Guppy EMA ribbon (RK64), a Hawkes
      jump-intensity stress gauge (RK314) and a random-forest classifier
      (RK290).
  - The two model-fitting signals refit once per calendar bucket, on the
    sessions before it, keyed by dates rather than a count of calls, so a
    live cold start rebuilds the model a backtest through the same dates
    holds. A test pins that.
  - The target for a session comes from the sessions before it. Tests pin
    causality for every signal, that the windowed signals equal the
    catalog's full-history call, and that the engine trades it exactly like
    `ultimate_rsp` handed the same map.
  - Exits are signal exits, like the book it reuses (`SIGNAL_EXIT_STRATEGIES`).
    The catalog's scipy and scikit-learn imports stay out of the live
    loop's import path (pinned).
  - Left out: the HMM trend (a refit per session costs hours per
    configuration), and the entries needing future-labelled training or a
    second instrument.
- **`tools/sweep_brute_force.py`** covers every warehouse fund (the eight
  added scaled from RSP's grid by their median daily move) and has a
  `catalog_exposure` series: one sub-space per signal, risk budgets scaled
  per fund.
- **The road to live:** it builds from a live config (refused without
  `execution.allow_signal_exit`, and outside the regular session), replays
  its own history on a cold start, and so can go candidate -> paper trial
  -> live profile through the Algorithms tab. Tests pin all three.
- **hf_entry_gated is untouched**, like the traded strategies main keeps
  apart from the library.
- **Unmeasured:** none of these has been swept yet.

## Feat: every fitting research-code algorithm, selectable for backtests

**78 of the 82 research-code entries that fit the owner's rules are now
selectable algorithms; four wait on engine work.** Nothing that already
trades changed: the new strategy ids share one new class, and the champion,
`hf_entry_gated`, `hf_signal_gated` and the Ultimate family are untouched.

- **50 single-symbol strategy ids**, one per algorithm, named
  `rk<ledger number>_<signal>` (`rk44_supertrend`, `rk102_hmm`,
  `rk134_kelly`, ...). They cover the 37 new algorithms here and the 13
  earlier `hf_signal_gated` gates.
  - **Built on the champion grid.** Each is `LibrarySizing`
    (`research/strategies/library_sizing.py`): the grid plus ONE component from
    `research/strategies/signal_library.py`.
  - **Three kinds of component:**
    - a gate pauses buys;
    - a sizer scales lots;
    - a level component only lowers the buy level.
  - **Committed defaults.** Each id carries its algorithm as the default
    `signal` (seeded, and sent by a plain Run; it is not locked, because the
    form does not send locked fields). The algorithm's parameters stay
    tunable through `signal_params` ("k=v,k=v").
  - **Signals that read a file.** Seven need a daily CSV path in
    `signal_params`: leader closes, breadth, sentiment, events. Without one
    the strategy still builds, so the form can show it, but the run stops on
    its first bar naming the file. It never quietly does nothing.
  - **Safe defaults.** With `signal="off"` the class is `hf_entry_gated`
    exactly (pinned under both fill models). No component sells.
  - **What the components are:**
    - regime models: HMM, hierarchical HMM, Hurst/variance-ratio,
      TDA landscapes and Rips scores, a self-exciting jump intensity;
    - trend filters: Supertrend, MA crossover, multi-timeframe,
      trend scanning;
    - intraday rules: opening range, EMA pullback, VWAP, overnight, VPIN;
    - learned models: random forests (one with sequential bootstrap) and
      RL exposure policies (PPO, TD3, SAC, the EMV agent);
    - sizers: ATR, Kelly, GARCH, EVT, conformal and conformal stacking;
    - market-making bids: inventory skew and Avellaneda-Stoikov;
    - external series: lead-lag and transfer entropy (with a leader
      series), breadth, sentiment, causal impact.
- **41 more portfolio-book allocators**
  (`research/strategies/allocator_library.py`; `python -m
  tools.portfolio_book --list`):
  - optimisers: min-CVaR, distributionally robust CVaR, minimum variance,
    Black-Litterman, maximum diversification, tail-risk parity, WDRO,
    vine copula;
  - learned rankers: LambdaRank, a domain-adversarial forecaster, ARD
    factors;
  - turnover rule: top-K dropout;
  - scenario generators: diffusion, GMMN, TimeGAN and factor diffusion,
    each feeding min-CVaR;
  - price-based factors: 12-1 and residual momentum, factor momentum,
    industry reversal, inflation rotation;
  - fundamental and event factors: 16 stock factors and 5 event and
    deal books.

  Data the warehouse lacks (fundamentals, events, deals, NAVs, CPI) comes
  in as CSVs with `--data name=file.csv`, read point-in-time. The book now
  passes its current weights to an allocator that asks for them.
- **Deferred to [`engine/roadmap.md`](engine/roadmap.md):**
  - RK306 and RK322 need Level 1/Level 2 quotes from Fidelity;
  - RK363 and RK366 are execution schedules.

  The roadmap's data-feed item now lists every file these read.

None of the 78 has been run on real market data.

## Feat: the partly implemented ranked-list algorithms, completed

**26 of the 30 "partial" entries of the ranked list (docs/algorithm_ledger.md
§8C) now run as described; four wait on engine work.** Nothing that already
trades changed: the new gates live on a new strategy id, and every existing
class, default and live profile is untouched.

- **Thirteen single-symbol signals are tradeable** as entry gates on
  `hf_signal_gated` (`research/strategies/signal_gated_sizing.py`, gates in
  `signal_gates.py`).
  - Daily-bar trend filters: 52-week high (RK14), ADX (RK55), moving-average
    ribbon (RK64), KAMA (RK112).
  - Intraday: opening gap (RK79), anchored VWAP (RK208).
  - Reversion permissions: z-score (RK147), Bollinger (RK161),
    Hurst-adaptive bands (RK297).
  - Regime: VIX term structure (RK168).
  - Flow: price/volume anomalies (RK243), volume-clock imbalance (RK253).
  - Learned: a triple-barrier classifier, refitted walk-forward (RK294).

  It is a subclass of `hf_entry_gated` and not new options on it, because
  `hf_entry_gated` is traded (`config/live_profiles/hf-entry-gated-rsp.yaml`).
  Every gate is off by default; with all of them off the strategy is
  `hf_entry_gated` exactly (pinned under both fill models). A gate only
  pauses buys, so no configuration can realise a loss. A bar never decides
  itself: each gate holds a bar back until the next one arrives, as
  `entry_gates.py` does. None has been measured.
- **Thirteen portfolio allocators run as backtest books**
  (`research/strategies/allocators.py`, `portfolio_book.py`,
  `tools/portfolio_book.py`):
  - momentum: cross-sectional and sector (RK7, RK19), state-filtered (RK10);
  - weighting rules: low volatility (RK18), dividend yield (RK52), equal
    risk contribution (RK61), equal weight (RK117), inverse volatility
    (RK129);
  - conformal: conformal risk parity (RK99), conformal allocation (RK132);
  - forecast-driven: alpha stacking (RK144);
  - reversal and contagion: residual reversal (RK215), the Betti-0
    contagion guard (RK269).

  The book trades on closes before each session. It sends every sale
  through `no_loss_guard.validate_sell`, so a rebalance that would realise
  a loss is skipped (or, with `--allow-loss`, made a signal exit). They
  cannot trade live: a deployment trades one symbol.
- **[`engine/roadmap.md`](engine/roadmap.md)** records what live trading of
  the rest needs:
  - a multi-asset live book;
  - adaptive execution (RK244, RK250);
  - Level 1 quotes and Level 2 depth sourced from Fidelity (RK252, RK276);
  - daily data feeds for the VIX term structure and dividends.

## Fix: a lot under one whole share no longer aborts a Fidelity loop

**A small lot crashed the live loop on a whole-share venue.** Fidelity orders
are whole shares, and a strategy sizing lots below one share's price made
`submit_buy` raise. The loop aborted -- after the duplicate-order guard had
already claimed the decision, so a buy that was never sent was recorded as
submitted.

- Brokers that size in whole shares say so (`whole_shares = True` on
  `FidelityBroker`, and so on the placing broker).
- `LiveTradingLoop._maybe_buy` settles it **before** the claim: a lot under
  one share buys exactly one share, if that share passes the same risk clamp
  and fits the settled cash; otherwise the bar buys nothing and the status
  says why (`_whole_share_refusal`).
- A lot rounded up is larger than the one researched; a strategy whose lots
  are far below a share trades a coarser, larger grid on such a venue.

## Feat: algorithm management, and a switch that leaves the old lots selling

**A finished backtest could not become a live profile from the app.** The page
showed YAML to copy and commit by hand, nothing wrote the promotion file real
money needs, and a switch silently put every open lot under the new algorithm.

- **The Algorithms tab** (`server/algorithms.py`, `web/src/components/algorithms/`):
  - *Add as candidate* on a backtest result keeps one cell of a stored run
    (`output/algorithms/<id>/candidate.json`); its figures are read from the
    run, never sent by the browser.
  - A **paper trial** switches a paper deployment trading that fund to it,
    through the Live page's own switch command, and counts from then.
    *Evaluate* judges it by `engine/promotion.py`'s criteria from the trader's
    journals (`engine/promotion_record.py`). The incident counters (accounting
    discrepancies, duplicate orders, no-loss violations, unhandled exceptions)
    are **not journaled anywhere yet**, so they are listed as unmeasured and a
    paper trial cannot pass until the trader records them. Nothing is guessed
    as zero.
  - **Owner sign-off** promotes without a trial: a reason and the id typed
    back, written `manual: true`, shown as such on the Live page.
  - **Publish** writes `config/live_profiles/<id>.yaml` and
    `promotions/<id>.json`, checks the loader accepts it as promoted (and
    removes both if not), and leaves them uncommitted for review. Only that
    folder is mounted read-write into `web`; `config/` stays read-only.
  - Real money is unchanged: a promoted profile, the typed deployment id, one
    switch a day.
- **A switch says what becomes of the lots held** (`live_lots`: `keep`,
  `exit_at_cost`, or `wait` for a switch made when flat):
  - *Keep* (the default): they become the **legacy book**
    (`ledger_lot_owners`, a table of its own so no migration touches
    `ledger_lots`). They exit at the targets they were bought at; the new
    algorithm neither sees, retargets nor liquidates them; its grid starts from
    the price at the switch. A revert gives them back.
  - *Exit at cost*: the same, with each target moved to 0.05 %, the smallest
    gain that clears cost. The no-loss guard is unchanged; a lot below cost waits.
  - Applied once per switch (`live.transition` holds its `changedAt`).
  - Not done: two strategy objects in one loop, a price-based dry run (lots
    above and below cost), and a loss-realising liquidation of the legacy book.
- **Fixed:** a profile whose `evidence.promotion` was not a path (the word
  `PASSING`, or a mapping written inline) raised `TypeError` from the Live
  page's profile list. It now names no promotion, and a malformed profile file
  is skipped with a warning instead of hiding every profile.

## Feat: trading windows, an engine ready before its broker, and limit orders proven filled

**Fidelity takes limit orders from 07:00 ET (05:00 Mountain) and after the
close until 20:00 ET; the engine traded 09:30-16:00.** The 08:30 ET releases
and the evenings were out of reach. And the engine could not say it was
ready before Fidelity was: the supervisor launched the loop only once the
bridge was ready, and the loop replayed its history after connecting.

- **A venue's windows, and the ones a deployment trades**
  (`engine/core/venue_sessions.py`, `live.sessions`):
  - Fidelity: `pre_market` 07:00-09:28, `regular`, `after_hours` to close
    + 4 h. Alpaca: 04:00 to the open, then four hours after the close.
  - The day's real close comes from Alpaca's calendar
    (`engine/trading/session_clock.py`); the holiday rules otherwise.
  - A config without `live.sessions` keeps its old clock and its hash: the
    new settings are written out only when set.
- **The engine is ready before the broker is asked anything**
  (`runtime_lifecycle.py`: `WARM_UP`, `ENGINE_READY`; `cli.py _EngineFirst`):
  - The supervisor starts it `live.engine_lead_minutes` (30) before the
    first window: 06:30 ET for the pre-market (`_main_sessions`).
  - It builds the strategy and replays history from Alpaca, says
    *Engine ready* on the Live page, then waits for the bridge's verdict in
    its own process: watching the market (the strategy misses no bar),
    answering the page, until Fidelity is ready or the day ends. A pause or
    resume sent meanwhile is read back (`CircuitBreaker.reload`).
  - The bridge host checks the account 30 and 10 minutes before the first
    *window*, not the regular open.
- **Every order is a limit and is watched** (`live_trading_loop.py`, on a
  deployment with `live.sessions`):
  - Orders only inside a traded window, and not in its last
    `live.orders.session_close_margin_seconds`; a regular-session strategy
    (`ultimate_rsp`) still sees and trades the regular session alone.
  - Priced by what each is for (`engine/execution/limit_pricing.py`): a grid
    buy at its trigger (skipped while the spread is wide), a rebalance or an
    exit through the quote, capped.
  - A buy resting `live.orders.ttl_seconds` outside the regular session is
    cancelled; every order of a window is cancelled before it ends, and is
    done only when the venue reports it gone. A resting buy holds back its
    cash. `FidelityPlacingBroker.cancel_order` cancels by decision id.
  - Each order's life goes to an orders journal (placed, filled, cancelled
    and why, expired), shown as **Orders today** on the Live page.
  - Each window is audited when it ends: its orders all gone at the venue
    and the venue's position equal to the ledger's, or new buys halt naming
    what disagrees. The summary goes on the status and to the Notifier app
    (a new `window` kind).
  - A bar seen twice is not a new bar; a bar over two minutes old is
    recorded, not traded on; T+1 settles on the Eastern date (after 19:00 ET
    in winter a bar's UTC date is already tomorrow's).
  - With Fidelity unreachable mid-window the bar still reaches the
    strategy, closer to the backtest, which sees every bar.
- **Fidelity's quote as a second data source** (`fidelity_gateway/quotes.py`,
  `engine/trading/market_feed.py`, `live.secondary_feed`, off by default):
  its bid and ask price limit orders, its last trade cross-checks Alpaca, and
  outside the regular session it stands in for a minute Alpaca's free feed
  has no bar for. Every quote read is journaled.
- **Not guessed, so not on yet**
  (`docs/research/fidelity-extended-hours.md`):
  - Fidelity's pre-market and after-hours ticket fields
    (`EXTENDED_TICKET_FIELDS`): until captured, the engine places nothing in
    those windows and says why.
  - The quote's time fields: until captured, no quote is used. There are two
    (`TIME_FIELDS` for the bid and ask, `LAST_TIME_FIELDS` for the last
    trade), because a pre-market capture of Trader+'s quote showed a fresh
    bid and ask beside a "last" that was still yesterday's close.
  - A pre-market capture answered the rest: an order there expires at 09:28 ET
    and never carries into the regular session, and Fidelity names its window
    as `marketSessionCode`. That field is what the ticket most likely
    carries, but no Preview request has been captured yet.
- **How often Alpaca's free feed has a bar** outside the regular session
  (`tools/probe_feed_coverage.py`): almost never. Over ten sessions RSP had
  none in the pre-market, and SPY and TQQQ had one in under 5% of minutes.
  On SIP, RSP itself trades in only about 15% of pre-market minutes.
- **Alpaca deployments with `extended_hours: true`** now get an
  extended-hours broker from `cli.py live` (limit orders outside the regular
  session); `from_mode` was never told. The `paper` champion service's config
  sets it.

## Fix: two browsers no longer swap the connection, a lost rebalance is retried, and an unreadable account is a wait

**On 10-26 Fidelity bought nothing at its rebalance.** Two browsers had the
extension, and the bridge let each new connection replace the old one.
Each dropped browser reconnected a second later, so they swapped about once
a second, and the extension's popup showed the engine starting and
stopping. With one browser left, the rebalance's preview at 10:31 ET still
went unanswered. `ultimate_rsp` decides once a session, so nothing was
bought until the next day.

The bridge was then redeployed mid-session. The tab's address still read
"signed in", so the trader started at once, but the tab could no longer
fetch, probably because Fidelity's session had expired. The startup read of
the account failed five times, and each failure was treated as a book that
disagrees with the account. That left a reconciliation halt in the ledger,
and nothing on the Live page could clear it for a Fidelity deployment.
- **The extension connected keeps the connection**
  (`fidelity_gateway/bridge/server.py`):
  - Another from the same address still replaces it: that is a browser
    restart.
  - One from another address is turned away while the first answers. It is
    closed, not denied, so the extension keeps retrying with its backoff.
  - It may take over from one that has been silent for a minute, or
    connected for 30 s with no signed-in Fidelity tab. That way the browser
    that can trade wins whichever connected first, and two that cannot
    trade swap at most every 30 s.
  - Readiness warns on the extension, naming the refused address (with no
    effect on whether it reads ready).
  - A replacement from another address no longer inherits the old one's
    Fidelity tab.
- **A decision the broker could not take is decided again**
  (`engine/trading/live_trading_loop.py`, `ultimate_rsp_sizing.py`):
  - If a `BrokerUnavailableError` comes after the bar reached
    `record_tick`, the loop calls the strategy's optional
    `decision_not_sent()`. Nothing was sent: an order that may have been
    sent is still `AmbiguousSubmissionError`, which halts.
  - `ultimate_rsp` (and `ultimate_ursp`) then rebalances on the next bar,
    from the book as it is then.
  - A backtest never calls it, so researched results are unchanged.
- **An account that cannot be read at startup is a wait, not a halt**
  (`engine/trading/runtime_lifecycle.py`):
  - A `BrokerUnavailableError` from the startup snapshot now ends in
    `RECOVERY_REQUIRED`, which is retryable: exit 3, and the supervisor
    tries again every minute. It no longer trips the reconciliation halt.
  - A snapshot that fails any other way, or a book that disagrees with the
    account, still halts.
- **The account is read before trading** (`fidelity_gateway/bridge/host.py`,
  `readiness.py`):
  - This applies while a session is open or within 30 minutes of it, with
    no trader attached.
  - A connection counts as ready only once a read-only account check has
    passed through it. The check runs as soon as the extension connects,
    and every 2 minutes while it fails, so fixing the tab is enough.
  - Checks are matched to the connection they ran through, not by time.
  - The bridge host tests now run on a fixed Sunday clock. Two of them had
    failed during market hours on the wall clock.
- **Fidelity configs can grant Resume buys**: `live.control.resume_buys` is
  added to `fidelity_live.yaml.example`. Without it, a Fidelity halt could
  be cleared only by hand.

## Fix: CI on main, red on five tests no pull request caused

**`cli.py test` failed on `main` itself, on both Python versions.**
- **duckdb 2.0 removed `.pl()` from `con.execute(...)`'s result.** CI
  installs 2.0.0 because `requirements-warehouse.txt` sets only a floor.
  This broke every helper in `engine/warehouse/queries.py`, not just the
  test that noticed (nothing tested the helpers; only
  `tools/build_warehouse.py` calls them). They now use
  `con.sql(SQL, params=...).pl()`, which returns the same polars frame on
  1.x and on 2.0. `.df()` on `execute` still exists in 2.0, so `bars.py`,
  the read path a simulation uses, was never affected.
- **`almgren_chriss`'s first holding was 999.9999999999999 on some
  runners.** It divided numpy's vectorised `sinh` by `math.sinh`, and the
  two can differ by one ulp, depending on the CPU's SIMD path. It now
  divides by the vector's own first element, so `x[0]` is exactly `shares`
  on every CPU. The test still compares exactly.
- **Three server tests read bar files from `data/`, which is gitignored.**
  So CI had none, and the routes answered 404. The tests now serve
  `tests/fixtures/regression_ohlcv.csv`, through `server.live._BAR_ROOT` and
  `server.backtest`'s `available_tickers`/`load_frame`, as the file's later
  tests already did. Its rows are a day apart, so the downsample test
  serves them a minute apart and checks each bucket's open, high, low and
  close against the rows it rolled up.

## The bridge sends notifications to a phone

**Nothing told you when the engine bought, sold or stopped, or that the
connection would not be ready for the open,** unless you were at the
computer: the Live page, the extension's popup and the logs all live there.
- **The bridge host now tells apps what it sees, as it happens.**
  `fidelity_gateway/bridge/notifications.py` turns each event into a
  notification of one kind:
  - a fill (`buy`, `sell`), from the extension's order reports, and a
    rejected, refused or unknown order (`order_problem`);
  - a trader's engine changing state (`engine`), a second trader refused or
    a session ending without saying it stopped (`session`);
  - not ready to trade, and the one thing to fix; not ready 15 minutes
    before an open; ready again (`readiness`);
  - a Fidelity sign-out (`fidelity_signin`), a failed account check
    (`account_check`), the extension coming and going (`connected`,
    `disconnected`), its "Allow trading" switch (`trading_switch`), a
    refused connection (`refused`), the bridge's own port (`bridge`).

  `live.fidelity.bridge.notifications.events` chooses which are sent.
  Accepted, cancelled and expired orders (`order_update`) are off by default.
- **From the always-on `fidelity-bridge` service, not the session.** A
  session's bridge now attaches to the host and lives only as long as the
  session, so the host owns the apps' hub and listener: a phone stays
  connected overnight, a bridge the host restarts with new settings keeps
  the apps' stream, and an edit to the notifications alone restarts only
  their listener. One that cannot start (no key, a taken port) is reported
  and retried; a phone never stops the bridge.
- **On a listener of its own.** Its own port (8766), address lists and key,
  `FIDELITY_BRIDGE_NOTIFY_KEY` (`keygen --notify`); the extension's key is
  refused there. Read-only: an app can ask for a test notification and
  nothing else.
- **The same protocol design as the extension's.** `fidelity-bridge-notify/v1`
  uses HMAC proofs both ways, so the key never crosses the wire. Every frame
  after the handshake is sealed, so on a plain `ws://` LAN nobody can forge
  a "Sold" notification.
- **An app that was away catches up.** Notifications are numbered within a
  stream that is new each host run, and the last 200 are kept. A
  reconnecting app is sent exactly what it missed, and is shown the host's
  readiness checklist, what is attached, the last account check and the
  next open.
- **Only news.**
  - An engine's state when it changes, never the host's standby status.
  - The trading switch when it flips; a sign-out once, not again at every
    reconnect; a refusal once per address and reason per 10 minutes.
  - Not ready only after a minute, and not again for a cause its own kind
    already said.
  - An order the extension's resent log mentions, which this bridge never
    heard of, is history unless it changed after the host started.
- **`fidelity-bridge-notifier-android/`** is the app: Kotlin, minSdk 26,
  kept as if it were its own repository. Its `core/` (the protocol, and the
  client on OkHttp) is a separate Gradle build that tests without the
  Android SDK. Its `PROTOCOL.md` is the spec. Its protocol vectors, and the
  list of kinds, are reproduced by
  `fidelity_gateway/tests/test_bridge_notify_protocol.py`.
- **A published release carries the APK.** `.github/workflows/android.yml`
  builds the app on a pull request that touches it, and attaches the APK
  to each published release. The APK is signed with the owner's key, from
  the repository's secrets. A phone installs an update only when it is
  signed with the same key, and a CI runner's debug key is new every
  build. So without the secrets the release gets the debug APK with a
  warning, rather than nothing. The upload runs in a job of its own, the
  only one that can write to the repository, and it runs no build code.

## The Fidelity connection stays up, says whether it is ready, and explains its disconnects

**Fidelity traded nothing on 10-22 or 10-23, and neither cause reached the
Live page.** On 10-22 the extension never connected; on 10-23 a bridge and a
trading loop started by hand held port 8765 all day and the container's
trader failed 65 times on "Address already in use". Both days the page said
"between sessions": the trader's status read "see the engine's log", and
five fast failures spent the supervisor's restart cap before a 15-minute
wait. The bridge lived inside each session's `cli.py live`, so nothing
listened between sessions, every failed start dropped the extension, and
anything else that wanted the port fought the trader for it.
- **The bridge is a service of its own** (`fidelity_gateway/bridge/host.py`,
  compose `fidelity-bridge`), up for the deployment's life. The extension
  connects once and stays connected; recreating the trader does not drop it.
  Each session's loop attaches over a Unix socket only the two Fidelity
  services mount (`bridge/attach.py`; `open_bridge()` attaches whenever
  `VAI_BRIDGE_SOCKET` is set) and is handed what the extension already said
  -- its headers, tab, switches and order log -- so it connects in seconds.
  Errors keep their meaning across the link: an order is ambiguous exactly
  when it was before. One process attaches at a time, and a second is told
  which holds it.
- **Ready, or the one thing to fix** (`bridge/readiness.py`): listening; the
  extension connected and heard from in the last minute; its version; the
  Fidelity tab signed in (new: from its `tab` events); "Allow trading" on;
  the last account check. The supervisor starts a Fidelity session only once
  it is ready ("Waiting for Fidelity", with why). `check_connection` from
  the page, and the bridge by itself 30 and 10 minutes before each open,
  reads the account through the extension, read-only.
- **Every failure says why.** `RuntimeLifecycle` keeps the stage and reason
  a start stopped with, and the trader's status carries it. A start that
  could not reach the broker for a reason that clears by itself (a
  `BrokerUnavailableError`: no extension, signed out, the port taken) exits
  3, and the supervisor retries it every minute instead of counting a crash.
  The bridge names a taken port, an address it turned away and a key that
  did not match (`last_refused`), and how each connection ended.
- **The bridge journals its connection** (`bridge/events/`, 14 days):
  connects, disconnects with their close codes, refusals, sign-ins and
  sign-outs, the trading switch, attaches, verdicts, checks.
- **The Live page's Fidelity section** is built on it: one verdict ("Ready
  for Mon 09:30 ET", "Not ready: Fidelity tab"), the chain Bridge ->
  Extension -> Fidelity tab -> Allow trading -> Trader -> Account check with
  the first broken link's fix, what is running, Check connection, and a
  48-hour timeline that says how long each disconnect lasted.
- **An algorithm is described by what it does**
  (`live_algorithm.algorithm_summary`), on the page and in the extension:
  `ultimate_rsp` as a regime-timed book rebalanced at minute 60, not "target
  1000%" -- a target set out of reach on purpose.
- **The extension (0.7.0)** shows "Standing by: ready / not ready" with the
  next open, the deployment and the algorithm's summary; logs Fidelity's
  overnight sign-out without a toast while standing by, and toasts "Not
  ready for the open" instead when an open is near. 0.6.0 still works.

## The warehouse is kept current daily, and three index funds join it

**Its bars had stopped on 2026-10-08**, nine sessions behind, and two of
the funds it listed (URSP, XBI) had none. Adding bars was a manual fetch to
CSV, then an ingest that APPENDs.
- **That path had already left a step in six funds.** Their bars to
  August were adjusted for the dividends paid before that download, and an
  increment fetched in October was adjusted for September's too. Asked for
  again, Alpaca's 2016 bars differed from the stored ones by 0.07% (SOXL)
  to 1.4% (SQQQ). A backtest saw a fake drop of that size where the two
  met.
- **`tools/refresh_warehouse.py`** asks Alpaca for each fund's oldest
  stored session again. If it moved, a dividend or split has happened, and
  the whole history is downloaded again rather than appended to. Otherwise
  it adds the new sessions and re-checks the last three, which picks up the
  tape's late volume corrections (seen on 0.3% of a session's bars). A
  re-download that lacks any stored session is refused. URSP_SIM gains
  URSP's new daily bars drawn on that day's RSP minutes, and is rebuilt as
  `simulate_ursp.py` builds it if URSP's adjusted prices moved.
- **It writes the bar lake directly** (`engine/warehouse/lake.py`), never
  the catalog the server records sweeps in. Each year is one file, swapped
  in with renameat2's RENAME_EXCHANGE, and a whole fund in one exchange of
  its directory, so a backtest never reads half of an update.
- **The compose `market-data` service** runs it at start and daily at
  20:30 Eastern, after the extended session and SIP's 15-minute delay; a
  failed run is retried hourly. It shares the traders' Alpaca key, so it
  asks at most about once a second, a month of one fund at a time.

**SPY, IWM and EEM** (S&P 500, Russell 2000, MSCI Emerging Markets: index
funds trading since 1993, 2000 and 2003) are tracked with pre- and
after-market bars, from 2016, where Alpaca's minutes begin.
- **A regular-session strategy now backtests on the regular session.**
  The Ultimate family declares `regular_session_only`, and the live loop
  already refused it extended hours; a backtest fed it every bar of SQQQ.
  `strategy_registry.session_bars` gives it the regular session's alone, in
  the server and in `cli.py backtest`.
- **The brute-force campaign covers them** (`tools/sweep_brute_force.py
  --fund SPY IWM EEM`): every strategy that is not bound to an RSP model,
  with each fund's own minutes per session for the grid strategies, which
  trade every bar.
- **Its runs go to the shards.** The tool queued every run `local_only`,
  so a connected `cli.py shard` sat idle; that is now `--local-only`, asked
  for. A shard runs its own checkout's engine, so it must be on the
  server's commit for its results to be this code's.

## Ultimate-RSP can trade live

**`ultimate_rsp` was backtest-only.** It seeds its votes from session
history (`warm_up`). The live loop starts a fresh process every session and
could not rebuild that, so `live_algorithm.check_live_support` refused it.
- **It now answers `live_history_sessions()`:** every vote's history plus
  150 sessions for PLUS_DM's and ADOSC's seeds to settle, replayed through
  `record_tick` like the Ultimate's regime. A PLUS_DM value exists from
  session p - 1 and an ADOSC from slow - 1, and a vote then needs `lb` of
  them. The replay hands it no equity, so no replayed bar rebalances.
- **It is regular-session-only**, as the Ultimate is.
- **`ultimate_ursp` inherits it**, and counts its bear window when that is
  the longer history.
- **On the live feed:** from a cold start on IEX minute bars, its target
  matched the SIP backtest's on 65% of sessions over 2025-07..2026-10,
  with a mean difference of 0.025 of equity and 123 rebalances against 117.

## Fix: the RSP regime sweeps, and a run with failed configurations

**Both RSP `ml_regime_rsp` sweeps of the 2026-10 campaign failed at 100%.**
- **The thresholds:** `tools/sweep_brute_force.py` took them at the
  model's own quantiles and rounded to the nearest 4 places. This model's
  scores sit on three exact levels; its latch enters at `score >= enter`
  and leaves at `score <= exit`.
  - Rounded up, the p99 entry (0.247875 to 0.2479) sat above every score,
    and MLRegimeScaledSizing refused it. That was half of each sweep, 1,296
    configurations.
  - The p90 entry (0.238054 to 0.2381) sat above its own level, so it
    latched only at the top one.
  - The URSP_SIM sweep completed, but with the same skew.
  - Entry levels now round down and the exit rounds up, so each threshold
    fires at the level it was taken from.
- **The crash:** the refused rows' metrics are all NaN, and `fund_metrics`
  called `int()` on one, failing both runs after every configuration had
  finished. A failed configuration is now left out of the report's cells
  and logged, and a missing count reads as zero.

## Fix: a Fidelity trader's status reaches the Live page

**A Fidelity loop never reported to the Live page.** Its status named the
account twice -- the Alpaca key's tag, which `LoopControl` always wrote, and
the Fidelity account's, from `cli.py`'s `_fidelity_status` -- so every
write raised a `TypeError`, caught as "Operator control failed this tick;
trading continues". The page kept the supervisor's "starting" and, 30
minutes into a session, called a loop that was trading "not running". The
supervisor's own reports carried the Alpaca key's tag, the same one the
paper trader sharing that key reports, so the page took the two for one
account and would refuse to enable either beside the other.

**One function now decides the tag,** `operator_control.account_tag`: a
Fidelity deployment's is "fidelity-" and a hash of its account, any other's
the Alpaca key's. The loop and the supervisor (from the config it already
loads) both report it. `tests/test_cli_live_fidelity.py` now runs a
Fidelity loop with a control directory -- the way the supervisor runs it,
and the path no test had taken.

## Live page: what a deployment trades and is doing, and a Fidelity section

**The Ultimate paper trader looked broken for two sessions, and nothing on
the page could say why.** Its NATR regime turned turbulent on 2026-10-19
(TQQQ fell 19% from Oct 6 to Oct 16), so by design it made no grid buys --
but that reading lived only in the trader's log. The page also misled in
smaller ways:
- **The deployment cards showed the config file's algorithm,** not the one
  trading, so a switch from the page was invisible on them.
- **The Deployment card's build and process were the web server's,** not the
  trader's, and inside the image (no `.git`) the commit read "--" anyway.
- **The "live" chart drew warehouse bars**, which lag a running deployment
  by days (TQQQ's ended Oct 8), and its RSI came from a bar file.
- **No trades were shown:** the ledger keeps lots but never what a sale
  fetched, and the activity log route had no reader.

**The trader now says what it is doing** (`engine/trading/live_trading_loop.py`,
through its status file):
- **Every tick:** the price its next buy triggers at -- the strategy's own
  `_grid_trigger_level`, the one definition the buy uses -- or what blocks
  one (a pause, a strategy buying at no price, no buying power, the lot
  cap), with the strategy's `diagnostics()`. Ultimate's now carry its
  regime: since when, the NATR against its median at the last close, and
  the first session it may change (`IncrementalNatrRegime.describe`).
- **While an override trades,** the config file's algorithm runs beside it
  as a shadow -- the same bars, trading nothing -- and reports what
  switching back would do now. Reverting to Ultimate during a turbulent
  spell would market-sell every lot it did not buy as a reversal lot (its
  exit stays active for the whole spell); the page says so before the
  revert is sent.
- **Its journals,** in its control directory: the minute bars it traded on
  (the last sessions of its replayed history included) and every fill it
  booked, each sale with what it fetched against what its lot cost.
- **Its build:** a fingerprint of the code it loaded and, when the image was
  built with `VAI_BUILD_COMMIT`, the commit (`engine/core/build_info.py`).
  `/api/health` reports the same fingerprint, so the page can tell whether
  the trader and the web server run the same code.

**The page** (`web/src/components/live/`): an overview of the fund, its
price, the book and today's trades, with the "doing now" line; one
Algorithm card (a readable name, the grid in words, every parameter against
the config file's, the profit-target check); the chart from the trader's own
bars with its fills and the next-buy price; a trades list; the ledger's
activity; and the trader's own build on the Deployment card.

**Alpaca and Fidelity are separate sections.** A Fidelity deployment's card
and panel show the browser extension's side of the bridge
(`BridgeServer.connection_report`): connected or not and since when, when it
was last heard from, its version against the expected ones, "Allow trading"
and previews, the account's display name and the per-buy cap. Its status is
tagged with a hash of the Fidelity account, not the Alpaca key it reads
prices with, so it no longer looks like a second loop on a paper trader's
account. A deployment can be registered before its config exists
(`broker:` in `config/deployments.yaml`); the page then says how to set it
up.

**The Fidelity engine is a compose service now,** `fidelity` (profile
`fidelity`, started only by name), so the page sees it like the paper
traders: its own ledger and control volumes (`state_fidelity`,
`control_fidelity`; the backup service archives the ledger), on the host's
network so the bridge listens on this server and checks the browser's real
address. Its config is read from the host and kept out of the image
(`.dockerignore`), since it names the account. Setup: docs/DEPLOY.md,
"Fidelity".

**Started before its config exists, the service waits for it**
(`tools/docker_session_loop.sh`). The first start, before anyone had
written `config/fidelity_live.yaml`, failed a session with a traceback
every 15 minutes, which looked like a container restarting over and over.
The loop now:
- says once what it is waiting for, and starts as soon as the file
  appears;
- after a session fails, tries again as soon as the config changes, so
  fixing a mistake in a new config is not followed by a quarter-hour
  wait.

## Live deployment control

**The Live page's emergency halt did not work, in two ways.**
- **In the compose deployment it failed outright.** `server/control.py`
  opened the ledger writable, but `web` mounts the ledgers read-only.
- **Where the write did succeed, a running loop ignored it.** The loop reads
  the halt once, at startup, so it kept buying while the page said
  "halted".

There was also no way to clear a halt from the page, to stop or start a
deployment, or to change an Alpaca deployment's algorithm. Every live route
took a file path from the browser; the halt would open any writable file
as a SQLite ledger.

**Commands now go to the trading process, and it applies them.**
- The server queues a command as a file in the deployment's control volume
  (`engine/trading/control_inbox.py`).
- The trader applies it (`engine/trading/operator_control.py`) through the
  circuit breaker, algorithm and loop it trades with:
  - while trading, the loop applies it between ticks, so a pause lands
    before the next buy decision;
  - between sessions, the supervisor applies it within 15 s, under the
    ledger's own lock.
- Every command is answered (applied, rejected with the reason, superseded,
  expired, cancelled), and the directory is the audit trail. The trader
  stays the only writer of its ledger.

**What the page offers:**
- **Every deployment, by id** (`config/deployments.yaml`), with the state
  its trader reports. A report that stops arriving reads "Not running".
- **Buying:** pause and resume. Resuming can re-base the drawdown, so a
  drawdown halt does not trip again on the next tick.
- **Trading on or off:** wind down (pause buys, stop once flat), disable,
  enable.
- **The algorithm:** switch, revert to the config file's, and re-warm. A
  switch goes through the extension's validation, override file and
  rebuild, which `AlgorithmControl` now offers to every broker with one
  grant per channel. It takes effect at the next tick, at the next session,
  or once the book is flat. A dry-run check shows what it would do to the
  open lots.
- **A fresh paper ledger:** the old one is archived, not deleted. Only while
  disabled, on paper, with the Alpaca account flat.
- **Profiles:** committed algorithms in `config/live_profiles/`. A backtest
  result can propose one ("Copy as live profile"); `config/` stays
  read-only to the server, so a commit decides.

**Safety:**
- **The config decides what the page may do.** Each deployment's
  `live.control` grants it, and pausing is always allowed.
- **Real money is narrower.** It takes only profiles with a passing paper
  promotion, switches at most once a day, needs the id typed back for
  everything but a pause, and never resets its ledger.
- **One account, one loop.** Two deployments reporting the same account tag
  (a one-way hash of the key id) cannot both be enabled from the page.
- **No liquidation command.** There is none, and the capability tests hold
  the control module to queueing only.
- **No login, by the operator's choice.** A cross-site guard refuses
  requests from other sites' pages, and every command records who sent it
  and from where.

**Fixed while there:**
- The target warning now compares against the deployment's own config.
  Ultimate's 30% calm-lot target is intended.
- `/bars` and `/indicators` no longer take a directory from the browser.

## The Warehouse tab

**A tab for what the warehouse holds and the state of the machine filling
it.** Until now the only way to see it was ad-hoc SQL through
`docker exec`. The tab has five parts:
- **Funds:** bars, span, sessions, duplicates and size, and how far behind
  each fund is.
- **Results:** the sweeps and simulations recorded, the activity per hour,
  and the best found per fund and strategy.
- **Storage:** catalogs, lakes, the reference tables and free disk.
- **Server:** load, CPU temperatures against the CPU's own limits, and
  memory. It also shows thermal throttling since boot, but only outside a
  container: Docker hides those counters, while the temperatures stay
  visible.
- **Queue and backups:** the work left in the queue and its ETA, the
  shards, and the newest backup.

The server side is two GET routes (`server/warehouse_status.py`), held
read-only by `test_server_capability.py`.

**"Up to date" needed a trading calendar**, and the project had none. The
supervisor asks Alpaca, and the web server holds no keys.
`engine/core/trading_calendar.py` encodes the NYSE holidays, each moved the
way the exchange moves it, plus the one-off closures since 2001. It counts
exactly the 2,707 sessions RSP holds from 2016-01-04 to 2026-10-08. Early
closes are not modelled. "Bars to add" is the sessions missing times each
fund's own median bars per session over its last 20. A flat 390 would be
wrong twice over: SQQQ keeps extended hours (~940 a session), and some
minutes of thin funds never print. A last session fetched before it closed
counts as missing its afternoon.

**The bar scan is cached until an ingest.** One pass over 9.7M bars takes
3.3 s while a sweep has every core. Its answer can only change when the
lake's files do, so it is recomputed only then. Results and storage refresh
every 30 s. Every read goes through `bars.py`'s read-only open under the
writer lock, with 4 DuckDB threads.

**Fixed while there:**
- A server sweep recorded the request's default symbol as its
  `backtest.symbol`, so every RSP sweep claimed to be TQQQ. It now records
  the fund. Older rows still resolve through `server_run.ticker`.
- A read-only open that found a writer holding the lock warned that the
  warehouse "has views with absolute paths". It now waits the lock out
  quietly, as the open after it already did.
- `web` mounts the backup directory read-only, for the backups tile.

## One-order exits, brute-force sweeps into the warehouse, and qlib

**A signal exit is one order.** Ultimate's regime exit sent an order per lot,
at most `max_sells_per_tick` a minute, so a calm book of thousands of lots
took an hour to leave where the backtest sells it on one bar. It now sends
one limit order for every condemned lot. The limit sits `live.exit_limit_buffer`
(0.5%) through the bar's price, because a limit at the last trade often rests
a tick above the bid. The fill is allocated back to the lots oldest first,
each through the no-loss guard. An exit still resting on a later bar is
cancelled (`AlpacaBroker.cancel_order`), and what is left is offered again at
the new price. The order and its lots survive a restart.

**Every configuration a server run finishes is in the warehouse.** Server
runs kept their configurations only in Run History. They now also land in
`sim_results.duckdb`, one sweep per run and fund (`server-<run id>-<fund>`),
with the best configuration's trade log. The server also reads bars from the
same files, and DuckDB refuses a second connection in another mode, so a
sink held open for a sweep would have failed every bar read. Instead,
`engine/warehouse/result_writer.py` writes in batches of up to 500 rows or
2 minutes, never holding the warehouse open, under a reader/writer lock.
Other processes' reads wait out a write instead of answering "no data".
`VAI_RECORD_WAREHOUSE=0` turns recording off, and the test suite does: a
first run wrote 33 test rows into the real warehouse (removed).

**`local_only` runs** are never claimed by a remote shard.

**Sweeps keep every worker busy.** `run_sweep`'s parallel path ran batches
of `n_jobs` and waited for each batch's slowest member before starting the
next. Measured on a 64-thread sweep, those tails left 35% of the machine
idle. It is a rolling window now: a finished combination's slot is refilled
at once.

**`tools/sweep_brute_force.py`** queues every strategy that can trade a fund
as local-only server runs. It generalises `tools/sweep_rsp_all.py`, keeping
its spaces over each strategy's committed defaults. `URSP_SIM`, the
ten-year URSP history (`tools/simulate_ursp.py`: simulated before the fund's
2025-08-27 launch, the fund after), is ingested and listed in the UI. The
first campaign covers RSP and URSP_SIM: 110 runs, 138,564 configurations.

**Deployment.** `.env` and `.env.ultimate` held the same Alpaca key, so the
champion's `paper` service is behind a `champion` profile and `paper-ultimate`
is the default trader. Backups go to `/workspace/backups`, a separate disk
(`$VAI_BACKUP_DIR`, the same default for `cli.py backup`).

**qlib, and the ML strategies on both funds.** qlib lives in a `research`
image target (`docker compose run --rm research ...`), because pyqlib
publishes nothing for the workstation's Python 3.14. The image is pyqlib
0.9.7, plus CPU torch, which qlib's concept-drift modules import without
declaring. With it, `tools/train_qlib_regime.py --use-qlib` trained two
regime models:
- RSP: held-out AUC 0.580, against 0.516 for the same data unweighted.
- URSP_SIM: AUC 0.622.

`tools/train_ml_model.py` trained RSP's reachability model (AUC 0.607).
The drift weighting compresses a regime model's output to a few levels.
So `ml_regime_rsp`'s committed thresholds now come from its new model, and
`ml_regime_ursp`, a placeholder with no model before, runs on URSP_SIM. The
sweep reads each model's own quantiles for its thresholds. All three joined
the brute-force campaign.

## Ultimate goes to paper, and one compose file runs everything

**The live loop gives a strategy the history its state spans.** The
market-hours supervisor starts a process per session, so every strategy
began each morning cold. The champion's 10-session volatility and volume
windows were empty: it measured the open's volatility against the open
alone and never sized it down, at the moment the backtest sizes down
hardest. Ultimate's regime carried no flag for ~250 sessions, so it never
bought. Even seeded, Ultimate started each session with no mode, so the
flip to turbulent (its regime exit's only trigger) was never seen and the
calm book would have ridden every downturn; its reversal signal had no
previous close either. `LiveTradingLoop` now replays
`live_history_sessions()` sessions of regular-hours minute bars through
`record_tick` before the first tick (`engine/trading/live_history.py`:
the loop's own feed, adjusted like the warehouse, today's session so far
included), with a neutral portfolio so nothing is taken from equity.
Then `resume(open_lots)` rebuilds what no bar carries: Ultimate re-tags
its reversal lots by their target. A strategy that wants history and
gets none is refused. Against Alpaca: 400 sessions, 145,206 bars, fetched
in 13 s and replayed in 3 s.

**Ultimate's regime exit finishes live.** It fired for one bar. A backtest
sells every condemned lot on that bar, but live sends at most
`max_sells_per_tick` orders a tick, and a limit at the market can go
unfilled, so a book larger than 25 lots was never fully exited. Calm lots
left after the exit are now offered on every later bar of the spell from
`liquidate_minute`. Backtests are unchanged: the full-history Ultimate run
is identical in all 61 result columns.

**A live deployment must be the researched strategy.**
`live_algorithm.build_strategy`, at start-up and in the extension's
algorithm editor, refuses:
- an `ultimate*` strategy without `execution.allow_signal_exit`. It must
  be set in the deployment file, never switched on by the code, so the
  second key of the two-key gate stays a reviewed decision;
- a `regular_session_only` strategy with `extended_hours`;
- a `live.profit_target` equal to `reversal_target`;
- `ultimate_rsp`/`ultimate_ursp`, which have no live history support yet.

`SIGNAL_EXIT_STRATEGIES` moved to the registry, so the server and the live
path share it. Preflight reports these rules and fetches the start-up
history. `config/ultimate_paper.yaml` is the paper deployment.

**One compose file.** `docker-compose.yml` replaces itself and
`docker-compose.pi.yml`:
- `web`: the UI, the API and the backtest engine, published on loopback;
- `paper`: the Pi's loop;
- `backup`: daily, into `./backups`;
- behind profiles: Ultimate in paper, real money, and one-off tools.

Each trading service has its own env file and named volume. `docker stop`
now reaches the trading loop as a graceful stop: the shell at PID 1
forwarded nothing, so the loop was killed mid-tick when the grace period
ran out. `tools/install_services.sh` and `tools/sync_to_pi.sh` are gone,
and `docs/DEPLOY.md` replaces `docs/DEPLOY_RASPBERRY_PI.md`.

**The Docker build context is an allowlist.** The denylist had let three
Fidelity `.har` captures (authenticated brokerage traffic), `server.log`,
the warehouse and agent directories into every image through `COPY . .`.

**The warehouse's views read relative paths**, resolved through DuckDB's
`file_search_path` on every connection. The host and the engine container
share one catalog without rewriting it, and an older warehouse's absolute
views are rewritten once.

## The move from Windows to Linux, and a shorter root

The repository moved to a Linux workstation. What broke, and the fixes:

- **The warehouse read as empty.** Its DuckDB views store an absolute
  `read_parquet` path (`C:/workspace/...`), and `bars.load_frame` turns a
  failed query into "no data" by design, so every backtest, the server and
  nine tests saw no bars, with no error. The views are relative now (see
  above), and `load_frame` logs the failure it absorbs.
- **Windows-only service scripts** (`.cmd`/`.ps1` scheduled tasks) are
  replaced by the compose deployment (above): credentials stay in `.env`,
  and the supervisor reads the market calendar.
- **Hard-coded Windows paths** in the chain scripts, two probes and the
  Fidelity launch hints now use repo-relative paths and Linux commands. The
  chain scripts also called `run_hf_sweep.py`/`analyze_annual.py` at their
  pre-`research/` locations; they run as modules now.
- **CI ran a fraction of the suite.** `pytest tests/` predates the split of
  the suite into each directory's `tests/`, so it covered only the root
  part. CI runs `cli.py test` with every dependency set.
- **Tests that were wrong, not code:** the Pi deployment tests still
  expected the Streamlit `dashboard` service removed in 3e7857d; the run
  resume test compared a warehouse-backed server run against a CSV that
  had since fallen behind the warehouse; the shard-link test's fake asked
  to stop once where the real server asks on every sync, a race that
  Windows' coarse timers hid.
- **Optuna is capped below 5.** Its default TPE sampler converges
  differently (the decomposition test plateaus at 50%), and every recorded
  Bayesian sweep was produced on 4.x.

Root documents were consolidated: the finished web-UI plan and ledger and
the old quick start moved to `docs/history/`; `Run_Instructions` (whose
code blocks the tests execute) and `ml_plan.md` moved to `docs/`; the
sweep-running guide and the simulation record moved from the README to
`docs/sweeps.md`; the chain scripts moved to `tools/experiments/`. Every
`AGENTS.md` is now a symlink to the guide beside it, so agent tools read
one maintained text instead of a September snapshot. The README was
rewritten around a feature list and Linux setup, and corrected where it
had drifted (it still said four strategies existed, denied the registry,
and said there was no CI).

## `ultimate_ursp` and a simulated URSP history

URSP (ProShares Ultra S&P 500 Equal Weight, 2x daily) has traded only since
2025-08-27, so `tools/simulate_ursp.py` builds its history from RSP (2003
on). Each session is 2x RSP's total return, less financing on the borrowed
1x (fed funds plus a spread calibrated so the simulated return over the
real fund's first 278 sessions equals its actual return: 2.09%/yr) and the
0.95% fee. Intraday prices follow the same daily-reset rule. The series is
spliced with the real fund, and minute bars are drawn from same-day RSP
minutes where the warehouse has them. Two bad RSP prints (the 2010 Flash
Crash low, a 2007 stray high) are clipped first; doubled, the Flash Crash
print made the fund's price negative.

`research/strategies/ultimate_ursp_sizing.UltimateUrspSizing`, registered as
`ultimate_ursp` (design and evidence in `docs/research/ultimate-ursp.md`),
is Ultimate-RSP's daily exposure book times a GRADED bear gate. Exposure
scales from full at a 25% drawdown from the 250-session high to none at
55%. The book rebalances only when the target is more than 20% of equity
away, because URSP is thin. On the simulated 2004-2026 URSP: 11.7% CAGR at
a 28% max drawdown, against buy-and-hold URSP's 11.2% at 88.5% (2008: -16%
against -72%).

**Why the gate, and why graded.** Ultimate-RSP's record (2017-2026) holds
no prolonged bear market. On the longer simulated history its votes stayed
in through much of 2008, and the 2x fund fell 66%. A single drawdown
threshold fixed that but was a spike (0.15-0.49 across neighbouring
settings, because 2008 is one event). A linear ramp is a ridge (0.30-0.41
across 30 settings). The deflated Sharpe is not significant (0.42); the
proven gain is the drawdown.

## `ultimate_rsp`: a timing book for RSP, not a grid

`research/strategies/ultimate_rsp_sizing.UltimateRspSizing` (design,
component review and evidence in `docs/research/ultimate-rsp.md`) is
registered as `ultimate_rsp`, with `config/ultimate_rsp.yaml`. It is built
from scratch for RSP, not derived from the Ultimate algorithm, because
every grid this project measured on RSP lost to holding it, and every
regime-gated grid realised its losses at the flips and then could not
re-enter.

It holds a daily target fraction of equity in RSP: the share of PLUS_DM
and Chaikin ADOSC votes (each below its own trailing median, averaged
over their parameters) that say "in". The target is decided at the close
and reached an hour into the next session. Research-lab result,
2017-2026: 11.2% CAGR at an 11.9% max drawdown, against buy-and-hold's
12.0% at 39.1%. That meets plan.md's RSP bar: 27 points of drawdown for
0.85 points of CAGR. Deflated Sharpe 0.88 over the ~1,400 configurations
screened.

**Its exits are signal exits by design**, so the server adds the id to
`SIGNAL_EXIT_STRATEGIES`. A rebalance down sells whole lots at market,
whatever their cost; there is no price stop and no profit-target
harvest (the profit target is set out of reach). `warm_up_history` now
carries volume, which the ADOSC votes need. The trigger method is a new
locked `exposure_target`, because no grid step or reference price is
involved.

**No TA-Lib at run time.** The registry is loaded by `cli.py live`, which
must start without requirements-indicators.txt, so the strategy updates
PLUS_DM and ADOSC incrementally with TA-Lib's own recursions in numpy. A
test pins them to TA-Lib, and another checks in a fresh interpreter that
loading the registry imports neither TA-Lib nor polars.

## `ultimate`: the Ultimate algorithm, runnable from the server and a YAML

`research/strategies/ultimate_sizing.UltimateSizing` (design and evidence
in `docs/research/ultimate-algorithm.md`) is registered as `ultimate`,
with the recommended configuration as its constructor defaults, as
`STRATEGY_DEFAULTS["ultimate"]`, and as `config/ultimate_tqqq.yaml`.
Three decisions came with it.

**The server turns the signal exit on for this id.** Its regime exit sells
the calm-mode lots during the first turbulent session, which can realise
a loss, so it needs `execution.allow_signal_exit` -- and `RunRequest` has
no field for it. Rather than add a form control whose only correct value
for this strategy is "on", `SIGNAL_EXIT_STRATEGIES` names the ids whose
design includes the exit and `build_config` sets the flag for them. It is
half of a two-part gate (`decision_cycle.collect_liquidations` also needs
the strategy's `lots_to_liquidate`), so it cannot change any other
strategy's result.

**`run_sweep` gained `warm_up_daily`.** The strategy's volatility regime
needs ~250 completed sessions before it flags anything, and it buys
nothing until then. The server windows the bars before simulating, so
every server run would have spent its first year idle -- a window
starting in January 2022 would have sat out the whole downturn the
design exists for. A strategy that defines `warm_up(daily)` is now handed
session OHLC for the bars before the window, and the server passes what
its window cut off. Duck-typed like the `target_return` and `ticker`
checks beside it; None (the default) calls nothing. A warmed row carries
`warm_up_sessions`, which `split_row` hashes as a parameter, so a warmed
and a cold run of the same window cannot collide in the warehouse. The
live loop does not warm up yet: that needs regular-session daily bars
from `engine/data`'s feed (see the design doc's "Not done yet").

**`to_run_sweep_kwargs` no longer drops `allow_signal_exit` and
`settlement_days`.** A YAML that set either was simulated without it by
`cli.py backtest`/`search` (the algorithm ledger's V5 caveat records the
same gap in `run_hf_sweep`). The only committed config that sets them
(`paper_aggressive.yaml`) sets the defaults, so no recorded result
changes.

## `cli.py submit`: hand any BacktestConfig sweep to the server's shard queue

Getting a big COWZ sweep watchable in the browser across shards
(server/jobs.py's queue, server/shards.py's multi-machine claiming) had
no path except writing a one-off script per campaign -- `tools/
sweep_rsp_all.py` did this by hand for RSP, and this project's first
attempt at the same thing for COWZ (`tools/sweep_cowz_all.py`, now
deleted) duplicated most of it: recursive bisection under
MAX_SWEEP_COMBINATIONS, the bayesian_dual_scale target_return fan-out,
dedup against already-queued/completed runs. That is exactly the kind
of thing that belongs in the CLI once a second script needs it, not
copied a third time for the next fund.

`cli.py submit --config C` now does this generically for ANY
`BacktestConfig` YAML -- the same config format `backtest`/`search`
already read, converted into `RunRequest` chunks and POSTed to
`/api/backtest/runs`. `--search grid|bayesian` overrides the config's
own `search.strategy` (the server has no `random`); `--trials N` (max
500) is the bayesian budget **per chunk**, not a total. A config whose
declared space exceeds one submission's ceiling arrives as multiple
queued runs, each a coherent slice, exactly as `tools/sweep_rsp_all.py`
did by hand. `--dry-run` prints the plan; `--resubmit` bypasses the
completed/pending dedup.

**Known gap, inherited from the server, not introduced here:**
`RunRequest` has no cost-model field, so every run submitted this way
executes at zero transaction cost regardless of the config's own
`costs:` section -- this is not new to `submit`, every prior
web-submitted sweep in this project (RSP included) already ran this
way; it is just more visible now that a config with real non-zero
costs is being submitted through it.

## `cli.py backtest`/`search` and `run_hf_sweep.py` now read the warehouse only

`server/backtest.py` switched its simulation read path from `data/*.csv`
to the DuckDB/Parquet warehouse back on 2026-09-16, after that directory's
entire contents were lost to an unrelated `git worktree remove` walking a
directory junction (`src/warehouse/bars.py`'s docstring has the full
story) -- the web-submitted path stopped depending on `data/` surviving
at all. The CLI entrypoints did not get the same fix at the time: `cli.py
backtest`, `cli.py search`, and `src/scripts/run_hf_sweep.py` all still
took a `--data <csv>` flag and read it with `pd.read_csv`, so the exact
failure mode `bars.py` exists to prevent was still reachable through
every non-web sweep.

All three now read bars from `src/warehouse/bars.load_frame(ticker)` by
`config.backtest.symbol` -- the same function the server already used --
and `--data` is gone from both CLI subcommands (`src/analysis/
analyze_annual.py` gained a `--ticker` flag in its place, default
`TQQQ`). A ticker must be ingested (`tools/build_warehouse.py --ingest
TICKER`) before any of them can see it; `cli.py fetch-data` still writes
`data/*.csv`, but purely as that ingest step's intake format now, not as
something a backtest reads.

**Consequence worth knowing:** `duckdb`/`polars` (`requirements-warehouse.txt`)
were previously optional for `cli.py backtest`/`search` -- needed only for
the opt-in `--warehouse` result-recording flag. They are now required for
these commands to read any data at all, since there is no CSV fallback
left. `cli.py test`, `cli.py live`, and the Raspberry Pi live loop do not
import this path and remain core-dependency-only.

`_open_result_sink`'s `dataset_version` (the identity a recorded sweep is
tagged with) now comes from `bars.fingerprint(ticker)` instead of hashing
a CSV's `.meta.json` sidecar (`src/warehouse/ingest.dataset_version`) --
there is no file left to hash it from.

## Grouped sweep progress + follow-on queuing (web UI + backtest API)

The Backtesting page's "Active runs" showed every queued/running job as a
bare row with no sense of what it actually covers or how many other
sweeps were waiting behind it -- and pressing Run while a previous sweep
was still processing was blocked outright, even though the backend
already queues a second submission correctly (`server/jobs.py`'s
`JobQueue` is a real single-worker FIFO). Both gaps are closed:

- `Job.snapshot()` (`server/jobs.py`) now echoes the submitted request
  back (`"request": self.request`) -- a pure echo of what the browser
  itself POSTed, nothing new exposed -- so a QUEUED or RUNNING job can be
  described (tickers, grid, strategy params) before it has a report.
- `lib/requestSummary.ts` (new): `expandStrategyParams()` is a TS port of
  `src/core/config.py`'s own function, so a frontend-computed simulation
  count (`grid_steps × profit_targets × strategy-param combos × tickers`)
  matches the engine's exactly; `describeSweepAxes()`'s sibling
  `describeRequestAxes()` answers the same "what varies" question from a
  submitted request instead of a completed report.
- `lib/runQueue.ts` (new): `queuePositions()` computes each queued job's
  1-indexed position purely client-side, safe because the single-worker
  FIFO guarantees at most one job is ever running and every other
  non-terminal job is strictly queued in submission order.
- `ActiveRuns.tsx`: each row now shows its own simulation count, swept
  axes, and (when queued) "next up" / "position N of M" instead of a
  bare pulsing bar -- one job already is one sweep, so "grouping by
  sweep" means describing what one job covers, not merging jobs together.
- `ParameterForm.tsx`: the Run button/form no longer disables itself
  because a *previously submitted* run is still processing -- only the
  POST itself gates it now, so a follow-on sweep actually queues instead
  of being blocked. A non-gating hint explains this when it applies.

`App.tsx`'s single tracked `run` (and the "jump to result" banner keyed
on it) is left as-is on purpose -- `ActiveRuns` is now the authoritative
multi-job view; rewriting `App.tsx` into full multi-run tracking would be
the same scope this feature's own aggregate-progress (not
per-simulation) decision already ruled out one level down.

## Run History gains a Timestamp column (web UI)

`HistoryRow.saved_at` (epoch seconds, from the archived report file's
mtime) was already on the wire and already used behind the scenes, but
never shown. Run History now has a sortable "Timestamp" column for it.

- A row with no recorded save time (an old/legacy report, or a
  corrupted mtime) is shown, and SORTS, as if it happened right now --
  not "unknown," and not pushed to the bottom the way a genuinely
  missing metric is. Computed once per render (`RunHistory.tsx`) and
  once per sort pass (`lib/filters.ts`'s `sortHistoryRows`), not once
  per row, so every such row agrees on what "now" means within one
  view/sort.
- `lib/utils.ts` gains `timestamp()` (epoch seconds -> a local
  date-time string; "--" for null/undefined/NaN), tested.
- `Date.now()` can't be called directly in a component's render body
  (React's purity lint rule flags it even inside `useMemo`) -- the
  "now" fallback is read once via `useState`'s lazy initializer, the
  sanctioned escape hatch for exactly this.
- No backend change -- `saved_at` was already served by
  `GET /api/backtest/history`.

## Sweep summary + per-configuration selection (Backtest result, web UI)

The result page used to show one fund's top-ranked configuration
implicitly and silently: the metrics cards, chart and trade log were
always that configuration's, with no on-screen indication a sweep had
produced any others, and the only way to look at another was
`SweepMatrix`'s heatmap (metrics-only) or clicking a cell, which jumped
to the *other* tab to stage a brand-new sweep rather than showing that
cell's own detail. Now: a **Sweep details** overview at the top (which
arguments actually varied, and by how much), a **Simulations** list of
every configuration the sweep ran, and selecting one populates the
metrics/chart/trade log below for exactly that configuration.

- Per-cell trade-level data (chart, trade log) doesn't exist on the wire
  for any configuration except the winner — an explicit, deliberate prior
  decision (`server/backtest.py`: "carrying each one's executions...
  would multiply the payload by the size of the grid"), not reopened by
  this feature. Selecting a non-winning configuration shows its
  **metrics instantly** (already shipped for every cell); the chart/trade
  log offer a **"View full detail"** button that re-runs just that one
  configuration (~23s, the existing `POST /api/backtest/runs`, no new
  backend surface) and shows its real data once that completes, cached
  per configuration for the page's lifetime. **No backend changes at
  all** — confirmed each `SweepConfiguration.strategy_params` cell
  already carries its full resolved combo (`server/backtest.py`'s
  `strategy_param_keys` covers the whole run, not just the swept subset),
  so the re-run request needs no merging.
- `lib/sweepSummary.ts` (new, pure, tested): `configurationKey()` — a
  stable per-cell identity (grid_step + profit_target + resolved
  strategy_params together) — fixes a real bug in `SweepMatrix`'s own
  narrower, pre-existing combo key (strategy_params alone), which would
  have collided two cells sharing a strategy-params combo but differing
  in grid_step/profit_target. `describeSweepAxes()` reports only the axes
  that actually varied.
- `SweepMatrix`'s cell click now selects in place (no tab navigation) —
  a strictly better version of "see this configuration's detail" than
  jumping tabs. The old capability (stage a cell into the form to launch
  a broader new sweep) is preserved, not dropped: a small per-cell "load
  into form" icon does that explicitly.

## Click-to-sort Run History columns (web UI)

Every column header in "Run history" is now clickable and cycles
ascending -> descending -> off, the same convention a spreadsheet or
data grid uses. "Off" is not a third sort of its own -- it falls back to
exactly today's "Rank by" behavior (a fixed direction per metric,
`higherIsBetter`), so a column click *overrides* that default only while
it is active, rather than replacing the concept.

- `lib/filters.ts` gains `nextRunHistorySort()` (the 3-state cycle, pure)
  and `sortHistoryRows()` (one column's sort, `null` returns the rows
  unchanged so the caller's default applies) -- both unit-tested in
  `filters.test.ts`, following this codebase's pure-function-first
  pattern rather than living inline in the component.
- The dynamic "Rank by" metric column keeps its existing default arrow
  (up when higher is better, down otherwise) until clicked; clicking it
  sorts by whichever metric is currently selected and shows the real
  direction instead.
- A `null` value (a metric absent from an older report, an unset grid
  axis) sorts LAST regardless of direction, matching the existing
  Rank-by ranking's own rule.

## Per-argument "enable sweep" + Sweep Strategy (web UI + backtest API)

Generalizes the Fixed | Sweep toggle below into a per-argument "enable
sweep" checkbox, usable on grid step, profit target, *and* any numeric
strategy param (`ParamSpec.sweepable`), each revealing a **Sweep
Strategy** dropdown: Linear, Logarithmic, Random / Monte Carlo, and two
disabled "(coming soon)" entries -- Multi-Resolution/coarse-to-fine and
Adaptive/Heuristic, which imply a coarse pass inspecting its own results
before refining, i.e. genuine multi-round orchestration nothing reachable
from the web submit path does today. Faking either as a static list
would have claimed behavior that doesn't exist, so both are stubs
(`sweepStrategies.ts`) that error rather than silently do the wrong
thing.

- `web/src/lib/sweepStrategies.ts` (new, pure, tested) holds the three
  working generators (`buildLinearSweep`/`buildLogarithmicSweep`/
  `buildRandomSweep`) plus the two stubs, unit-agnostic so grid step,
  profit target, and a strategy param all share one implementation
  instead of three copies. `gridSteps.ts`'s existing Sweep-mode math
  became a thin percent-domain wrapper over it -- `buildGridSteps` is
  byte-identical for `strategy: "linear"` (the default), so nothing
  built earlier this session regressed.
- The engine turned out to already be wired for a 3-axis sweep:
  `BacktestConfig.to_run_sweep_kwargs()` already calls
  `expand_strategy_params()` to build a `strategy_params_grid`, and
  `GridSearch` already cross-products `grid_steps × profit_targets ×
  strategy_params_grid` -- confirmed by reading the code, not assumed.
  So `server/backtest.py` needed wiring, not new engine surface:
  `RunRequest.strategy_params` already accepted a list value per key
  (`dict[str, Any]`); `build_config()` now expands it, guards against a
  swept `target_return` (would otherwise be silently discarded by the
  existing mirror-alignment code), and caps the resulting combination
  count at `MAX_SWEEP_COMBINATIONS` (2000, `VAI_MAX_SWEEP_COMBINATIONS`
  overridable); `run_backtest()`'s `combinations` count gained the third
  factor and each result cell now carries the exact `strategy_params`
  combo it ran with (`_native()` coerces the numpy scalars `summary.iterrows()`
  yields, since `history.save()` calls bare `json.dumps`); `history_rows()`
  prefers a cell's own combo over the run-level snapshot, fixing a real
  bug this feature would otherwise have introduced (every row of a swept
  run showing the same first-resolved combo).
- `describe_params()` gains `sweepable` per param
  (`type in ("int","float") and editable and mirrors is None`) --
  server-computed, matching this project's "server describes capability"
  pattern (`_apply_locks`, `describe_grid_trigger`), so `target_return`
  (mirrors the grid) and every locked/non-numeric field never render the
  checkbox.
- `SweepMatrix.tsx`'s heatmap was hard-keyed to `(grid_step, profit_target)`
  -- once a strategy param is also swept, several cells share that key.
  A "Params" selector (reusing the existing Fund-selector idiom) now
  picks which combo's 2D slice to render when more than one is present,
  rather than the old `Map` construction silently keeping only the last.

A no-edit, no-sweep submit is still byte-identical to before.

## Grid-step method + Fixed/Sweep (web UI + backtest API)

The lone "Grid step %" input in "Run a Backtest" becomes a small panel
with two orthogonal controls:

- **Fixed | Sweep** for the step *value*. Fixed is one % (as today);
  Sweep takes min / max / count and submits a sorted, de-duped
  `grid_steps` list so the engine tries them all and the Sweep Matrix /
  Run history fill in — with a live "N configurations · ~23s each"
  readout. No server change: `RunRequest.grid_steps` was already a
  1–12 `list[float]` and the sweep path already flattens per cell.
  `web/src/lib/gridSteps.ts` (pure, tested) maps the inputs to the list
  with hard client validation (0 < step < 100 %, count an integer 1–12,
  min < max, no oversized array even mid-paste).

- **Trigger method**, where the strategy has a choice: "Last buy price"
  (`last_buy_price × (1 − step)`) vs "Local reference (rolling high)"
  (`max(last_buy, N-day high) × (1 − step)` — re-fires on local dips).
  `GET /funds` gains a `grid_trigger[id]` descriptor
  (`{methods, default, controlled_by, window_param, window_default}`)
  from an explicit `_GRID_TRIGGER` map in `server/backtest.py` — this
  is *presentation* over the existing `_grid_trigger_level` override
  point, not a new engine param. `hf_local_reference` is locked to
  local-reference; `bayesian_dual_scale` is the one model that switches
  (via its optional `lookback_days`); everything else is locked to
  last-buy. A `test_backtest_grid_trigger.py` anti-rot check ties the
  descriptor to whether the class actually overrides the trigger, and a
  behavioural check confirms the advertised strategies build a rolling
  high. The window param (`lookback_days` for hf *and* bayesian, never
  bell_curve's Gaussian-sizing `lookback_days`) moves out of the param
  grid into one "reference window (days)" input in the panel.

A no-edit submit of any model is byte-identical to before.

## Execution-chart zoom: 1D / 1H / 1m (web UI)

The Execution chart's candle resolution used to be a dropdown on the
filter panel (1Min…1Day) that only *re-aggregated* a fixed ~3000-point
server payload -- so "1Min" over a ten-year run was a rollup of a
rollup, never actual minute bars. It is now a **1D / 1H / 1m** toggle on
the chart itself, and each level bounds the window it pulls so the
resolution is real:

- **1D** — daily candles over the whole backtest.
- **1H** — hourly candles, at most a 10-day window.
- **1m** — minute candles, at most a 2-day window.

Each level fetches `/api/backtest/bars` for its capped window with a high
`max_points`, anchored to the end of the filter range (or the run's data
end when the range is open) and never starting before the range does --
so narrowing the filter panel's dates first, then zooming, works as
expected. The window math is `chartWindow()` in `lib/filters.ts`, pure
and unit-tested. `ExecutionFilters.timeframe` becomes `chartResolution`
(`"1d" | "1h" | "1m"`); the filter panel's Timeframe control is removed.
No server change -- `/bars` already took `max_points` and an arbitrary
window.

## Dynamic sizing-model parameters (web UI + backtest API)

"Run a backtest" now renders one input per sizing-model constructor
argument and swaps the whole set when the Sizing Model changes -- so
picking `rsi` shows `period` / `oversold_threshold`, picking
`bell_curve` shows `lookback_days` / `bars_per_day` / `mu` / `sigma`,
and so on. Fields are pre-filled from this project's committed configs,
grouped Primary vs a collapsed **Advanced** block, and each carries a
reset-to-suggested control; a readout says which values differ from the
committed defaults.

**Server (`server/backtest.py`).** `describe_params()` introspects each
strategy's `__init__` (`inspect.signature` + `typing.get_type_hints`,
which is needed because the strategy modules use
`from __future__ import annotations`) into a typed spec per argument:
`type` (float/int/bool/str), `nullable`, `required`, `default`,
`suggested`, `enum`, `group`, `editable`, `mirrors`, `step`. Three
things `inspect` cannot see are named once: `_PARAM_ENUMS`
(`vol_measure` -> stdev/range), `_HIDDEN_PARAMS` (`model_dir` /
`external_dir` -- never shown or sent), `_DERIVED_PARAMS`
(`baseline_price` -- shown locked). `bayesian_dual_scale.target_return`
is surfaced locked with `mirrors: "profit_target"` (the form tracks the
Profit target field and never sends it -- `build_config` already
aligns it to the grid); `ml_reachability_*` `ticker` is locked to the
id's fund. `GET /funds` gains a `sizing_params` key; `sizing_details`
(`required` / `defaults`) is byte-for-byte unchanged for its existing
consumers.

**"More than read-only": `POST /api/backtest/validate`.** Dry-runs the
*same* `build_config(request)` the submit path uses -- one definition of
"valid", no second to drift -- queues nothing, writes no history, opens
no store, and returns `{ ok, resolved_strategy_params, aligned, errors:
[{field, message}] }` always as HTTP 200. The form debounces a call to
it and renders a bad argument as a red line under its field, so
`max_trade_pct = 1.5` or a partial parameter set is caught before the
run is ever queued instead of as a 400 on click or a job that dies
twenty seconds in. A 404 (a deployment whose backtest half predates the
route) degrades silently to submit-time validation.

**Client.** `strategyParams.ts` holds the pure schema->form->wire logic
(covered in `strategyParams.test.ts`): a blank field is omitted (never
sent as `null`); a `mirrors` field and the `percentage` alias are never
sent; an `editable:false` field is never sent except `ticker`; ints go
out as integers and bools as JSON booleans (the server does no
coercion). A no-edit submit of any model therefore sends exactly that
model's committed defaults -- byte-identical to the old blind
`sizing_details.defaults` splat. The e2e hooks (`sizing-model` /
`bars` / `run` test-ids, the `bars` option order, the `Run a backtest`
title) are untouched; the Advanced block is collapsed on load so no new
`<select>` shifts.

## "Backtest result" nav tab (web UI)

Opening a run (from Run history or Active runs) already opened `?run=<id>`
in a new browser tab. That tab now lands on a **fourth nav tab**,
"Backtest result", instead of rendering the report inline under
Backtesting. The report — summary metrics, OHLC chart, trade log, sweep
surface, fund comparison — moved into `web/src/components/backtest/
BacktestResult.tsx`; the Backtesting tab is now just the instrument
(ParameterForm, ActiveRuns, RunHistory).

- A deep link (`?run=`) selects the result tab on load and attaches.
- A run submitted from the form finishes on the Backtesting tab (the Run
  button and status badge report it there), and a "Run complete → Backtest
  result" card offers the jump. It deliberately does **not** force-navigate
  on completion — that races the "complete" state a reader and the e2e
  suite both watch for.
- A sweep-matrix cell click on the result tab still stages the
  configuration onto the form and switches back to Backtesting, so the
  prefilled form is in view rather than changed on a hidden tab.
- The execution filter (its date range doubles as the submitted run's
  window) stays lifted in `App`; `BacktestResult` derives the chart data
  from it.

## Run-history filtering (web UI)

The **Run history** table can now be narrowed before it is ranked.

- **Categorical**, as multi-select chips: fund, algorithm (`sizing_model`),
  fill model. Empty = no restriction; picking several is OR-within,
  AND-between.
- **Name**, as a case-insensitive substring. A row with no name drops
  out once the box is non-empty.
- **Input arguments**: `grid_step` and `profit_target` are always shown
  (in percent, matching the table); every numeric sizing-model argument
  seen across the loaded rows is offered through an "add filter"
  dropdown. Each takes a set of exact values (chips, when the distinct
  count is 2–12) **and** a min/max band — a row passes on either, so
  "1% or 1.5%" and "0.5%–2%" both work.
- **Results**: every `FundPerformanceMetrics` field (CAGR, worst year,
  max drawdown, Sharpe, return/drawdown, trade count, …) can be added as
  a min/max band from the same dropdown.

A row missing a gated field — an old report with no `worst_year_pct`, a
model that never took `period` — is **excluded**, not passed through, the
same rule `filterExecutions` already follows for an execution with no
RSI. The filtering itself is `filterHistoryRows` and friends in
`web/src/lib/filters.ts`, pure and covered in `filters.test.ts`; the
panel only edits the filter object.

To make an input argument filterable at all, the resolved
`strategy_params` (what the engine was built with, after defaults and
`target_return` alignment) now ride on the report's `parameters` and on
every flattened history row — `{}` for a run archived before this.

## Named backtest runs (web UI)

"Run a backtest" now has an optional **Name** field. It is descriptive
only — the engine never reads it — and deliberately stops at the server
boundary rather than entering `BacktestConfig`: it is a UI/history
concern, so it is carried on the `Job` snapshot (`server/jobs.py`) and
the archived report's `parameters.name` (`server/backtest.py`), never
handed to `from_dict()`.

Because it rides the job snapshot, a queued or running sweep shows by
name in **Active runs** before its report exists; once complete it labels
the header strip and gets its own column in **Run history**, repeated on
every configuration row since that table is flattened one row per cell.
Blank and whitespace-only names normalise to unnamed at both the queue
and the report, so the history table never shows a row labelled `"   "`.

## Analytical warehouse (DuckDB + Polars)

Sweep output previously landed in four stores that could not be joined:
flat CSVs (`cli.py`, `run_hf_sweep.py`), per-run JSON (`server/history.py`),
JSONL probe journals (`tools/stage*_grid.py`), and SQLite for live state
only (`src/core/persistence.py`, which deliberately refuses backtest
results). Three consequences drove this change:

1. **Trade blotters were computed and discarded.** `_simulate_single`
   builds the blotter unconditionally because `trade_metrics` needs it,
   then `run_sweep` drops it unless `return_full_results` is set.
   `cli.py:150` said so outright: *"cli.py does not yet write them to
   disk."*
2. **No dedup survived a process.** The only one was an in-process dict
   in `run_hf_sweep.py`, which measured 140 of 200 TPE trials as
   re-measurements of 60 unique combinations.
3. **No lineage.** A results CSV recorded parameters and metrics but not
   *which data file* produced them.

`warehouse/` now holds `market_data.duckdb` (assets, market_events,
external_series) and `sim_results.duckdb` (broker_environments, sweeps,
simulations), linked by `ATTACH`, over ZSTD Parquet lakes partitioned
`ticker/year`, `provider/series_key` and `simulation_id`. Build it with
`tools/build_warehouse.py --ingest-all`; record into it with
`cli.py backtest --warehouse`. On this repo's data, 7.36M bars compress
to 87 MB and 0.69M macro rows to 6 MB, with the catalogs at ~2 MB.

### Decisions worth keeping

**The sweep engine does not import duckdb.** `run_sweep` gained one
keyword, `result_sink=None`, typed against a stdlib `Protocol` in
`src/optimization/result_sink.py`. `src/optimization` is reachable from
the live path, and the Pi must not need an analytics library to boot.
`DuckDBResultSink` satisfies the Protocol structurally and never imports
it.

**`parameter_hash` includes `dataset_version` and `broker_id`.** It
carries the `UNIQUE` constraint that *is* the dedup, so it must cover
everything that changes what a run means. A hash that is "purely about
parameters" reads cleaner and silently makes the warehouse refuse to
re-measure a strategy on newer data. `rank_by` is excluded: ranking
chooses which row you look at, not what was computed. It builds on
`core/artifacts.canonical_hash` rather than adding a third hashing
scheme to a project that already had two.

**Sorting at write time replaces the index that a view cannot have.**
DuckDB refuses `CREATE INDEX` on a view ("can only create an index on a
base table"), so the OHLCV lake is written `ORDER BY ticker, timestamp`.
Partition pruning plus row-group zonemaps do the work — but zonemaps
only prune if the data was sorted. Dropping the `ORDER BY` fails no
query; it just silently makes every `ASOF JOIN` a full scan.

**`TimeZone` is pinned to UTC.** Measured: DuckDB defaults to the system
zone (America/Denver on this machine), and it changes what
`TIMESTAMPTZ::TIMESTAMP` yields — the same instant read back as 14:30
under UTC and 07:30 under America/Denver. A casting mistake in an ASOF
join does **not** raise; it shifts the instant and joins anyway.

**Blotter columns are cast explicitly.** Polars types an all-null column
as `String`. A combination that closes no trades has an all-null
`profit_realized`, whose Parquet file would then disagree about that
column's type with every other run's and break the view. `BLOTTER_SCHEMA`
pins all twelve columns.

**Cross-database foreign keys do not exist**, so `dataset_version` is a
plain `VARCHAR`. Lineage is recorded, not enforced — the alternative was
collapsing both catalogs into one file.

**A sink may not raise, and may not retain its `SimulationResult`.**
Both come from incidents already recorded in `optimization_controller.py`:
losing hours of engine time to a storage fault, and the 1,260-combination
run whose RAM was exhausted by holding results. Writing the blotter costs
nothing extra because it already exists; only *keeping* it does.

**`/warehouse/` is anchored in `.gitignore`.** A bare `warehouse/` also
matches `src/warehouse/`, which would leave the package's own source
untracked and missing from every clone — precisely what the bare `data/`
rule still does to `src/data/`.

### External-series lake — `data/external/` (FRED / CBOE / Yahoo)

`build_warehouse.py --external` (also folded into `--ingest-all`) ingests
the 118 macro series in `data/external/` — 56 FRED, 52 Yahoo, 10 CBOE,
~0.69M rows → 6 MB — into a Parquet lake partitioned `provider/series_key`
with an `external` view and an `external_series` dimension table.

**Manifest-driven, not glob-driven.** `data/external/manifest.json`
(written by `tools/fetch_market_inputs.py`) is the list of series and the
only source of each one's provider, category and — critically —
`lag_days`. A CSV with no manifest entry is skipped rather than guessed
at: its publication lag would be unknown, and lag is not optional.

**The join is lag-aware.** 55 of 56 FRED series carry a real publication
lag (CPI +45d, GDP +90d, ...). `queries.EXTERNAL_SERIES_AT_BARS` shifts
every observation forward by `lag_days` to a `known_at` and does the
`ASOF` match on that, so a March backtest bar sees the January CPI print,
not the March one that wasn't released until mid-April. Verified against
real data: 0 of 1,035,332 TQQQ bars joined a CPI value dated less than
45 days before them. `EXTERNAL_VALUE_AT` is the raw
`ExternalIndexSeries.scalar()` equivalent for non-backtest lookups.

**Heterogeneous shapes, one view.** FRED is `timestamp,close`; some CBOE
series add `high,low`; Yahoo adds `volume`. Every series is projected
onto a fixed 8-column superset with NULLs, and `union_by_name` binds the
differing per-partition files.

## Tooling — Docker

The project runs in a container via `cli.py`, a single entrypoint with
three subcommands. Build once, run any of them:

```
docker build -t volatility-ai .
docker run --rm volatility-ai --help
```

Or via compose, which also wires up the right volumes:

```
docker compose run --rm test
docker compose run --rm backtest --config /app/config/config.yaml --data /app/data/TQQQ_historical.csv
docker compose run --rm live --config /app/config/config.yaml
```

**`test`** — runs pytest inside the image. Arguments forward straight
through: `docker compose run --rm test -k my_test -v`.

**`backtest`** — loads a `BacktestConfig` YAML and a historical CSV,
runs the sweep, prints a summary, and optionally writes full results
with `--output`. Mount `./data` and `./config` read-only, `./output`
read-write.

**`live`** — validates config and credentials and runs the Task 7.12
startup sequence against a persistent SQLite store. **It cannot place
a real order.** No class in this codebase implements the `LiveBroker`
protocol against an actual Alpaca connection — confirmed by search
before writing this, not assumed — so `live` correctly and honestly
lands in `RECOVERY_REQUIRED` rather than pretending to connect. What
it does verify for real: config validation, credential presence
(`APCA_API_KEY_ID` / `APCA_API_SECRET_KEY`, sourced only from the
environment — see the secret policy above), and that ledger/audit
state persists to `/app/state` across the run.

Credentials for `live` come from an uncommitted `.env` file passed via
`env_file:` in `docker-compose.yml` — never baked into the image, and
excluded from the build context by `.dockerignore` even if one existed
locally.

State persistence: `/app/state` is a named volume (`state:` in
compose), not a bind mount, so the SQLite ledger and audit log survive
`docker compose run` invocations across separate container instances
— the point of Task 7.3/7.12's design, now actually exercised by the
container lifecycle rather than only by tests.

**A real bug was caught before this was committed.** The `test`
subcommand originally routed pytest arguments through
`argparse.REMAINDER`, which cannot reliably capture a leading
option-like token with no preceding positional — `cli.py test -q`
(the single most common invocation) raised `unrecognized arguments:
-q`, while `cli.py test some/path.py -q` worked fine. Fixed by
forwarding `sys.argv` directly for that subcommand instead of routing
it through argparse. Regression-tested in
`tests/integration/test_cli_docker_entrypoint.py`.

The full build was also simulated without Docker itself (unavailable
in the authoring sandbox): a clean virtualenv installing only
`requirements.txt`, against a build context mirrored through the exact
`.dockerignore` exclusions, running the exact entrypoint commands.
All 677 tests passed in that simulated environment before any of this
was committed.


## Tooling — ruff (formatter + linter)

Formatting and linting are both handled by [ruff](https://docs.astral.sh/ruff/),
configured in `pyproject.toml`.

```
ruff format .           # apply formatting
ruff format --check .   # verify only, for CI
ruff check .            # lint
ruff check --fix .      # lint and apply safe fixes
```

**Configuration choices, and why:**

- **`line-length = 100`**, not ruff's default 88. Measured against the
  existing code: p95 of line lengths is 87 and p99 is 106, so 88 would
  have rewrapped ~4.5% of all lines while 100 touches ~1.6%. This keeps
  formatting churn off code that was already readable.
- **`E501` (line-too-long) is ignored** at lint level. Operator-facing
  error strings — reconciliation diagnostics, no-loss rejections —
  deliberately name the specific delta so someone paged at 3am can act
  without reading source. The *formatter* still enforces line length on
  code; this only exempts strings it cannot split.
- **`C408` is exempted in `tests/` only.** Test helpers build kwargs
  dicts that are immediately splatted (`base = dict(...)` →
  `Model(**base)`), where the call form mirrors the keywords it becomes.
  `src/` and `optimization_controller.py` are held to the rule and are
  C408-clean.
- **`docstring-code-format = false`.** Several docstrings contain spec
  excerpts and illustrative pseudo-code that are not valid Python and
  must not be rewritten.

Two `noqa` comments exist, both in `tests/unit/test_secret_policy.py`,
both with stated reasons: that test verifies credentials stay redacted
through *every* string-conversion path, so the `%`-format and
`.format()` call sites are the code paths under test — modernizing them
would silently drop coverage.


## Phase 1 — Fix the confirmed bugs (B1–B5)

Tasks 1.1–1.5 fixed. Task 1.6 (this entry) re-runs the Task 0.1
regression fixture and documents deltas, per
`implementation_task_specs.md`.

### FixedPortfolioPercentage: unchanged, value-for-value

`FixedPortfolioPercentage` doesn't use drawdown or ticks in its
sizing, so its output should be identical to the pre-Phase-1 baseline
captured in Task 0.1 — confirmed by
`tests/integration/test_task_1_6_regression_verification.py`, which
re-runs the exact Task 0.1 fixture/parameters post-Phase-1 and asserts
every column matches the frozen `BASELINE` in
`tests/fixtures/regression_baseline.py` exactly:

| Metric | Value |
|---|---|
| Final Equity | 100099.81489816227 |
| Trade Count | 4 |
| Closed Trade Count | 4 |
| Capital Velocity Index | 1.0 |
| Max Drawdown % | 0.4430668810465577 |

Unchanged despite: drawdown now being tracked every bar instead of
only trigger bars (Task 1.2), `record_tick` now firing every bar
(Task 1.3), `current_dd` now being threaded into
`calculate_trade_value` (Task 1.4), and fill-status/no-loss validation
now gating cash and ledger mutation (Task 1.5) — all expected, since
none of those changes touch a code path `FixedPortfolioPercentage`
reads from.

### Drawdown/tick-consuming strategies: not applicable yet

Task 1.6 also asks to re-run and record an updated baseline for "any
drawdown/tick-consuming strategy available." None exists in this repo
yet — `BellCurveProbabilitySizing`, `RsiMomentumSizing`, and
`BayesianDualScaleSizing` were out of scope for the from-scratch
`src/size_calculators.py` implementation (see that file's docstring:
no sizing formula was specified anywhere to implement them against).
B2/B3/B4's underlying mechanism is fixed at the controller level
regardless (Tasks 1.2–1.4), so whenever a drawdown- or
tick-consuming strategy is added, it will receive real per-bar ticks
and real drawdown from day one rather than needing its own fix.

### No collision between the controller's and analyzer's drawdown figures

`PerformanceAnalyzer.calculate_metrics()` deliberately never produces
a `"Max Drawdown %"` key (see that file's docstring) — the value in
every `run_sweep()` result row is exactly
`optimization_controller.py`'s own `state.max_drawdown * 100.0`
assignment, with nothing else able to write or silently overwrite it.
Confirmed by
`test_no_collision_between_controller_and_analyzer_drawdown_figures`.

### Bugs fixed this phase

| Task | Bug | Fix |
|---|---|---|
| 1.1 | B1 | `Run_Instructions` example used a non-existent `allocations=` param and a wrong import path; both fixed |
| 1.2 | B3 | Peak equity / drawdown now computed every bar, not only on grid-trigger bars |
| 1.3 | B4 | `sizing_engine.record_tick(current_price)` now called every bar (previously never called) |
| 1.4 | B2 | `current_dd` now threaded into `calculate_trade_value` (previously always defaulted to 0.0) |
| 1.5 | B5 | Fill status (`OrderStatus.FILLED`) and the no-loss invariant now validated before cash/ledger mutation on both buy and sell paths |

## Phase 6 — Config & docs

### Task 6.2: integration-test coverage for scenarios 1–6

Task 6.2 lists 13 integration-test scenarios; scenarios 7–13 need
Phase 7 tasks that don't exist in this repo yet and were explicitly
not attempted, per that task's own instruction not to build ahead of
the tasks they depend on. Scenarios 1–6 were each already covered by
a dedicated, traceably-named test written when its source task was
originally implemented — re-verified together (not assumed still
passing) before this entry was written, rather than duplicated into
new tests that would just re-check the same behavior a second time:

| # | Scenario | Test |
|---|---|---|
| 1 | `record_tick` called exactly once per bar regardless of trigger state (Task 1.3) | `tests/integration/test_task_1_3_record_tick.py::test_record_tick_called_exactly_once_per_bar_including_non_trigger_bars` |
| 2 | `calculate_trade_value` receives a non-zero drawdown during a scripted drawdown (Task 1.4) | `tests/integration/test_task_1_4_drawdown_threading.py::test_calculate_trade_value_receives_real_drawdown_not_default_zero` |
| 3 | Each `RiskManager` cap clamps rather than silently over-allocating (Tasks 3.1/3.2) | `tests/unit/test_risk_manager.py::test_max_concurrent_lots_clamps_to_zero_once_at_cap`, `::test_max_total_exposure_pct_clamps_to_zero_when_already_at_or_over_cap`, and `tests/integration/test_task_3_2_risk_manager_wiring.py::test_max_concurrent_lots_caps_trade_count` |
| 4 | A single raised exception inside one combination doesn't abort the sweep (Task 4.4) | `tests/integration/test_task_4_4_error_isolation.py::test_one_bad_combination_does_not_abort_the_others` |
| 5 | `n_jobs>1` output matches `n_jobs=1` output (Task 4.5) | `tests/integration/test_task_4_5_parallel_execution.py::test_n_jobs_greater_than_1_produces_the_same_result_set_as_sequential` |
| 6 | Walk-forward out-of-sample metrics are computed on data never used for that fold's selection (Task 5.1) | `tests/unit/test_walk_forward.py::test_no_test_slice_overlaps_its_own_train_slice` |

### Tasks 6.3 / 6.4: deployment artifacts and secret policy

**Backtest artifacts are safe to persist without credentials.** A
`DeploymentArtifact` (`src/artifacts.py`) contains only provenance
identifiers and hashes — no credential fields exist on it, and
`canonical_hash()` actively *rejects* any content carrying a
secret-looking key (`secret`, `password`, `api_key`, `token`,
`credential`, `private_key`, checked case-insensitively through
nested structures) rather than silently hashing it. The same is true
of `BacktestConfig`: it has no credential fields by design, so a
serialized config is safe to commit to source control.

**Credentials come only from the environment**, never from YAML/JSON
config, command-line arguments, or source control:

| Variable | Purpose |
|---|---|
| `APCA_API_KEY_ID` | Alpaca API key ID |
| `APCA_API_SECRET_KEY` | Alpaca API secret key |

`load_live_credentials()` (`src/secrets.py`) raises
`ConfigurationError` naming exactly which variables are missing —
it never falls back to simulation mode, and never echoes a value
(even partially) into the error message.

**Redaction is structural, not conventional.** `LiveCredentials`
overrides `__repr__`/`__str__`, so credentials cannot reach a log
line, f-string, `%`-format, `.format()` call, or traceback frame even
when the object is logged directly. `redact_secrets(payload)` is
available for masking secret-bearing values inside arbitrary
structured-logging payloads (non-mutating — the caller's live values
are untouched).

## Phase 7 — Live execution parity

### Task 7.7: promotion runbook (backtest → paper → live capital)

**No code path goes from a backtest result directly to live capital.**
This is enforced structurally, not by convention: constructing a
`Mode.LIVE` `OrderManagementSystem` requires a passing
`PromotionEvaluation`, which requires a real `PaperTradingRecord` that
met every threshold. There is deliberately no `enable_live=True`
boolean shortcut.

**The three stages, in required order:**

| Stage | Mode | What it proves |
|---|---|---|
| 1. Backtest | `Mode.SIMULATION` | The parameter set survives historical data (and ideally Task 5.1 walk-forward validation) |
| 2. Paper | `Mode.PAPER` | It survives real-time execution against Alpaca's paper endpoint, risk-free |
| 3. Live | `Mode.LIVE` | Only reachable with recorded evidence that stage 2 passed |

`Mode.PAPER` is a first-class mode rather than a flag on `LIVE`,
so reaching real capital is an explicit, auditable step.

**Promotion criteria** (`src/promotion.py::PromotionCriteria`) — all
machine-checkable, all recorded in the promotion artifact rather than
left to operator judgment:

| Criterion | Default |
|---|---|
| Minimum paper-trading duration | 5 days |
| Minimum strategy decisions | 20 |
| Minimum fills | 5 |
| Accounting discrepancies | 0 allowed |
| Duplicate-order incidents | 0 allowed |
| No-loss guard violations | 0 allowed |
| Unresolved reconciliation state | 0 allowed |
| Unhandled runtime exceptions | 0 allowed |

**Operator procedure:**

1. Run the backtest sweep; select a parameter set.
2. Build a `BacktestConfig` with `live.paper_trading: true` and run it.
   `LiveExecutionLoop` builds a `Mode.PAPER` OMS — real capital is
   unreachable at this stage regardless of what else is configured.
3. Collect results into a `PaperTradingRecord`. Its `metrics` field
   mirrors `SimulationResult.metrics` (Task 4.6), so paper and
   backtest results are directly comparable rather than living in two
   incompatible report formats.
4. Call `assert_promotable_to_live(artifact, record)`. It reports
   *every* unmet criterion at once, not just the first.
5. Only on success, pass the returned evaluation as
   `live_capital_promotion` to enable `Mode.LIVE`. Record
   `evaluation.criteria` in the deployment artifact — that is the
   auditable record of which bar was cleared.

**Gap closed during this task:** `LiveExecutionLoop` previously
constructed `Mode.LIVE` unconditionally, ignoring
`config.live.paper_trading` entirely — a config asking for paper
trading still got a real-capital OMS. It now honors the flag.

### Task 7.9: macro/seasonality signals — **Not required / deferred**

Discovery gate outcome. **No confirmed consumer exists**, so per the
task's own step 2 no ingestion pipeline was built and no production
behavior was changed.

Evidence from a repository-wide search of all three field names
(`time_of_day_flag`, `is_macro_event_day`, `macro_surprise_factor`):

| Location | Role |
|---|---|
| `src/market_context.py` | **Defines** the fields with safe defaults (`0`, `False`, `0.0`) — a definition, not a consumer |
| `src/live_execution.py` | `build_context()` **forwards** them. Pure pass-through plumbing; it type-coerces and hands them to the constructor, never reading a value to make a decision |
| `src/size_calculators.py` | The only real strategy, `FixedPortfolioPercentage`, reads exactly `context.price` and `context.equity` — neither of the three fields |

Also confirmed: no conditional logic anywhere branches on these
fields; no call site supplies a non-default value; and no FinBERT /
sentiment / transformers / CPI / Federal Reserve / FOMC reference
exists anywhere in the repository.

**On the external claim that prompted this task** — that FinBERT NLP
sentiment and Fed/CPI macro-event awareness were already integrated
into this system's Bayesian sizing — nothing here supports it.
`BayesianDualScaleSizing` is not implemented in this repository at all
(`FixedPortfolioPercentage` is the only sizing strategy that exists),
and "macro" in that class's name refers to a **long-window Bayesian
posterior** — a lookback-length distinction — not to macroeconomic
events. The two senses of "macro" appear to be the source of the
confusion.

The fields are deliberately **left in place**: they are optional,
defaulted, and already part of overview §5.1's `MarketContext`
contract. Removing them would be a breaking change for no benefit;
populating them would be the speculative scope this gate exists to
prevent.

This finding is **executable, not just documented** —
`tests/unit/test_task_7_9_macro_signals_discovery.py` fails if a
consumer, a branch, an ingestion dependency, or a new sizing strategy
appears, at which point the gate must be re-run and step 3 (consuming
strategy, source dataset, timestamp-join semantics, defaults, and a
follow-up implementation task) becomes live.
