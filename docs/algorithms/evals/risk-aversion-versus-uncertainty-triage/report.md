# Isolated evaluation: docs/algorithms/evals/risk-aversion-versus-uncertainty-triage/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: marginal** (the judge's verdict is final; see judge.md).

- skill +34 (median null percentile 67)
- breadth 0%, harm breadth 0%
- consistency across halves 50%
- robust min skill across parameter sets -5
- corrections: median excess vs buy-and-hold +3.53%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | +34 |
| Uplift vs null (median Calmar) | +0.020 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.035 / -3.9% / +11.3% |
| Corrections improved | 59 of 135 (median mean excess +3.5%) |
| Deflated Sharpe (median) | 0.96 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.79 | 17.0 | +19.9% | +35.5% | -77.5% | -81.7% | 0.26 | 0.43 | 0.32 | 29 | 9/15 |
| RSP | 2004-05-04…2026-12-03 | 0.75 | 17.9 | +6.2% | +10.3% | -37.0% | -59.9% | 0.17 | 0.17 | 0.12 | 73 | 6/15 |
| QQQ | 2000-03-10…2026-12-03 | 0.74 | 17.0 | +5.1% | +7.5% | -63.2% | -83.0% | 0.08 | 0.09 | 0.06 | 68 | 9/16 |
| SPY | 1994-01-31…2026-12-03 | 0.75 | 18.9 | +6.6% | +10.6% | -41.7% | -55.2% | 0.16 | 0.19 | 0.13 | 70 | 8/22 |
| IWM | 2001-05-31…2026-12-03 | 0.76 | 17.0 | +5.1% | +8.4% | -42.8% | -58.6% | 0.12 | 0.14 | 0.10 | 67 | 7/15 |
| TLT | 2003-08-01…2026-12-03 | 0.76 | 17.3 | +1.3% | +3.3% | -39.4% | -48.4% | 0.03 | 0.07 | 0.04 | 40 | 5/15 |
| GLD | 2005-11-21…2026-12-03 | 0.75 | 18.4 | +5.0% | +9.8% | -42.7% | -45.6% | 0.12 | 0.21 | 0.15 | 24 | 5/15 |
| AAPL | 1987-06-03…2026-12-03 | 0.76 | 18.3 | +16.2% | +19.9% | -81.6% | -81.8% | 0.20 | 0.24 | 0.16 | 66 | 10/22 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.85 | 6.1 | +29.9% | +35.5% | -73.7% | -81.7% | 0.41 | 0.43 | 0.36 | 71 | 6/15 |
| RSP | 2004-05-04…2026-12-03 | 0.82 | 8.5 | +8.3% | +10.3% | -39.3% | -59.9% | 0.21 | 0.17 | 0.14 | 88 | 5/15 |
| QQQ | 2000-03-10…2026-12-03 | 0.81 | 9.4 | +7.7% | +7.5% | -65.1% | -83.0% | 0.12 | 0.09 | 0.07 | 90 | 7/16 |
| SPY | 1994-01-31…2026-12-03 | 0.82 | 8.6 | +8.3% | +10.6% | -46.3% | -55.2% | 0.18 | 0.19 | 0.15 | 74 | 6/22 |
| IWM | 2001-05-31…2026-12-03 | 0.83 | 8.7 | +6.3% | +8.4% | -44.9% | -58.6% | 0.14 | 0.14 | 0.11 | 73 | 5/15 |
| TLT | 2003-08-01…2026-12-03 | 0.82 | 8.2 | +2.2% | +3.3% | -36.8% | -48.4% | 0.06 | 0.07 | 0.05 | 70 | 2/15 |
| GLD | 2005-11-21…2026-12-03 | 0.82 | 8.5 | +6.1% | +9.8% | -43.4% | -45.6% | 0.14 | 0.21 | 0.17 | 23 | 2/15 |
| AAPL | 1987-06-03…2026-12-03 | 0.82 | 9.1 | +17.9% | +19.9% | -88.4% | -81.8% | 0.20 | 0.24 | 0.19 | 58 | 7/22 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-03-16…2026-12-03 | 0.55 | 22.6 | +25.4% | +37.7% | -70.9% | -81.7% | 0.36 | 0.46 | 0.26 | 78 | 15/15 |
| RSP | 2003-06-03…2026-12-03 | 0.54 | 23.9 | +4.0% | +10.8% | -41.9% | -59.9% | 0.10 | 0.18 | 0.10 | 49 | 12/15 |
| QQQ | 1999-04-12…2026-12-03 | 0.53 | 24.8 | +3.6% | +10.1% | -74.5% | -83.0% | 0.05 | 0.12 | 0.07 | 38 | 19/21 |
| SPY | 1993-03-03…2026-12-03 | 0.53 | 25.6 | +2.7% | +10.6% | -57.2% | -55.2% | 0.05 | 0.19 | 0.09 | 14 | 18/22 |
| IWM | 2000-06-28…2026-12-03 | 0.54 | 24.3 | +2.5% | +8.0% | -48.1% | -58.6% | 0.05 | 0.14 | 0.06 | 46 | 13/15 |
| TLT | 2002-08-29…2026-12-03 | 0.55 | 24.3 | +0.0% | +3.2% | -39.1% | -48.4% | 0.00 | 0.07 | 0.01 | 38 | 5/15 |
| GLD | 2004-12-21…2026-12-03 | 0.54 | 23.5 | +4.3% | +9.8% | -25.9% | -45.6% | 0.16 | 0.21 | 0.10 | 78 | 8/15 |
| AAPL | 1986-07-02…2026-12-03 | 0.53 | 26.2 | +12.9% | +21.8% | -75.8% | -81.8% | 0.17 | 0.27 | 0.12 | 72 | 16/22 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:bex_ra: data/external/bex_RA.csv sha256:040d1eb6ed76008e lag=0 sessions
- extra:bex_unc: data/external/bex_UNC.csv sha256:68b19e8643138637 lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
