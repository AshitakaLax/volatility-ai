# Isolated evaluation: docs/algorithms/evals/high-volume-return-premium/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: harmful** (the judge's verdict is final; see judge.md).

- skill -40 (median null percentile 30)
- breadth 0%, harm breadth 38%
- consistency across halves 38%
- robust min skill across parameter sets -80
- corrections: median excess vs buy-and-hold +8.01%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | -40 |
| Uplift vs null (median Calmar) | -0.043 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.135 / -7.9% / +13.1% |
| Corrections improved | 105 of 135 (median mean excess +8.0%) |
| Deflated Sharpe (median) | 0.45 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-04-28…2026-12-03 | 0.28 | 10.7 | +9.8% | +36.9% | -83.2% | -81.7% | 0.12 | 0.45 | 0.16 | 39 | 15/15 |
| RSP | 2003-07-16…2026-12-03 | 0.30 | 11.0 | +1.0% | +10.8% | -41.2% | -59.9% | 0.02 | 0.18 | 0.07 | 20 | 11/15 |
| QQQ | 1999-05-24…2026-12-03 | 0.33 | 11.6 | +2.8% | +10.4% | -69.3% | -83.0% | 0.04 | 0.13 | 0.05 | 45 | 18/20 |
| SPY | 1999-05-24…2026-12-03 | 0.33 | 11.6 | +2.5% | +8.3% | -33.3% | -55.2% | 0.08 | 0.15 | 0.05 | 66 | 18/20 |
| IWM | 2000-08-10…2026-12-03 | 0.32 | 11.3 | -0.1% | +8.1% | -41.1% | -58.6% | -0.00 | 0.14 | 0.04 | 16 | 15/15 |
| TLT | 2002-10-11…2026-12-03 | 0.31 | 11.2 | -1.8% | +3.0% | -37.2% | -48.4% | -0.05 | 0.06 | 0.01 | 1 | 5/15 |
| GLD | 2005-02-03…2026-12-03 | 0.30 | 10.9 | +3.1% | +10.1% | -32.9% | -45.6% | 0.09 | 0.22 | 0.08 | 60 | 8/15 |
| AAPL | 1999-05-24…2026-12-03 | 0.33 | 11.6 | +5.0% | +28.8% | -78.0% | -81.8% | 0.06 | 0.35 | 0.13 | 18 | 15/20 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-04-28…2026-12-03 | 1.02 | 31.6 | +35.0% | +36.9% | -82.2% | -81.7% | 0.43 | 0.45 | 0.44 | 21 | 4/15 |
| RSP | 2003-07-16…2026-12-03 | 1.02 | 30.9 | +10.4% | +10.8% | -61.1% | -59.9% | 0.17 | 0.18 | 0.17 | 38 | 5/15 |
| QQQ | 1999-05-24…2026-12-03 | 1.02 | 30.9 | +11.1% | +10.4% | -81.1% | -83.0% | 0.14 | 0.13 | 0.12 | 100 | 6/20 |
| SPY | 1999-05-24…2026-12-03 | 1.02 | 30.9 | +8.5% | +8.3% | -55.9% | -55.2% | 0.15 | 0.15 | 0.14 | 94 | 8/20 |
| IWM | 2000-08-10…2026-12-03 | 1.02 | 30.8 | +8.1% | +8.1% | -59.9% | -58.6% | 0.13 | 0.14 | 0.13 | 78 | 7/15 |
| TLT | 2002-10-11…2026-12-03 | 1.02 | 30.5 | +2.7% | +3.0% | -49.7% | -48.4% | 0.06 | 0.06 | 0.05 | 66 | 8/15 |
| GLD | 2005-02-03…2026-12-03 | 1.02 | 30.8 | +9.6% | +10.1% | -48.3% | -45.6% | 0.20 | 0.22 | 0.21 | 20 | 8/15 |
| AAPL | 1999-05-24…2026-12-03 | 1.02 | 30.9 | +29.9% | +28.8% | -80.3% | -81.8% | 0.37 | 0.35 | 0.35 | 98 | 7/20 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-05-04…2026-12-03 | 0.20 | 7.2 | -3.0% | +36.7% | -82.3% | -81.7% | -0.04 | 0.45 | 0.10 | 6 | 15/15 |
| RSP | 2003-07-22…2026-12-03 | 0.19 | 6.8 | +0.0% | +10.9% | -42.5% | -59.9% | 0.00 | 0.18 | 0.06 | 13 | 11/15 |
| QQQ | 1999-05-28…2026-12-03 | 0.20 | 7.3 | -2.6% | +10.5% | -74.1% | -83.0% | -0.03 | 0.13 | 0.03 | 2 | 18/20 |
| SPY | 1999-05-28…2026-12-03 | 0.20 | 7.3 | -0.6% | +8.4% | -45.1% | -55.2% | -0.01 | 0.15 | 0.04 | 7 | 18/20 |
| IWM | 2000-08-16…2026-12-03 | 0.20 | 7.2 | -0.9% | +8.1% | -48.5% | -58.6% | -0.02 | 0.14 | 0.03 | 12 | 14/15 |
| TLT | 2002-10-17…2026-12-03 | 0.19 | 6.8 | -0.1% | +3.2% | -28.6% | -48.4% | -0.00 | 0.07 | 0.01 | 31 | 5/15 |
| GLD | 2005-02-09…2026-12-03 | 0.19 | 6.9 | +0.9% | +10.2% | -29.8% | -45.6% | 0.03 | 0.22 | 0.06 | 35 | 6/15 |
| AAPL | 1999-05-28…2026-12-03 | 0.20 | 7.3 | -1.6% | +28.9% | -76.1% | -81.8% | -0.02 | 0.35 | 0.10 | 1 | 15/20 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:qqq: data/external/yahoo_QQQ.csv sha256:439d53299567b374 lag=0 sessions
- extra:qqq_yvolume: data/derived/market_state/qqq_yvolume.csv sha256:4174e8488394dd6c lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
