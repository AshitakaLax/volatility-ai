# Isolated evaluation: docs/algorithms/evals/yield-curve-inversion-conditioning/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: harmful** (the judge's verdict is final; see judge.md).

- skill -27 (median null percentile 36)
- breadth 12%, harm breadth 12%
- consistency across halves 50%
- robust min skill across parameter sets -27
- corrections: median excess vs buy-and-hold +1.80%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | -27 |
| Uplift vs null (median Calmar) | -0.008 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.034 / -2.1% / +0.0% |
| Corrections improved | 32 of 141 (median mean excess +1.8%) |
| Deflated Sharpe (median) | 0.99 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-02-16…2026-12-03 | 0.82 | 3.2 | +26.3% | +39.3% | -85.5% | -81.7% | 0.31 | 0.48 | 0.38 | 6 | 5/15 |
| RSP | 2003-05-05…2026-12-03 | 0.83 | 2.9 | +8.9% | +11.2% | -60.1% | -59.9% | 0.15 | 0.19 | 0.15 | 41 | 4/15 |
| QQQ | 1999-03-12…2026-12-03 | 0.84 | 2.7 | +8.0% | +10.4% | -74.4% | -83.0% | 0.11 | 0.13 | 0.10 | 58 | 6/22 |
| SPY | 1993-02-02…2026-12-03 | 0.87 | 2.4 | +8.7% | +10.6% | -55.2% | -55.2% | 0.16 | 0.19 | 0.17 | 30 | 5/22 |
| IWM | 2000-05-31…2026-12-03 | 0.83 | 2.8 | +6.6% | +8.3% | -60.9% | -58.6% | 0.11 | 0.14 | 0.12 | 32 | 4/15 |
| TLT | 2002-08-01…2026-12-03 | 0.84 | 2.8 | +2.8% | +3.4% | -43.4% | -48.4% | 0.07 | 0.07 | 0.06 | 67 | 2/15 |
| GLD | 2004-11-22…2026-12-03 | 0.82 | 3.1 | +6.3% | +9.7% | -45.6% | -45.6% | 0.14 | 0.21 | 0.18 | 22 | 0/15 |
| AAPL | 1982-01-07…2026-12-03 | 0.89 | 2.4 | +20.5% | +20.8% | -81.2% | -81.8% | 0.25 | 0.25 | 0.22 | 81 | 6/22 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-02-16…2026-12-03 | 0.87 | 0.6 | +32.9% | +39.3% | -79.1% | -81.7% | 0.42 | 0.48 | 0.41 | 57 | 2/15 |
| RSP | 2003-05-05…2026-12-03 | 0.87 | 1.4 | +9.1% | +11.2% | -59.9% | -59.9% | 0.15 | 0.19 | 0.16 | 34 | 2/15 |
| QQQ | 1999-03-12…2026-12-03 | 0.85 | 1.4 | +9.5% | +10.4% | -70.6% | -83.0% | 0.13 | 0.13 | 0.10 | 76 | 4/22 |
| SPY | 1993-02-02…2026-12-03 | 0.88 | 1.4 | +8.8% | +10.6% | -55.2% | -55.2% | 0.16 | 0.19 | 0.17 | 34 | 4/22 |
| IWM | 2000-05-31…2026-12-03 | 0.86 | 1.4 | +6.4% | +8.3% | -61.0% | -58.6% | 0.11 | 0.14 | 0.12 | 28 | 2/15 |
| TLT | 2002-08-01…2026-12-03 | 0.87 | 1.4 | +3.7% | +3.4% | -41.0% | -48.4% | 0.09 | 0.07 | 0.06 | 86 | 1/15 |
| GLD | 2004-11-22…2026-12-03 | 0.86 | 1.5 | +8.0% | +9.7% | -45.6% | -45.6% | 0.18 | 0.21 | 0.18 | 41 | 1/15 |
| AAPL | 1980-12-16…2026-12-03 | 0.86 | 1.8 | +20.7% | +19.6% | -81.8% | -81.8% | 0.25 | 0.24 | 0.19 | 94 | 4/22 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:t10y3m: data/external/fred_T10Y3M.csv sha256:a259bbd78c1257aa lag=0 sessions
- extra:t10y2y: data/external/fred_T10Y2Y.csv sha256:60829a060e8e8bb5 lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
