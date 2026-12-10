# Isolated evaluation: docs/algorithms/evals/geopolitical-risk-gate/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: harmful** (the judge's verdict is final; see judge.md).

- skill -80 (median null percentile 10)
- breadth 12%, harm breadth 62%
- consistency across halves 19%
- robust min skill across parameter sets -80
- corrections: median excess vs buy-and-hold +0.36%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | -80 |
| Uplift vs null (median Calmar) | -0.041 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.075 / -4.9% / +0.8% |
| Corrections improved | 54 of 135 (median mean excess +0.4%) |
| Deflated Sharpe (median) | 0.94 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.85 | 16.9 | +18.5% | +35.5% | -81.7% | -81.7% | 0.23 | 0.43 | 0.37 | 6 | 8/15 |
| RSP | 2004-05-04…2026-12-03 | 0.86 | 16.5 | +5.5% | +10.3% | -55.8% | -59.9% | 0.10 | 0.17 | 0.14 | 12 | 6/15 |
| QQQ | 2000-03-10…2026-12-03 | 0.86 | 15.7 | +1.1% | +7.5% | -86.6% | -83.0% | 0.01 | 0.09 | 0.07 | 0 | 7/16 |
| SPY | 1994-01-31…2026-12-03 | 0.86 | 15.1 | +5.9% | +10.6% | -53.8% | -55.2% | 0.11 | 0.19 | 0.15 | 6 | 9/22 |
| IWM | 2001-05-31…2026-12-03 | 0.86 | 15.9 | +3.5% | +8.4% | -52.6% | -58.6% | 0.07 | 0.14 | 0.11 | 9 | 7/15 |
| TLT | 2003-08-01…2026-12-03 | 0.86 | 16.0 | +3.0% | +3.3% | -38.9% | -48.4% | 0.08 | 0.07 | 0.04 | 92 | 4/15 |
| GLD | 2005-11-21…2026-12-03 | 0.85 | 16.9 | +7.0% | +9.8% | -45.4% | -45.6% | 0.15 | 0.21 | 0.17 | 40 | 5/15 |
| AAPL | 1986-01-10…2026-12-03 | 0.87 | 14.8 | +17.8% | +22.8% | -83.5% | -81.8% | 0.21 | 0.28 | 0.22 | 37 | 8/22 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.86 | 14.7 | +25.8% | +35.5% | -77.7% | -81.7% | 0.33 | 0.43 | 0.38 | 32 | 9/15 |
| RSP | 2004-05-04…2026-12-03 | 0.87 | 14.5 | +8.4% | +10.3% | -48.3% | -59.9% | 0.17 | 0.17 | 0.14 | 79 | 6/15 |
| QQQ | 2000-03-10…2026-12-03 | 0.87 | 13.6 | +3.0% | +7.5% | -88.5% | -83.0% | 0.03 | 0.09 | 0.08 | 2 | 9/16 |
| SPY | 1994-01-31…2026-12-03 | 0.87 | 13.7 | +7.7% | +10.6% | -56.8% | -55.2% | 0.13 | 0.19 | 0.16 | 20 | 11/22 |
| IWM | 2001-05-31…2026-12-03 | 0.87 | 13.8 | +5.8% | +8.4% | -48.5% | -58.6% | 0.12 | 0.14 | 0.12 | 49 | 8/15 |
| TLT | 2003-08-01…2026-12-03 | 0.88 | 14.1 | +1.9% | +3.3% | -40.5% | -48.4% | 0.05 | 0.07 | 0.04 | 55 | 3/15 |
| GLD | 2005-11-21…2026-12-03 | 0.87 | 15.0 | +7.1% | +9.8% | -49.2% | -45.6% | 0.14 | 0.21 | 0.18 | 26 | 4/15 |
| AAPL | 1986-01-10…2026-12-03 | 0.88 | 13.6 | +17.7% | +22.8% | -85.5% | -81.8% | 0.21 | 0.28 | 0.23 | 29 | 10/22 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.75 | 25.2 | +13.4% | +35.5% | -80.0% | -81.7% | 0.17 | 0.43 | 0.32 | 10 | 10/15 |
| RSP | 2004-05-04…2026-12-03 | 0.75 | 24.7 | +4.5% | +10.3% | -50.6% | -59.9% | 0.09 | 0.17 | 0.12 | 26 | 5/15 |
| QQQ | 2000-03-10…2026-12-03 | 0.76 | 23.0 | -0.7% | +7.5% | -88.7% | -83.0% | -0.01 | 0.09 | 0.06 | 0 | 9/16 |
| SPY | 1994-01-31…2026-12-03 | 0.76 | 22.4 | +3.7% | +10.6% | -58.4% | -55.2% | 0.06 | 0.19 | 0.13 | 2 | 9/22 |
| IWM | 2001-05-31…2026-12-03 | 0.75 | 23.3 | +2.6% | +8.4% | -50.5% | -58.6% | 0.05 | 0.14 | 0.10 | 16 | 7/15 |
| TLT | 2003-08-01…2026-12-03 | 0.76 | 24.1 | +3.3% | +3.3% | -45.0% | -48.4% | 0.07 | 0.07 | 0.02 | 90 | 4/15 |
| GLD | 2005-11-21…2026-12-03 | 0.75 | 24.9 | +6.8% | +9.8% | -38.4% | -45.6% | 0.18 | 0.21 | 0.15 | 66 | 5/15 |
| AAPL | 1986-01-10…2026-12-03 | 0.77 | 22.6 | +13.9% | +22.8% | -80.2% | -81.8% | 0.17 | 0.28 | 0.19 | 39 | 10/22 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:gpr: data/external/gpr_GPRD.csv sha256:b8df0b65a2eccd5d lag=0 sessions
- extra:gpr_threat: data/external/gpr_GPRD_THREAT.csv sha256:c6c4388e18678656 lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
