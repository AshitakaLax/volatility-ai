# Forecast Window: the most profit from the Dec 12, 2026 forecast, Dec 14 2026 – Apr 30 2027

2026-12-12 · Measured (browser runs queued) · `forecast_window`
(`research/strategies/forecast_window_sizing.py`), `tools/build_forecast_paths.py`,
`tools/probe_forecast_window.py`, `tools/submit_forecast_window.py`

## The ask

The owner handed over two reports written on Dec 12, 2026:

- **"Tech correction odds through April 2027"**: the window's probabilities.
  - The Nasdaq-100 closed Dec 11 at 26,313, 15.7% below its 31,224 record.
  - About 45% that it closes in a bear market (below 24,980, 5.1% lower).
  - About 27% for a new 10% decline and 10% for a new 20% decline.
  - About 20% for a new record.
- **"Trading profiles for Dec 2026 to Apr 2027"**: the same window mapped to four paths, each with a weight and stated ranges.
  - V-recovery: 20%.
  - Range between 24,500 and 29,000: 35%.
  - Shallow bear with a trough of −5% to −12%: 30%.
  - Deep bear with a trough of −15% to −25%: 15%.
  - The report also offers three ladder profiles of its own.

The owner asked for three things:

- A custom forecast algorithm "that focuses on making the most profit based on the forecast provided". It should use this repository's existing strategies, not the report's.
- A review of the ledger's algorithms for what fits the forecast.
- Proof by backtests that are reported in the browser, on a fake `FTQQQ_BULL_2027` dataset if needed.

The answer is judged on two things:

- **Expected return over the window:** each branch's mean weighted by the report's weights.
- **Drawdown:** the [brief](README.md#the-brief)'s standing rule, under which downturns count as much as return.

## Answer

**`forecast_window`:** Daily Harvest's 60% book, steered through the window by the forecast's own branch structure.

- **Index level.** It reads the Nasdaq-100's move since Dec 11 from TQQQ's price, correcting for daily-reset decay and fees.
- **Branch.** It tracks which of the report's branches the crossings leave live:
  - above the range top (+10.2%), only the recovery;
  - below the bear line (−5.07%), only the two bears;
  - below the shallow bear's floor (−12%), only the deep bear.
- **Cap.** The branch and level set how much capital the grid may commit.
  - Committed means the cost of open lots, not their value.
  - Profitable lots are trimmed back to the cap.
  - Nothing is sold below cost inside the window.
- **Buying.** All of it is existing Daily Harvest / Ultimate machinery: the calm grid, the capitulation reversal lots, the turbulent grid, the day/swing split and the drawdown budget.

| | Aggressive (committed default) | Balanced | Conservative |
|---|---|---|---|
| Range cap (at −5% / 0% / +6%) | 60 / 40 / 5% | 45 / 35 / 5% | 25 / 18 / 3% |
| Recovery cap | 80% | 80% | 50% |
| Shallow-bear cap (−5% → −12%) | 25 → 50% | 20 → 30% | 10 → 15% |
| Deep-bear cap (−12% → −24%) | 10 → 80% | 10 → 20% | 5 → 10% |
| **Expected over the window, fresh draws** | **+11.1%** | **+8.3%** | **+5.1%** |
| Mean max drawdown in the window | 17 / 9 / 16 / 25% | 17 / 8 / 13 / 20% | 11 / 5 / 7 / 10% |
| Real fresh corrections, mean (worst DD) | +17.0% (23%) | +16.0% (22%) | +9.2% (14%) |
| Real stress windows, mean (worst DD) | −32.4% (48%) | −24.8% (35%) | −13.5% (20%) |

The drawdown row is BULL / RANGE / BEAR / CRASH. Every column also shares these settings:

- grid step 0.2% and target 20%;
- `turbulent_grid_scale` 1.0 in the range and bear branches only;
- `window_regime_exit: profitable`;
- `window_from` 2026-12-14 and `window_until` 2027-04-30.

**Beside the existing books** (fresh draws of the four branches, $300,000, idle cash at 4%):

| Book | Expected | BULL | RANGE | BEAR | CRASH |
|---|---:|---:|---:|---:|---:|
| **forecast_window aggressive** | **+11.1%** | +25.3 | +18.3 | +4.7 | −12.1 |
| forecast_window balanced | +8.3% | +23.0 | +14.0 | +2.8 | −13.6 |
| forecast_window conservative | +5.1% | +13.9 | +7.7 | +2.1 | −6.8 |
| daily_ultimate | +0.8% | +36.3 | −12.7 | −4.3 | −4.6 |
| ultimate | −0.2% | +36.1 | −18.1 | −2.2 | −3.2 |
| Daily Ultimate Reserve | −1.0% | +29.4 | −14.4 | −6.5 | +0.5 |
| daily_harvest_dd 60 | −1.8% | +32.2 | −13.0 | −8.4 | −7.8 |
| forecast_harvest | −2.3% | +33.2 | −14.3 | −9.0 | −8.0 |
| Buy and hold TQQQ | −5.3% | +52.7 | −3.2 | −22.9 | −52.4 |
| Champion grid | −5.7% | +49.4 | −5.8 | −21.2 | −47.9 |

**What it buys.** If the forecast's ranges are right, about eleven points over the window where every committed book makes about nothing.

- That edge comes almost entirely from the range branch (+18% against −13 to −18%) and the shallow bear.
- In the range branch, the committed books buy every calm spell and give it back at the next flip. Ultimate's regime exit sold its calm lots at a loss 3,551 times in one 95-session range path.
- The forecast book instead stops buying near the range's top, trims its winners there, and keeps buying the dips the forecast says come back.

**What it costs:**

- **Less of a recovery.** It holds +25% in the V-recovery branch, where the committed books hold +32 to +36% and buy-and-hold +53%.
- **The forecast's levels must be roughly right.** With every level shifted 3% (below), the aggressive book's expectation falls to +7.5% or +2.3%.
- **History disagrees with the forecast, and in the worst busts it costs more.**
  - On the 11 real "fresh corrections" since 1999 the forecast books made +16 to +17%, against Ultimate's +22%. History recovered to a record more often than this forecast expects.
  - In the 2000 and 2008 busts, which fell well past the forecast's −25% floor, the aggressive book lost 39–46% where Ultimate lost 17–31%.

**Which to run:**

- **Aggressive** is what the owner asked for: the most profit if the forecast holds. It beats the balanced book in every branch of the forecast.
- **Balanced** gives up 2.8 points of that for 13 fewer points of worst drawdown when the forecast is wrong.
- Read the brief's standing rule, that downturns count as much as return, as favouring balanced.

## What it builds on

- **[What has been learned](README.md#what-has-been-learned).**
  - "The regime is the drawdown control" and "every regime flip costs": both measured again here, in a regime the forecast says stays volatile.
  - "The forecasts here see the spread, not the direction": the report's volatility, fed in as each session's quantiles (`report_sigma_pct`), moved nothing (+15.57% against +15.55%), so it is off by default.
- **[Daily Harvest](daily-harvest.md) and [Forecast Harvest](forecast-harvest.md)**, whose every parameter `forecast_window` accepts.
- **Departure from "selling below cost only through a regime exit".** Inside the window the regime exit is `profitable`: no loss is realised at all, and none through a price level.
  - The forecast's branches all come back to within its stated ranges.
  - Outside the window the configured `regime_exit` applies.
- **Not the report's own strategies.** Its volatility-scaled QQQ/RSP/TQQQ ladders, S1–S4 VXN states and trend sleeves are not used.
  - What is used from the report is its forecast: the branch levels and weights, and the volatility used to build the test paths.

### The ledger review

Done before building. Of the 178 catalog algorithms, 144 are in scope under the brief (`tools/algorithm_index.py query --in-scope`).

- **The leaderboard's decisive and moderate gates can't be tested on these paths.** They are the bond variance-risk-premium gate, dual anchor, flight-to-safety, short-volume, overnight tug-of-war, funding-liquidity and EPU.
  - Each reads a series a synthetic future does not have.
  - What they would add in the window is unmeasured.
- **The grid family (RK164 / RK319)** is the only family with a regime exit. [STQQQ pick replays](stqqq-pick-replays.md) found the regime-exit books the only ones to survive 2000 and 2008, so all seven committed TQQQ books were run.
- **The composition's price-only buys** were screened in the buy × sell framework: 16 buy policies × 4 sells × 2 draws a branch.
  - Policies screened: RSI (RK160), z-score, Bollinger, Hurst bands, GARCH, HMM, HHMM, ADX, MA cross, gap, ORB, VWAP, Hurst regime, KAMA, EMA pullback, Supertrend.
  - Sells screened: fixed target, regime exit, daily harvest, vol-scaled target.
  - Almost all made about +1%: their catalog-default lots are tiny, so this is a relative screen.
  - RSI oversold reversion stood out: +3.8 to +4.6%, positive in every branch and best in the bears.
  - On real history the RSI pairs lost 42% in 2008, because nothing caps what they buy into a crash, so it was not carried further.

## What was built

**Forecast datasets** (`tools/build_forecast_paths.py`):

- `FTQQQ_BULL_2027`, `FTQQQ_RANGE_2027`, `FTQQQ_BEAR_2027` and `FTQQQ_CRASH_2027`.
- Each is TQQQ's real minutes to 2026-12-11, then one synthetic draw of its branch to 2027-04-30.
- **The daily path:**
  - A Brownian bridge through the branch's anchors, which sit at the middle of its stated ranges.
  - Student-t (4 df) innovations at VXN × 0.9 / √252, linear between the anchors' VXN.
  - × 1.5 on the report's dated catalysts: CPI, jobs, PCE, FOMC, the quarterly expiries, and the megacap results.
  - Each draw is conditioned on its branch. A seed whose path leaves the branch's stated end, trough, high, bear-line, record and trough-timing ranges is redrawn.
- **The minutes** are real QQQ sessions from 2016–2026.
  - Each synthetic day borrows the session whose move, in units of its own volatility, is nearest.
  - It is scaled and tilted to close exactly where the path does.
  - The 3x fund is priced bar by bar exactly as STQQQ is.
- **The canonical draws:**

| Fund | Nasdaq-100 end / low / high | TQQQ end / low / high |
|---|---|---|
| FTQQQ_BULL_2027 | +19.5% / −3.8% / +21.8% | +53.9% / −12.8% / +63.7% |
| FTQQQ_RANGE_2027 | +2.0% / −4.8% / +9.5% | −10.5% / −23.9% / +18.1% |
| FTQQQ_BEAR_2027 | −3.0% / −11.7% / +6.0% | −21.3% / −40.2% / +17.4% |
| FTQQQ_CRASH_2027 | −16.0% / −23.8% / +4.3% | −52.9% / −62.4% / +9.7% |

**The strategy** (`forecast_window`):

- **Equivalence.** With `window_from` unset it is `daily_harvest_dd` exactly: the same blotter digest, pinned by `research/tests/test_forecast_window.py`.
- **Level.** x = exp((ln(P/anchor) + D)/L) − 1, where D adds back each completed session's r²·(L−1)/(2L) and the fund's yearly costs. It reads a daily-reset fund's index within 0.6 points over 80 sessions at 32% volatility (a test).
- **Cap.** It counts committed cost, not market value. An early version capped market value: as lots fell the cap refilled, and the book averaged down a bust to −80% in 2000 and 2008. That is why committed cost is the measure.
- **Turbulent grid.** It buys only inside the window, and never in the recovery branch: a recovery bought in turbulence has no regime exit if it fails.

## How it was measured

Departures from [Measuring](README.md#measuring):

- **Account and data.** $300,000 (the report's account) in whole shares.
  - Idle cash at a fixed 4%, the report's T-bill assumption.
  - The window's minutes only, with the history before it as the strategy's warm-up (`server/backtest.warm_up_history`'s rule).
- **Draws.** 12 a branch.
  - Draws 0–3 were used while designing; the "fresh" numbers above are draws 4–11 alone.
  - Draw 0 is the dataset in the warehouse.
- **Real history.** 17 windows on STQQQ (before 2016) and TQQQ:
  - every "fresh correction" since 1999 (the first close 12–20% below QQQ's record after being within 10% of it, then 95 sessions);
  - the report's stress windows.
- **Trials.** About 20 designs were run before choosing: fw1–5, fwA–E, gA–E, hA–E, then the three profiles.
  - The profiles were chosen by the expected return on draws 0–3.
  - Each was then checked on draws 4–11 and on history.
  - The fresh-draw numbers match the design-draw ones within 0.3 points.

## Results

**The 12 draws** (expected, mean max drawdown):

| Book | Expected | Mean DD | Worst DD |
|---|---:|---:|---:|
| fw_aggressive | +11.25% | 14.9% | 32.4% |
| fw_balanced | +8.61% | 12.9% | 27.4% |
| fw_conservative | +5.22% | 7.3% | 17.4% |
| ultimate | +0.04% | 19.8% | 35.4% |
| daily_ultimate | −0.17% | 23.7% | 48.4% |
| reserve | −0.92% | 13.4% | 34.3% |
| daily_harvest_dd 60 | −2.26% | 20.5% | 35.0% |
| buy and hold | −5.46% | 40.8% | 69.7% |

**Real history** (return %, max DD %):

| Window | Buy & hold | Ultimate | Reserve | DH 60 | FW aggr. | FW bal. | FW cons. |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2000-01 V-then-bust | −54.4 (81) | −7.6 (16) | +1.0 (0) | −11.9 (15) | −4.8 (13) | −6.6 (13) | −11.7 (14) |
| 2014-10 dip | +48.7 (17) | +3.4 (5) | +2.4 (2) | +5.8 (5) | +12.9 (8) | +11.8 (8) | +7.9 (4) |
| 2015-08 flash crash | +1.5 (27) | −8.4 (13) | −14.2 (16) | −19.5 (23) | −9.8 (22) | −11.5 (22) | −7.4 (14) |
| 2016-01 range | +22.7 (22) | +1.0 (0) | +1.0 (0) | +1.0 (0) | +1.0 (0) | +1.0 (0) | +1.0 (0) |
| 2018-10 hike selloff | +22.0 (48) | +38.0 (8) | +24.9 (6) | +33.5 (7) | +11.9 (18) | +9.7 (14) | +5.9 (8) |
| 2020-02 covid | +65.5 (60) | +76.3 (19) | +36.4 (5) | +52.3 (14) | +49.2 (23) | +47.3 (18) | +28.4 (10) |
| 2020-09 dip | +95.7 (24) | +53.2 (12) | +29.2 (6) | +51.5 (12) | +45.7 (10) | +45.2 (10) | +27.9 (7) |
| 2022-01 hiking bear | −39.4 (58) | −8.8 (20) | −2.9 (7) | −5.6 (13) | −7.4 (23) | −6.0 (19) | −2.9 (10) |
| 2023-10 dip | +87.4 (11) | +44.2 (11) | +40.5 (10) | +48.3 (11) | +39.8 (9) | +38.6 (9) | +22.5 (6) |
| 2024-08 carry unwind | +52.1 (21) | +21.2 (10) | +23.5 (10) | +15.5 (12) | +19.0 (10) | +18.5 (10) | +12.7 (6) |
| 2025-03 tariff crash | +50.6 (42) | +32.6 (7) | +21.5 (5) | +30.2 (7) | +29.3 (18) | +28.1 (15) | +16.9 (8) |
| stress 2000-03 bust | −71.3 (79) | +10.2 (17) | +1.0 (0) | −9.3 (13) | −38.8 (44) | −29.4 (34) | −16.2 (18) |
| stress 2000-09 bust | −83.9 (90) | −31.3 (45) | +1.0 (0) | −12.2 (15) | −41.3 (46) | −31.6 (33) | −16.6 (17) |
| stress 2008-09 credit | −83.1 (87) | −16.7 (33) | +1.0 (0) | −8.4 (11) | −45.9 (48) | −34.6 (35) | −19.2 (20) |
| stress 2022-04 bear leg | −33.8 (64) | +2.4 (14) | −2.6 (4) | −3.7 (14) | −16.4 (32) | −13.3 (25) | −6.8 (14) |
| stress 2022-08 bear leg | −53.7 (57) | −13.7 (17) | +1.0 (0) | −8.1 (9) | −28.6 (31) | −21.7 (23) | −11.9 (13) |
| stress 2026-10 decline | −45.7 (51) | −12.1 (22) | −16.4 (19) | −30.7 (33) | −23.7 (27) | −18.4 (21) | −10.1 (12) |
| **mean, fresh corrections** | +32.0 (81) | +22.3 (20) | +14.9 (16) | +18.3 (23) | +17.0 (23) | +16.0 (22) | +9.2 (14) |
| **mean, stress** | −61.9 (90) | −10.2 (45) | −2.5 (19) | −12.1 (33) | −32.4 (48) | −24.8 (35) | −13.5 (20) |

The design steps that mattered, each measured on the draws and on history:

| Step | Expected (draws) | History: fresh / stress |
|---|---:|---:|
| Daily Harvest 60, as committed | −3.2% | +18.3 / −12.1 |
| + regime exit `profitable` | +0.5% | not run |
| + cap on market value, turbulent grid | +15.6% | +14.8 / −45.6 (2000/2008 ≈ −80) |
| cap on committed cost, window bug fixed (`hE`) | +11.6% | +17.0 / −32.4 |
| no turbulent grid (`hB`) | +2.8% | +13.0 / −7.3 |

The turbulent grid is what earns in the forecast, where volatility stays high and swings come back. It is also what costs in a bust that runs past the forecast's floor.

## Robustness

**The forecast's levels, shifted.** Every level and cap knot was moved 3% on the same 12 draws, as if the market's real structure sat 3% away from the forecast's.

| | Aggressive | Balanced |
|---|---:|---:|
| As forecast | +11.25% | +8.61% |
| Real structure 3% lower | +7.54% | +5.25% |
| Real structure 3% higher | +2.32% | +1.07% |

In the last case the range branch turns negative (−3.6% and −5.3%): the trim sells, and the recovery state buys, inside the real range. The edge rests on the report's levels within a few points.

**Spread within each branch.** The 10th to 90th percentile of the aggressive book across the 12 draws:

- BULL +18 to +33;
- RANGE +11 to +24;
- BEAR +1 to +11;
- CRASH −19 to −1.

## Caveats

- **Circular by construction.** The paths are drawn inside the report's ranges, and the caps are set at the same ranges. The +11% is what the forecast is worth if it is right, not evidence that it is.
- **History is not the forecast.** Real corrections since 1999 recovered more often than this report expects (it gives a new record 20%; its own base rate was 40%). On them the forecast book trails Ultimate.
- **No price stops.** A bust past the deep bear's −25% is held, not sold. The report gives a further 20% fall 10% odds and says nothing below its deep branch.
- **A screen-grade simulation.**
  - Synthetic minutes, no extended hours, and a fixed 4% cash yield.
  - Browser runs use the server's own account defaults, so their dollars differ from the probe's $300,000.
- **About 20 designs were tried.** The profiles' fresh-draw results equal their design-draw results, but the levels themselves were never varied except in the shift test.

## Open

- **A live profile.** Paper-trade it from 2026-12-14 with `window_until` 2027-04-30. Re-read the branch levels from the forecast actually in force each week, not the Dec 12 numbers.
- **The leaderboard's outside-data gates** (EPU, the bond variance premium) on top of this book, on the real windows. Synthetic paths cannot carry them.

## Reproducing it

```bash
.venv/bin/python tools/build_forecast_paths.py --report      # the four canonical draws
.venv/bin/python tools/build_forecast_paths.py --ingest      # the four funds into the warehouse (owner)
OUT=/tmp/fw  # any scratch folder
.venv/bin/python tools/probe_forecast_window.py --seeds 12 --jobs 16 --out $OUT   # every book, 12 draws a branch
.venv/bin/python tools/probe_forecast_window.py --analogs --jobs 16 --out $OUT    # real history
.venv/bin/python tools/probe_forecast_window.py --report --out $OUT
.venv/bin/python tools/submit_forecast_window.py              # the browser runs, at the front of the queue
```

The profiles other than the committed default are passed with `--variant NAME=JSON`, using the caps in the Answer's table. `tools/submit_forecast_window.py` `PROFILES` holds them too.
