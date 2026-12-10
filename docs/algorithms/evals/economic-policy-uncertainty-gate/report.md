# Isolated evaluation: docs/algorithms/evals/economic-policy-uncertainty-gate/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: moderate** (the judge's verdict is final; see judge.md).

- skill +32 (median null percentile 66)
- breadth 38%, harm breadth 25%
- consistency across halves 69%
- robust min skill across parameter sets +8
- corrections: median excess vs buy-and-hold +2.01%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | +32 |
| Uplift vs null (median Calmar) | +0.012 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.005 / -0.4% / -1.2% |
| Corrections improved | 39 of 135 (median mean excess +2.0%) |
| Deflated Sharpe (median) | 1.00 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.93 | 8.9 | +38.2% | +35.5% | -83.9% | -81.7% | 0.45 | 0.43 | 0.40 | 76 | 6/15 |
| RSP | 2004-05-04…2026-12-03 | 0.93 | 9.4 | +11.3% | +10.3% | -45.2% | -59.9% | 0.25 | 0.17 | 0.15 | 100 | 5/15 |
| QQQ | 2000-03-10…2026-12-03 | 0.93 | 9.6 | +7.0% | +7.5% | -85.3% | -83.0% | 0.08 | 0.09 | 0.08 | 56 | 6/16 |
| SPY | 1994-01-31…2026-12-03 | 0.94 | 9.3 | +10.3% | +10.6% | -53.7% | -55.2% | 0.19 | 0.19 | 0.17 | 82 | 6/22 |
| IWM | 2001-05-31…2026-12-03 | 0.93 | 9.2 | +9.2% | +8.4% | -45.9% | -58.6% | 0.20 | 0.14 | 0.13 | 96 | 6/15 |
| TLT | 2003-08-01…2026-12-03 | 0.93 | 9.1 | +1.6% | +3.3% | -51.2% | -48.4% | 0.03 | 0.07 | 0.05 | 8 | 2/15 |
| GLD | 2005-11-21…2026-12-03 | 0.93 | 9.7 | +6.6% | +9.8% | -45.7% | -45.6% | 0.14 | 0.21 | 0.19 | 12 | 3/15 |
| AAPL | 1986-01-07…2026-12-03 | 0.94 | 9.3 | +20.7% | +22.9% | -86.5% | -81.8% | 0.24 | 0.28 | 0.24 | 46 | 5/22 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.89 | 11.9 | +30.9% | +35.5% | -79.8% | -81.7% | 0.39 | 0.43 | 0.38 | 54 | 8/15 |
| RSP | 2004-05-04…2026-12-03 | 0.88 | 13.5 | +9.5% | +10.3% | -42.2% | -59.9% | 0.22 | 0.17 | 0.14 | 94 | 7/15 |
| QQQ | 2000-03-10…2026-12-03 | 0.88 | 13.8 | +5.9% | +7.5% | -82.7% | -83.0% | 0.07 | 0.09 | 0.07 | 47 | 9/16 |
| SPY | 1994-01-31…2026-12-03 | 0.89 | 13.4 | +9.6% | +10.6% | -49.4% | -55.2% | 0.19 | 0.19 | 0.16 | 88 | 8/22 |
| IWM | 2001-05-31…2026-12-03 | 0.89 | 13.1 | +8.0% | +8.4% | -40.3% | -58.6% | 0.20 | 0.14 | 0.12 | 97 | 8/15 |
| TLT | 2003-08-01…2026-12-03 | 0.89 | 13.0 | +2.0% | +3.3% | -43.0% | -48.4% | 0.05 | 0.07 | 0.04 | 55 | 4/15 |
| GLD | 2005-11-21…2026-12-03 | 0.88 | 13.4 | +5.7% | +9.8% | -48.7% | -45.6% | 0.12 | 0.21 | 0.18 | 8 | 4/15 |
| AAPL | 1986-01-07…2026-12-03 | 0.90 | 13.5 | +19.9% | +22.9% | -89.4% | -81.8% | 0.22 | 0.28 | 0.23 | 43 | 5/22 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:epu: data/external/fred_USEPUINDXD.csv sha256:d454e52420394782 lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
