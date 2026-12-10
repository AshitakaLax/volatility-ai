# Isolated evaluation: docs/algorithms/evals/max-lottery-return-gate/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: negligible** (the judge's verdict is final; see judge.md).

- skill +0 (median null percentile 50)
- breadth 12%, harm breadth 0%
- consistency across halves 62%
- robust min skill across parameter sets -4
- corrections: median excess vs buy-and-hold +2.97%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | +0 |
| Uplift vs null (median Calmar) | +0.000 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.027 / -1.9% / +1.9% |
| Corrections improved | 57 of 120 (median mean excess +3.0%) |
| Deflated Sharpe (median) | 0.99 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-03-16…2026-12-03 | 0.83 | 3.6 | +34.2% | +37.1% | -62.8% | -81.7% | 0.55 | 0.45 | 0.37 | 91 | 9/15 |
| RSP | 2004-06-03…2026-12-03 | 0.83 | 3.4 | +7.8% | +10.3% | -58.2% | -59.9% | 0.13 | 0.17 | 0.14 | 39 | 7/15 |
| QQQ | 2000-04-10…2026-12-03 | 0.85 | 3.1 | +6.3% | +7.9% | -78.7% | -81.2% | 0.08 | 0.10 | 0.08 | 46 | 8/15 |
| SPY | 2000-04-10…2026-12-03 | 0.85 | 3.1 | +5.9% | +8.0% | -55.5% | -55.2% | 0.11 | 0.15 | 0.12 | 27 | 8/15 |
| IWM | 2001-06-29…2026-12-03 | 0.85 | 3.1 | +6.9% | +8.4% | -56.5% | -58.6% | 0.12 | 0.14 | 0.12 | 50 | 7/15 |
| TLT | 2003-09-02…2026-12-03 | 0.84 | 3.3 | +1.8% | +3.2% | -35.0% | -48.4% | 0.05 | 0.07 | 0.05 | 51 | 3/15 |
| GLD | 2005-12-21…2026-12-03 | 0.83 | 3.6 | +8.0% | +9.7% | -44.3% | -45.6% | 0.18 | 0.21 | 0.18 | 51 | 7/15 |
| AAPL | 2000-04-10…2026-12-03 | 0.85 | 3.1 | +21.5% | +24.7% | -80.4% | -80.1% | 0.27 | 0.31 | 0.25 | 60 | 8/15 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-03-16…2026-12-03 | 0.83 | 5.4 | +37.0% | +37.1% | -61.3% | -81.7% | 0.60 | 0.45 | 0.37 | 94 | 8/15 |
| RSP | 2004-06-03…2026-12-03 | 0.83 | 5.4 | +9.2% | +10.3% | -50.6% | -59.9% | 0.18 | 0.17 | 0.14 | 81 | 7/15 |
| QQQ | 2000-04-10…2026-12-03 | 0.84 | 5.3 | +8.1% | +7.9% | -74.5% | -81.2% | 0.11 | 0.10 | 0.08 | 82 | 8/15 |
| SPY | 2000-04-10…2026-12-03 | 0.84 | 5.3 | +7.1% | +8.0% | -48.9% | -55.2% | 0.14 | 0.15 | 0.12 | 76 | 7/15 |
| IWM | 2001-06-29…2026-12-03 | 0.84 | 5.1 | +8.6% | +8.4% | -47.5% | -58.6% | 0.18 | 0.14 | 0.12 | 90 | 7/15 |
| TLT | 2003-09-02…2026-12-03 | 0.83 | 5.3 | +0.9% | +3.2% | -39.6% | -48.4% | 0.02 | 0.07 | 0.05 | 12 | 3/15 |
| GLD | 2005-12-21…2026-12-03 | 0.82 | 5.4 | +7.1% | +9.7% | -49.2% | -45.6% | 0.14 | 0.21 | 0.18 | 26 | 3/15 |
| AAPL | 2000-04-10…2026-12-03 | 0.84 | 5.3 | +19.1% | +24.7% | -81.9% | -80.1% | 0.23 | 0.31 | 0.25 | 40 | 7/15 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-03-16…2026-12-03 | 0.82 | 3.4 | +34.4% | +37.1% | -58.0% | -81.7% | 0.59 | 0.45 | 0.37 | 97 | 9/15 |
| RSP | 2004-06-03…2026-12-03 | 0.82 | 3.2 | +7.6% | +10.3% | -55.8% | -59.9% | 0.14 | 0.17 | 0.14 | 42 | 7/15 |
| QQQ | 2000-04-10…2026-12-03 | 0.84 | 3.0 | +6.4% | +7.9% | -78.2% | -81.2% | 0.08 | 0.10 | 0.08 | 48 | 9/15 |
| SPY | 2000-04-10…2026-12-03 | 0.84 | 3.0 | +6.0% | +8.0% | -53.3% | -55.2% | 0.11 | 0.15 | 0.12 | 38 | 7/15 |
| IWM | 2001-06-29…2026-12-03 | 0.84 | 3.0 | +6.9% | +8.4% | -53.3% | -58.6% | 0.13 | 0.14 | 0.12 | 56 | 7/15 |
| TLT | 2003-09-02…2026-12-03 | 0.83 | 3.1 | +1.5% | +3.2% | -33.5% | -48.4% | 0.04 | 0.07 | 0.05 | 38 | 3/15 |
| GLD | 2005-12-21…2026-12-03 | 0.81 | 3.4 | +8.1% | +9.7% | -45.4% | -45.6% | 0.18 | 0.21 | 0.18 | 48 | 6/15 |
| AAPL | 2000-04-10…2026-12-03 | 0.84 | 3.0 | +21.7% | +24.7% | -80.6% | -80.1% | 0.27 | 0.31 | 0.25 | 68 | 8/15 |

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
