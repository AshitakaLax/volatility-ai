# STQQQ: the engine's TQQQ picks on a simulated TQQQ back to 1999

2026-12-10 · Measured · `tools/build_stqqq.py`, `tools/replay_picks_on_stqqq.py`

## Question

Every TQQQ engine pick was chosen on 2016-2026, a window whose worst bear for
QQQ was 2022's. How do the same configurations do on a TQQQ that had also lived
through 2000-2002 and 2008?

## The asset

**STQQQ** is 3x QQQ, reset daily and built minute by minute:

- **Bars:** pre-market and regular bars are referenced to the previous close,
  post-market bars to the same day's close.
- **Costs:** TQQQ's 0.84% expense ratio, plus 2x the 3-month bill rate (FRED
  DTB3, point in time), plus a spread of 1.48% a year calibrated so STQQQ's
  2016-2026 growth matches TQQQ's.
- **Anchor:** scaled so its 2016-01-04 09:30 open equals TQQQ's (2.109), so the
  two start that day at the same price.
- **Fit:** against TQQQ, 2016-2026, daily-return correlation is 0.99953,
  tracking error 2.15% a year, and calendar-year returns are within 1.4 points.

| Span | QQQ bars it is built from |
|---|---|
| 2016-01-04 on | real 1-minute bars (the warehouse's QQQ; pre- and post-market when `data/alpaca_ext/QQQ_1min_ext.csv` is present) |
| 1999-03-10 to 2015-12-31 | **synthetic**: Yahoo's adjusted daily OHLC, each session filled with 390 minutes by a seeded Brownian bridge (seed 19990310), with no extended hours and no early closes |

It is in the warehouse as `STQQQ`: an asset row flagged simulated, and the
Parquet lake. It appears on the backtest page's fund list
(`tools/export_ui_data.py` `KNOWN_DATA`). It is **not** refreshed daily; re-run
`tools/build_stqqq.py --ingest` to extend it.

STQQQ's own path is the point of the exercise:

| Episode | STQQQ max drawdown |
|---|---:|
| 2000-03 to 2002-12 | -99.95% (241.8 to 0.116; never regained) |
| 2007-10 to 2009-03 | -94.6% |
| 2020-02 to 2020-04 | -69.9% |
| 2021-11 to 2022-12 | -81.5% |

Buy and hold from 1999-03-10 returns about 1.2% a year.

## Method

`server/history_query.picks("TQQQ")` lists 904 picks: each run's top-ranked
configuration. Each pick was rebuilt from its stored request with only the fund
changed to STQQQ and the window set to its whole history; its parameters, grid
step, target, fill model, no-loss and cash-yield settings were left as stored.

That gives 837 distinct configurations. Each ran once through
`server/backtest.run_backtest`, the server's own path, so each is a sweep
`server-<id>-STQQQ` in the warehouse's `sim` tables. One row per pick is in
`market_data.stqqq_pick_replays`, with the TQQQ and STQQQ metrics side by side.

## Results

| | |
|---|---|
| Picks | 904 (837 configurations, none failed) |
| Median max drawdown | **30.3%** on STQQQ, against 1.7% for the same picks on TQQQ |
| Drawdown of 90% or more | **179** picks |
| Drawdown of 20% or less | 331, mostly configurations that barely trade (CAGR around 1%) |
| Median CAGR | 1.2% |
| CAGR rank correlation, TQQQ against STQQQ | about 0.25 |

By model, ranked by median return over drawdown:

| Model | Picks | Median CAGR | Median max DD | Picks with DD of 90% or more |
|---|---:|---:|---:|---:|
| ultimate_ursp | 1 | 17.4% | 49.1% | 0 |
| daily_harvest_dd | 4 | 14.7% | 39.3% | 0 |
| ultimate | 6 | 10.9% | 55.2% | 0 |
| bell_curve | 10 | 1.1% | 1.6% | 0 |
| daily_ultimate | 15 | 4.2% | 59.9% | 0 |
| bayesian_dual_scale | 12 | 2.2% | 30.0% | 4 |
| rsi | 5 | 1.3% | 16.1% | 1 |
| fixed | 51 | 1.8% | 30.3% | 2 |
| composed | 764 | 1.2% | 30.8% | 138 |
| hf_entry_gated | 13 | 1.5% | 99.98% | 13 |
| hf_local_reference | 22 | 0.03% | 99.95% | 20 |

## What it shows

- **Only the books with a regime exit survive the old bears.** In the Ultimate
  family and `daily_harvest_dd`, no pick passes a 90% drawdown.
- **The grid books without an exit are wiped out.** Through 2000-2002 the no-loss
  guard kept them buying into a fund that lost 99.95% and never recovered. The
  `hf_*` picks were wiped out almost every time.
- **A 2016-2026 ranking says little about 1999-2026.** The rank correlation is
  about 0.25: the selection has never seen a bear like 2000-2002.

## Caveats

- **1999-2015 is synthetic.** Daily ranges are real; the minute path inside each
  day is not. Every run warns of single-minute moves above 15% in 2000 (the
  largest +26.6% on 2000-04-04). That is plausible for a 3x fund on QQQ's most
  violent days, but the bridge overstates intraday swings there. Intraday-trigger
  books are the most exposed to this.
- **No extended hours before 2016**, and after 2016 only when the Alpaca file is
  present.
- **The picks are each run's top configuration**, so the TQQQ column is in-sample
  by construction.

## Reproducing it

```bash
.venv/bin/python tools/build_stqqq.py --ingest
.venv/bin/python tools/replay_picks_on_stqqq.py --jobs 40
.venv/bin/python tools/replay_picks_on_stqqq.py --rerun-missing --jobs 4   # if the warehouse was busy
```

## Next

The buy x sell matrix on STQQQ, with the backtest page's Monte Carlo grid
(`tools/sweep_composed.py --fund STQQQ --monte-carlo 3`), queued as web runs. Its
results will be added here.
