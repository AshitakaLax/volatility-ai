# Isolated evaluation: docs/algorithms/evals/dual-anchor-52-week-and-historical-high/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: strong** (the judge's verdict is final; see judge.md).

- skill +59 (median null percentile 80)
- breadth 50%, harm breadth 0%
- consistency across halves 94%
- robust min skill across parameter sets +40
- corrections: median excess vs buy-and-hold +2.12%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | +59 |
| Uplift vs null (median Calmar) | +0.047 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.011 / -1.1% / +0.2% |
| Corrections improved | 103 of 126 (median mean excess +2.1%) |
| Deflated Sharpe (median) | 0.99 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-11…2026-12-03 | 0.60 | 39.7 | +29.4% | +35.6% | -81.8% | -81.7% | 0.36 | 0.44 | 0.23 | 82 | 15/15 |
| RSP | 2004-05-03…2026-12-03 | 0.69 | 36.7 | +9.6% | +10.3% | -59.0% | -59.9% | 0.16 | 0.17 | 0.11 | 78 | 11/15 |
| QQQ | 2000-03-09…2026-12-03 | 0.92 | 21.4 | +7.1% | +7.7% | -82.1% | -83.0% | 0.09 | 0.09 | 0.06 | 70 | 17/17 |
| SPY | 2000-03-09…2026-12-03 | 0.92 | 21.4 | +8.0% | +8.4% | -57.2% | -55.2% | 0.14 | 0.15 | 0.10 | 85 | 15/17 |
| IWM | 2001-05-30…2026-12-03 | 0.89 | 22.9 | +9.4% | +8.3% | -61.1% | -58.6% | 0.15 | 0.14 | 0.10 | 84 | 12/15 |
| TLT | 2003-07-31…2026-12-03 | 0.69 | 37.8 | +1.6% | +3.2% | -55.6% | -48.4% | 0.03 | 0.07 | 0.02 | 57 | 9/15 |
| GLD | 2005-11-18…2026-12-03 | 0.67 | 36.2 | +8.4% | +9.8% | -36.7% | -45.6% | 0.23 | 0.21 | 0.12 | 92 | 11/15 |
| AAPL | 2000-03-09…2026-12-03 | 0.92 | 21.4 | +23.0% | +24.9% | -81.3% | -81.8% | 0.28 | 0.30 | 0.24 | 74 | 13/17 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-11…2026-12-03 | 0.92 | 2.3 | +30.8% | +35.6% | -64.0% | -81.7% | 0.48 | 0.44 | 0.40 | 90 | 4/15 |
| RSP | 2004-05-03…2026-12-03 | 0.88 | 2.7 | +8.9% | +10.3% | -29.0% | -59.9% | 0.31 | 0.17 | 0.15 | 94 | 4/15 |
| QQQ | 2000-03-09…2026-12-03 | 0.79 | 2.6 | +9.6% | +7.7% | -34.3% | -83.0% | 0.28 | 0.09 | 0.06 | 97 | 5/17 |
| SPY | 2000-03-09…2026-12-03 | 0.79 | 2.6 | +8.6% | +8.4% | -26.0% | -55.2% | 0.33 | 0.15 | 0.11 | 98 | 5/17 |
| IWM | 2001-05-30…2026-12-03 | 0.82 | 2.5 | +7.6% | +8.3% | -35.4% | -58.6% | 0.22 | 0.14 | 0.12 | 95 | 3/15 |
| TLT | 2003-07-31…2026-12-03 | 0.88 | 2.6 | +3.9% | +3.2% | -40.8% | -48.4% | 0.09 | 0.07 | 0.06 | 88 | 2/15 |
| GLD | 2005-11-18…2026-12-03 | 0.87 | 2.7 | +8.8% | +9.8% | -45.2% | -45.6% | 0.20 | 0.21 | 0.19 | 57 | 3/15 |
| AAPL | 2000-03-09…2026-12-03 | 0.79 | 2.6 | +25.8% | +24.9% | -45.9% | -81.8% | 0.56 | 0.30 | 0.24 | 97 | 5/17 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-02-16…2026-12-03 | 0.55 | 20.8 | +26.5% | +39.3% | -78.7% | -81.7% | 0.34 | 0.48 | 0.29 | 62 | 15/15 |
| RSP | 2003-05-05…2026-12-03 | 0.63 | 19.3 | +10.0% | +11.2% | -57.6% | -59.9% | 0.17 | 0.19 | 0.11 | 82 | 12/15 |
| QQQ | 1999-03-12…2026-12-03 | 0.80 | 10.3 | +8.3% | +10.4% | -81.8% | -83.0% | 0.10 | 0.13 | 0.09 | 62 | 22/22 |
| SPY | 1993-02-02…2026-12-03 | 0.84 | 8.5 | +10.0% | +10.6% | -55.2% | -55.2% | 0.18 | 0.19 | 0.15 | 78 | 22/22 |
| IWM | 2000-05-31…2026-12-03 | 0.79 | 10.3 | +8.8% | +8.3% | -58.6% | -58.6% | 0.15 | 0.14 | 0.10 | 86 | 13/15 |
| TLT | 2002-08-01…2026-12-03 | 0.63 | 19.3 | +1.0% | +3.4% | -52.7% | -48.4% | 0.02 | 0.07 | 0.03 | 40 | 7/15 |
| GLD | 2004-11-22…2026-12-03 | 0.62 | 18.7 | +7.8% | +9.7% | -33.0% | -45.6% | 0.24 | 0.21 | 0.12 | 92 | 10/15 |
| AAPL | 1980-12-16…2026-12-03 | 0.88 | 6.2 | +14.9% | +19.6% | -81.2% | -81.8% | 0.18 | 0.24 | 0.20 | 26 | 15/22 |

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

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
