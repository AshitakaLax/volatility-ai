# Isolated evaluation: docs/algorithms/evals/bond-variance-risk-premium-gate/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: decisive** (the judge's verdict is final; see judge.md).

- skill +94 (median null percentile 97)
- breadth 75%, harm breadth 0%
- consistency across halves 81%
- robust min skill across parameter sets +76
- corrections: median excess vs buy-and-hold +4.08%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | +94 |
| Uplift vs null (median Calmar) | +0.142 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | +0.091 / -0.8% / +19.1% |
| Corrections improved | 83 of 120 (median mean excess +4.1%) |
| Deflated Sharpe (median) | 1.00 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-03-16…2026-12-03 | 0.82 | 18.6 | +34.7% | +37.1% | -64.9% | -81.7% | 0.53 | 0.45 | 0.37 | 90 | 13/15 |
| RSP | 2004-06-03…2026-12-03 | 0.83 | 15.8 | +10.0% | +10.3% | -35.3% | -59.9% | 0.28 | 0.17 | 0.13 | 99 | 10/15 |
| QQQ | 2003-11-14…2026-12-03 | 0.83 | 16.3 | +13.5% | +14.4% | -26.2% | -53.4% | 0.52 | 0.27 | 0.22 | 100 | 13/15 |
| SPY | 2003-11-14…2026-12-03 | 0.83 | 16.3 | +10.0% | +10.8% | -35.6% | -55.2% | 0.28 | 0.20 | 0.15 | 96 | 13/15 |
| IWM | 2003-11-14…2026-12-03 | 0.83 | 16.3 | +8.6% | +8.8% | -34.9% | -58.6% | 0.25 | 0.15 | 0.11 | 98 | 12/15 |
| TLT | 2003-11-14…2026-12-03 | 0.83 | 16.3 | +2.4% | +3.1% | -40.9% | -48.4% | 0.06 | 0.06 | 0.04 | 78 | 6/15 |
| GLD | 2005-12-21…2026-12-03 | 0.82 | 16.7 | +5.6% | +9.7% | -43.0% | -45.6% | 0.13 | 0.21 | 0.16 | 32 | 7/15 |
| AAPL | 2003-11-14…2026-12-03 | 0.83 | 16.3 | +33.5% | +35.2% | -42.3% | -60.9% | 0.79 | 0.58 | 0.46 | 99 | 9/15 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-03-16…2026-12-03 | 0.73 | 21.2 | +37.3% | +37.1% | -50.3% | -81.7% | 0.74 | 0.45 | 0.33 | 99 | 14/15 |
| RSP | 2004-06-03…2026-12-03 | 0.75 | 18.6 | +10.0% | +10.3% | -33.9% | -59.9% | 0.29 | 0.17 | 0.13 | 99 | 12/15 |
| QQQ | 2003-11-14…2026-12-03 | 0.74 | 19.3 | +13.6% | +14.4% | -22.5% | -53.4% | 0.60 | 0.27 | 0.21 | 100 | 14/15 |
| SPY | 2003-11-14…2026-12-03 | 0.74 | 19.3 | +10.2% | +10.8% | -31.3% | -55.2% | 0.33 | 0.20 | 0.14 | 99 | 13/15 |
| IWM | 2003-11-14…2026-12-03 | 0.74 | 19.3 | +8.3% | +8.8% | -35.8% | -58.6% | 0.23 | 0.15 | 0.10 | 96 | 14/15 |
| TLT | 2003-11-14…2026-12-03 | 0.74 | 19.3 | +1.1% | +3.1% | -39.3% | -48.4% | 0.03 | 0.06 | 0.03 | 44 | 6/15 |
| GLD | 2005-12-21…2026-12-03 | 0.73 | 19.3 | +5.3% | +9.7% | -42.2% | -45.6% | 0.13 | 0.21 | 0.13 | 46 | 7/15 |
| AAPL | 2003-11-14…2026-12-03 | 0.74 | 19.3 | +34.6% | +35.2% | -39.7% | -60.9% | 0.87 | 0.58 | 0.42 | 100 | 9/15 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.81 | 11.9 | +24.9% | +35.5% | -69.2% | -81.7% | 0.36 | 0.43 | 0.34 | 57 | 7/15 |
| RSP | 2004-05-04…2026-12-03 | 0.81 | 10.5 | +8.8% | +10.3% | -37.9% | -59.9% | 0.23 | 0.17 | 0.13 | 92 | 6/15 |
| QQQ | 2003-11-14…2026-12-03 | 0.82 | 10.5 | +12.1% | +14.4% | -29.4% | -53.4% | 0.41 | 0.27 | 0.22 | 98 | 7/15 |
| SPY | 2003-11-14…2026-12-03 | 0.82 | 10.5 | +9.0% | +10.8% | -38.8% | -55.2% | 0.23 | 0.20 | 0.16 | 86 | 7/15 |
| IWM | 2003-11-14…2026-12-03 | 0.82 | 10.5 | +7.6% | +8.8% | -40.2% | -58.6% | 0.19 | 0.15 | 0.11 | 90 | 6/15 |
| TLT | 2003-11-14…2026-12-03 | 0.82 | 10.5 | +2.5% | +3.1% | -35.8% | -48.4% | 0.07 | 0.06 | 0.05 | 80 | 4/15 |
| GLD | 2005-11-21…2026-12-03 | 0.80 | 11.1 | +6.9% | +9.8% | -38.9% | -45.6% | 0.18 | 0.21 | 0.16 | 57 | 6/15 |
| AAPL | 2003-11-14…2026-12-03 | 0.82 | 10.5 | +31.3% | +35.2% | -43.8% | -60.9% | 0.71 | 0.58 | 0.46 | 96 | 7/15 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:move: data/external/yahoo_MOVE.csv sha256:da85609cd00c5aad lag=0 sessions
- extra:tlt: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
