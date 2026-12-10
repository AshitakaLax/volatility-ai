# Isolated evaluation: docs/algorithms/evals/option-expiration-calendar/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: harmful** (the judge's verdict is final; see judge.md).

- skill -48 (median null percentile 26)
- breadth 0%, harm breadth 38%
- consistency across halves 19%
- robust min skill across parameter sets -48
- corrections: median excess vs buy-and-hold -0.12%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | -48 |
| Uplift vs null (median Calmar) | -0.021 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.050 / -2.6% / -2.5% |
| Corrections improved | 60 of 141 (median mean excess -0.1%) |
| Deflated Sharpe (median) | 0.99 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-02-16…2026-12-03 | 0.95 | 24.1 | +32.9% | +39.3% | -83.6% | -81.7% | 0.39 | 0.48 | 0.43 | 29 | 8/15 |
| RSP | 2003-05-05…2026-12-03 | 0.95 | 24.0 | +8.2% | +11.2% | -62.6% | -59.9% | 0.13 | 0.19 | 0.16 | 12 | 4/15 |
| QQQ | 1999-03-12…2026-12-03 | 0.95 | 24.1 | +9.1% | +10.4% | -76.1% | -83.0% | 0.12 | 0.13 | 0.11 | 76 | 11/22 |
| SPY | 1993-02-02…2026-12-03 | 0.95 | 24.0 | +8.3% | +10.6% | -58.2% | -55.2% | 0.14 | 0.19 | 0.16 | 22 | 10/22 |
| IWM | 2000-05-31…2026-12-03 | 0.95 | 24.0 | +5.6% | +8.3% | -61.9% | -58.6% | 0.09 | 0.14 | 0.12 | 15 | 5/15 |
| TLT | 2002-08-01…2026-12-03 | 0.95 | 24.0 | +0.8% | +3.4% | -52.9% | -48.4% | 0.01 | 0.07 | 0.04 | 6 | 5/15 |
| GLD | 2004-11-22…2026-12-03 | 0.95 | 24.1 | +8.1% | +9.7% | -47.9% | -45.6% | 0.17 | 0.21 | 0.17 | 47 | 8/15 |
| AAPL | 1980-12-16…2026-12-03 | 0.95 | 24.0 | +16.0% | +19.6% | -82.5% | -81.8% | 0.19 | 0.24 | 0.20 | 32 | 9/22 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-02-16…2026-12-03 | 0.95 | 24.1 | +29.5% | +39.3% | -81.4% | -81.7% | 0.36 | 0.48 | 0.45 | 6 | 6/15 |
| RSP | 2003-05-05…2026-12-03 | 0.95 | 24.0 | +9.9% | +11.2% | -58.5% | -59.9% | 0.17 | 0.19 | 0.16 | 66 | 8/15 |
| QQQ | 1999-03-12…2026-12-03 | 0.95 | 24.1 | +8.8% | +10.4% | -81.6% | -83.0% | 0.11 | 0.13 | 0.10 | 60 | 11/22 |
| SPY | 1993-02-02…2026-12-03 | 0.95 | 24.0 | +8.9% | +10.6% | -55.9% | -55.2% | 0.16 | 0.19 | 0.16 | 46 | 12/22 |
| IWM | 2000-05-31…2026-12-03 | 0.95 | 24.0 | +6.6% | +8.3% | -58.4% | -58.6% | 0.11 | 0.14 | 0.11 | 44 | 8/15 |
| TLT | 2002-08-01…2026-12-03 | 0.95 | 24.0 | +2.7% | +3.4% | -45.4% | -48.4% | 0.06 | 0.07 | 0.04 | 85 | 9/15 |
| GLD | 2004-11-22…2026-12-03 | 0.95 | 24.0 | +6.6% | +9.7% | -47.1% | -45.6% | 0.14 | 0.21 | 0.17 | 12 | 4/15 |
| AAPL | 1980-12-16…2026-12-03 | 0.95 | 24.0 | +15.8% | +19.6% | -84.0% | -81.8% | 0.19 | 0.24 | 0.20 | 22 | 13/22 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-02-16…2026-12-03 | 0.98 | 8.0 | +34.0% | +39.3% | -83.3% | -81.7% | 0.41 | 0.48 | 0.46 | 5 | 2/15 |
| RSP | 2003-05-05…2026-12-03 | 0.98 | 8.0 | +10.2% | +11.2% | -58.9% | -59.9% | 0.17 | 0.19 | 0.18 | 40 | 4/15 |
| QQQ | 1999-03-12…2026-12-03 | 0.98 | 8.0 | +9.7% | +10.4% | -80.8% | -83.0% | 0.12 | 0.13 | 0.12 | 56 | 3/22 |
| SPY | 1993-02-02…2026-12-03 | 0.98 | 8.0 | +10.0% | +10.6% | -54.0% | -55.2% | 0.18 | 0.19 | 0.18 | 54 | 2/22 |
| IWM | 2000-05-31…2026-12-03 | 0.98 | 8.0 | +7.5% | +8.3% | -57.2% | -58.6% | 0.13 | 0.14 | 0.13 | 46 | 3/15 |
| TLT | 2002-08-01…2026-12-03 | 0.98 | 8.0 | +2.8% | +3.4% | -48.2% | -48.4% | 0.06 | 0.07 | 0.06 | 46 | 4/15 |
| GLD | 2004-11-22…2026-12-03 | 0.98 | 8.0 | +8.8% | +9.7% | -47.5% | -45.6% | 0.19 | 0.21 | 0.20 | 24 | 5/15 |
| AAPL | 1980-12-16…2026-12-03 | 0.98 | 8.0 | +18.3% | +19.6% | -81.5% | -81.8% | 0.22 | 0.24 | 0.23 | 42 | 2/22 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
