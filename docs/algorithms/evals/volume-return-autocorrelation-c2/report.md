# Isolated evaluation: docs/algorithms/evals/volume-return-autocorrelation-c2/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: harmful** (the judge's verdict is final; see judge.md).

- skill -85 (median null percentile 8)
- breadth 12%, harm breadth 62%
- consistency across halves 31%
- robust min skill across parameter sets -88
- corrections: median excess vs buy-and-hold -0.10%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | -85 |
| Uplift vs null (median Calmar) | -0.027 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.046 / -2.5% / -1.1% |
| Corrections improved | 52 of 132 (median mean excess -0.1%) |
| Deflated Sharpe (median) | 0.98 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-08-12…2026-12-03 | 0.96 | 14.9 | +30.7% | +40.3% | -83.5% | -81.7% | 0.37 | 0.49 | 0.46 | 4 | 8/15 |
| RSP | 2003-10-29…2026-12-03 | 0.96 | 15.6 | +8.9% | +10.5% | -59.9% | -59.9% | 0.15 | 0.18 | 0.15 | 40 | 8/15 |
| QQQ | 1999-09-08…2026-12-03 | 0.96 | 14.9 | +5.7% | +9.8% | -86.3% | -83.0% | 0.07 | 0.12 | 0.10 | 0 | 7/19 |
| SPY | 1999-09-08…2026-12-03 | 0.96 | 14.9 | +5.8% | +8.3% | -58.2% | -55.2% | 0.10 | 0.15 | 0.13 | 4 | 8/19 |
| IWM | 2000-11-24…2026-12-03 | 0.96 | 14.9 | +6.1% | +8.6% | -57.7% | -58.6% | 0.11 | 0.15 | 0.13 | 11 | 6/15 |
| TLT | 2003-01-29…2026-12-03 | 0.96 | 15.8 | +2.8% | +3.1% | -48.8% | -48.4% | 0.06 | 0.06 | 0.04 | 84 | 6/15 |
| GLD | 2005-05-20…2026-12-03 | 0.96 | 15.2 | +9.4% | +10.3% | -45.7% | -45.6% | 0.20 | 0.23 | 0.19 | 70 | 5/15 |
| AAPL | 1999-09-08…2026-12-03 | 0.96 | 14.9 | +21.2% | +26.6% | -86.2% | -81.8% | 0.25 | 0.32 | 0.29 | 2 | 4/19 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-10-07…2026-12-03 | 0.95 | 17.7 | +30.6% | +38.8% | -81.2% | -81.7% | 0.38 | 0.47 | 0.43 | 20 | 9/15 |
| RSP | 2003-12-24…2026-12-03 | 0.95 | 17.7 | +7.5% | +10.3% | -67.0% | -59.9% | 0.11 | 0.17 | 0.15 | 0 | 9/15 |
| QQQ | 1999-11-02…2026-12-03 | 0.95 | 17.0 | +6.2% | +9.7% | -84.8% | -83.0% | 0.07 | 0.12 | 0.10 | 2 | 9/19 |
| SPY | 1999-11-02…2026-12-03 | 0.95 | 17.0 | +5.7% | +8.4% | -64.1% | -55.2% | 0.09 | 0.15 | 0.13 | 3 | 10/19 |
| IWM | 2001-01-23…2026-12-03 | 0.95 | 17.4 | +5.3% | +8.3% | -65.5% | -58.6% | 0.08 | 0.14 | 0.12 | 4 | 8/15 |
| TLT | 2003-03-26…2026-12-03 | 0.95 | 18.1 | +2.7% | +3.1% | -48.0% | -48.4% | 0.06 | 0.06 | 0.04 | 85 | 4/15 |
| GLD | 2005-07-18…2026-12-03 | 0.95 | 17.0 | +10.0% | +10.3% | -47.2% | -45.6% | 0.21 | 0.23 | 0.19 | 76 | 3/15 |
| AAPL | 1999-11-02…2026-12-03 | 0.95 | 17.0 | +20.8% | +26.7% | -81.7% | -81.8% | 0.25 | 0.33 | 0.29 | 8 | 8/19 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-08-12…2026-12-03 | 1.02 | 26.2 | +37.1% | +40.3% | -82.9% | -81.7% | 0.45 | 0.49 | 0.49 | 3 | 4/15 |
| RSP | 2003-10-29…2026-12-03 | 1.02 | 23.8 | +9.9% | +10.5% | -60.5% | -59.9% | 0.16 | 0.18 | 0.17 | 21 | 4/15 |
| QQQ | 1999-09-08…2026-12-03 | 1.02 | 24.6 | +9.9% | +9.8% | -81.9% | -83.0% | 0.12 | 0.12 | 0.12 | 89 | 6/19 |
| SPY | 1999-09-08…2026-12-03 | 1.02 | 24.6 | +8.1% | +8.3% | -54.8% | -55.2% | 0.15 | 0.15 | 0.14 | 67 | 7/19 |
| IWM | 2000-11-24…2026-12-03 | 1.02 | 23.7 | +7.9% | +8.6% | -59.2% | -58.6% | 0.13 | 0.15 | 0.14 | 21 | 6/15 |
| TLT | 2003-01-29…2026-12-03 | 1.02 | 23.3 | +3.1% | +3.1% | -49.1% | -48.4% | 0.06 | 0.06 | 0.06 | 91 | 8/15 |
| GLD | 2005-05-20…2026-12-03 | 1.02 | 24.4 | +10.0% | +10.3% | -47.2% | -45.6% | 0.21 | 0.23 | 0.22 | 38 | 6/15 |
| AAPL | 1999-09-08…2026-12-03 | 1.02 | 24.6 | +26.9% | +26.6% | -81.1% | -81.8% | 0.33 | 0.32 | 0.32 | 79 | 6/19 |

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
