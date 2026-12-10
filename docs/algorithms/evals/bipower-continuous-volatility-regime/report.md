# Isolated evaluation: docs/algorithms/evals/bipower-continuous-volatility-regime/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: negligible** (the judge's verdict is final; see judge.md).

- skill -22 (median null percentile 39)
- breadth 12%, harm breadth 12%
- consistency across halves 56%
- robust min skill across parameter sets -22
- corrections: median excess vs buy-and-hold +8.86%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | -22 |
| Uplift vs null (median Calmar) | -0.039 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.205 / -9.3% / +6.7% |
| Corrections improved | 82 of 104 (median mean excess +8.9%) |
| Deflated Sharpe (median) | 0.88 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2016-06-10…2026-12-03 | 0.52 | 15.0 | +22.0% | +36.6% | -75.1% | -81.7% | 0.29 | 0.45 | 0.24 | 62 | 13/13 |
| RSP | 2016-06-10…2026-12-03 | 0.52 | 15.0 | +2.4% | +11.8% | -27.8% | -39.0% | 0.09 | 0.30 | 0.16 | 24 | 10/13 |
| QQQ | 2016-06-10…2026-12-03 | 0.52 | 15.0 | +9.2% | +19.7% | -34.2% | -35.1% | 0.27 | 0.56 | 0.30 | 40 | 13/13 |
| SPY | 2016-06-10…2026-12-03 | 0.52 | 15.0 | +5.4% | +14.5% | -26.9% | -33.7% | 0.20 | 0.43 | 0.24 | 40 | 11/13 |
| IWM | 2016-06-10…2026-12-03 | 0.52 | 15.0 | +1.8% | +9.9% | -37.9% | -41.1% | 0.05 | 0.24 | 0.11 | 29 | 10/13 |
| TLT | 2016-06-10…2026-12-03 | 0.52 | 15.0 | -1.7% | -2.1% | -30.3% | -48.4% | -0.06 | -0.04 | -0.05 | 39 | 6/13 |
| GLD | 2016-06-10…2026-12-03 | 0.52 | 15.0 | +0.7% | +10.4% | -26.8% | -34.9% | 0.03 | 0.30 | 0.18 | 4 | 7/13 |
| AAPL | 2016-06-10…2026-12-03 | 0.52 | 15.0 | +21.8% | +29.8% | -36.7% | -38.5% | 0.59 | 0.77 | 0.38 | 84 | 12/13 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2016-06-10…2026-12-03 | 0.53 | 15.0 | +21.8% | +36.6% | -72.3% | -81.7% | 0.30 | 0.45 | 0.24 | 60 | 13/13 |
| RSP | 2016-06-10…2026-12-03 | 0.53 | 15.0 | +3.6% | +11.8% | -27.6% | -39.0% | 0.13 | 0.30 | 0.16 | 39 | 10/13 |
| QQQ | 2016-06-10…2026-12-03 | 0.53 | 15.0 | +9.1% | +19.7% | -31.9% | -35.1% | 0.29 | 0.56 | 0.31 | 47 | 12/13 |
| SPY | 2016-06-10…2026-12-03 | 0.53 | 15.0 | +5.8% | +14.5% | -26.6% | -33.7% | 0.22 | 0.43 | 0.24 | 46 | 11/13 |
| IWM | 2016-06-10…2026-12-03 | 0.53 | 15.0 | +3.3% | +9.9% | -33.4% | -41.1% | 0.10 | 0.24 | 0.11 | 45 | 10/13 |
| TLT | 2016-06-10…2026-12-03 | 0.53 | 15.0 | -1.0% | -2.1% | -26.3% | -48.4% | -0.04 | -0.04 | -0.05 | 57 | 6/13 |
| GLD | 2016-06-10…2026-12-03 | 0.53 | 15.0 | +0.4% | +10.4% | -24.0% | -34.9% | 0.02 | 0.30 | 0.18 | 5 | 7/13 |
| AAPL | 2016-06-10…2026-12-03 | 0.53 | 15.0 | +21.8% | +29.8% | -33.1% | -38.5% | 0.66 | 0.77 | 0.40 | 90 | 12/13 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:qqq_bv: data/derived/market_state/qqq_bv.csv sha256:6661f18a39e7c3a2 lag=0 sessions
- extra:qqq_rv: data/derived/market_state/qqq_rv.csv sha256:450a89bfd30fa3db lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
