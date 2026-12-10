# Isolated evaluation: docs/algorithms/evals/stock-bond-correlation-regime/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: harmful** (the judge's verdict is final; see judge.md).

- skill -60 (median null percentile 20)
- breadth 0%, harm breadth 50%
- consistency across halves 31%
- robust min skill across parameter sets -60
- corrections: median excess vs buy-and-hold -0.12%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | -60 |
| Uplift vs null (median Calmar) | -0.007 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.013 / -0.7% / +0.0% |
| Corrections improved | 12 of 120 (median mean excess -0.1%) |
| Deflated Sharpe (median) | 1.00 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-05-17…2026-12-03 | 0.98 | 2.7 | +33.6% | +38.5% | -80.6% | -81.7% | 0.42 | 0.47 | 0.46 | 9 | 2/15 |
| RSP | 2003-08-04…2026-12-03 | 0.99 | 2.0 | +10.2% | +10.8% | -59.9% | -59.9% | 0.17 | 0.18 | 0.17 | 29 | 2/15 |
| QQQ | 2002-10-30…2026-12-03 | 0.99 | 1.9 | +14.7% | +15.7% | -53.4% | -53.4% | 0.28 | 0.29 | 0.29 | 12 | 2/15 |
| SPY | 2002-10-30…2026-12-03 | 0.99 | 1.9 | +10.4% | +11.2% | -55.2% | -55.2% | 0.19 | 0.20 | 0.20 | 10 | 2/15 |
| IWM | 2002-10-30…2026-12-03 | 0.99 | 1.9 | +9.9% | +10.2% | -58.6% | -58.6% | 0.17 | 0.17 | 0.17 | 50 | 2/15 |
| TLT | 2002-10-30…2026-12-03 | 0.99 | 1.9 | +2.9% | +3.2% | -47.9% | -48.4% | 0.06 | 0.07 | 0.06 | 38 | 1/15 |
| GLD | 2005-02-23…2026-12-03 | 0.99 | 2.0 | +8.6% | +10.0% | -45.6% | -45.6% | 0.19 | 0.22 | 0.21 | 8 | 0/15 |
| AAPL | 2002-10-30…2026-12-03 | 0.99 | 1.9 | +35.0% | +35.5% | -60.9% | -60.9% | 0.57 | 0.58 | 0.57 | 56 | 1/15 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-03-17…2026-12-03 | 0.97 | 5.2 | +33.2% | +37.5% | -69.9% | -81.7% | 0.47 | 0.46 | 0.43 | 82 | 4/15 |
| RSP | 2003-06-04…2026-12-03 | 0.97 | 4.3 | +10.4% | +10.8% | -59.9% | -59.9% | 0.17 | 0.18 | 0.17 | 54 | 4/15 |
| QQQ | 2002-08-30…2026-12-03 | 0.97 | 4.2 | +14.7% | +15.6% | -53.4% | -53.4% | 0.27 | 0.29 | 0.28 | 43 | 4/15 |
| SPY | 2002-08-30…2026-12-03 | 0.97 | 4.2 | +10.3% | +11.0% | -55.2% | -55.2% | 0.19 | 0.20 | 0.19 | 44 | 4/15 |
| IWM | 2002-08-30…2026-12-03 | 0.97 | 4.2 | +9.9% | +9.8% | -58.6% | -58.6% | 0.17 | 0.17 | 0.16 | 69 | 4/15 |
| TLT | 2002-08-30…2026-12-03 | 0.97 | 4.2 | +2.8% | +3.2% | -49.2% | -48.4% | 0.06 | 0.07 | 0.06 | 44 | 2/15 |
| GLD | 2004-12-22…2026-12-03 | 0.97 | 4.4 | +9.1% | +9.8% | -45.6% | -45.6% | 0.20 | 0.22 | 0.20 | 44 | 2/15 |
| AAPL | 2002-08-30…2026-12-03 | 0.97 | 4.2 | +34.5% | +35.5% | -60.9% | -60.9% | 0.57 | 0.58 | 0.56 | 60 | 5/15 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-05-17…2026-12-03 | 0.83 | 12.2 | +34.6% | +38.5% | -69.9% | -81.7% | 0.49 | 0.47 | 0.38 | 90 | 8/15 |
| RSP | 2003-08-04…2026-12-03 | 0.86 | 10.8 | +8.6% | +10.8% | -59.9% | -59.9% | 0.14 | 0.18 | 0.15 | 44 | 3/15 |
| QQQ | 2002-10-30…2026-12-03 | 0.86 | 10.5 | +13.3% | +15.7% | -53.4% | -53.4% | 0.25 | 0.29 | 0.25 | 46 | 8/15 |
| SPY | 2002-10-30…2026-12-03 | 0.86 | 10.5 | +9.1% | +11.2% | -55.2% | -55.2% | 0.17 | 0.20 | 0.17 | 40 | 8/15 |
| IWM | 2002-10-30…2026-12-03 | 0.86 | 10.5 | +7.8% | +10.2% | -59.0% | -58.6% | 0.13 | 0.17 | 0.15 | 34 | 5/15 |
| TLT | 2002-10-30…2026-12-03 | 0.86 | 10.5 | +2.2% | +3.2% | -47.2% | -48.4% | 0.05 | 0.07 | 0.05 | 48 | 2/15 |
| GLD | 2005-02-23…2026-12-03 | 0.85 | 11.0 | +8.8% | +10.0% | -44.3% | -45.6% | 0.20 | 0.22 | 0.17 | 70 | 7/15 |
| AAPL | 2002-10-30…2026-12-03 | 0.86 | 10.5 | +33.8% | +35.5% | -60.9% | -60.9% | 0.56 | 0.58 | 0.50 | 74 | 5/15 |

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
- extra:tlt: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
