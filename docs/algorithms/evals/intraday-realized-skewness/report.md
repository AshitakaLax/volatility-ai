# Isolated evaluation: docs/algorithms/evals/intraday-realized-skewness/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: harmful** (the judge's verdict is final; see judge.md).

- skill -25 (median null percentile 38)
- breadth 38%, harm breadth 12%
- consistency across halves 56%
- robust min skill across parameter sets -39
- corrections: median excess vs buy-and-hold +2.28%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | -25 |
| Uplift vs null (median Calmar) | -0.016 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.072 / -3.9% / -0.5% |
| Corrections improved | 42 of 104 (median mean excess +2.3%) |
| Deflated Sharpe (median) | 0.98 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2017-01-11…2026-12-03 | 0.84 | 29.1 | +27.2% | +35.0% | -83.5% | -81.7% | 0.33 | 0.43 | 0.34 | 44 | 7/13 |
| RSP | 2017-01-11…2026-12-03 | 0.84 | 29.1 | +12.1% | +11.6% | -24.5% | -39.0% | 0.49 | 0.30 | 0.23 | 98 | 5/13 |
| QQQ | 2017-01-11…2026-12-03 | 0.84 | 29.1 | +14.3% | +19.6% | -39.0% | -35.1% | 0.37 | 0.56 | 0.43 | 30 | 7/13 |
| SPY | 2017-01-11…2026-12-03 | 0.84 | 29.1 | +12.4% | +14.5% | -25.0% | -33.7% | 0.50 | 0.43 | 0.34 | 90 | 7/13 |
| IWM | 2017-01-11…2026-12-03 | 0.84 | 29.1 | +12.3% | +8.8% | -30.4% | -41.1% | 0.41 | 0.21 | 0.15 | 98 | 5/13 |
| TLT | 2017-01-11…2026-12-03 | 0.84 | 29.1 | -3.8% | -1.4% | -55.2% | -48.4% | -0.07 | -0.03 | -0.05 | 25 | 1/13 |
| GLD | 2017-01-11…2026-12-03 | 0.84 | 29.1 | +3.0% | +11.9% | -35.9% | -34.9% | 0.08 | 0.34 | 0.26 | 1 | 3/13 |
| AAPL | 2017-01-11…2026-12-03 | 0.84 | 29.1 | +19.4% | +29.3% | -38.6% | -38.5% | 0.50 | 0.76 | 0.59 | 26 | 7/13 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2017-01-05…2026-12-03 | 0.84 | 66.5 | +32.4% | +35.7% | -72.6% | -81.7% | 0.45 | 0.44 | 0.31 | 80 | 8/13 |
| RSP | 2017-01-05…2026-12-03 | 0.84 | 66.5 | +7.3% | +11.6% | -39.4% | -39.0% | 0.19 | 0.30 | 0.17 | 60 | 6/13 |
| QQQ | 2017-01-05…2026-12-03 | 0.84 | 66.5 | +14.9% | +19.8% | -31.7% | -35.1% | 0.47 | 0.56 | 0.35 | 82 | 8/13 |
| SPY | 2017-01-05…2026-12-03 | 0.84 | 66.5 | +9.9% | +14.4% | -33.7% | -33.7% | 0.29 | 0.43 | 0.26 | 64 | 6/13 |
| IWM | 2017-01-05…2026-12-03 | 0.84 | 66.5 | +4.9% | +8.6% | -44.4% | -41.1% | 0.11 | 0.21 | 0.08 | 64 | 8/13 |
| TLT | 2017-01-05…2026-12-03 | 0.84 | 66.5 | -5.1% | -1.2% | -58.6% | -48.4% | -0.09 | -0.03 | -0.08 | 44 | 3/13 |
| GLD | 2017-01-05…2026-12-03 | 0.84 | 66.5 | +8.5% | +12.1% | -36.6% | -34.9% | 0.23 | 0.35 | 0.19 | 68 | 7/13 |
| AAPL | 2017-01-05…2026-12-03 | 0.84 | 66.5 | +21.8% | +29.6% | -36.6% | -38.5% | 0.60 | 0.77 | 0.53 | 68 | 5/13 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2017-01-11…2026-12-03 | 0.89 | 21.2 | +21.3% | +35.0% | -86.2% | -81.7% | 0.25 | 0.43 | 0.38 | 13 | 5/13 |
| RSP | 2017-01-11…2026-12-03 | 0.89 | 21.2 | +9.9% | +11.6% | -32.8% | -39.0% | 0.30 | 0.30 | 0.25 | 69 | 4/13 |
| QQQ | 2017-01-11…2026-12-03 | 0.89 | 21.2 | +13.6% | +19.6% | -41.8% | -35.1% | 0.32 | 0.56 | 0.48 | 6 | 5/13 |
| SPY | 2017-01-11…2026-12-03 | 0.89 | 21.2 | +10.9% | +14.5% | -28.2% | -33.7% | 0.39 | 0.43 | 0.37 | 60 | 5/13 |
| IWM | 2017-01-11…2026-12-03 | 0.89 | 21.2 | +8.8% | +8.8% | -32.9% | -41.1% | 0.27 | 0.21 | 0.16 | 88 | 4/13 |
| TLT | 2017-01-11…2026-12-03 | 0.89 | 21.2 | -2.6% | -1.4% | -54.1% | -48.4% | -0.05 | -0.03 | -0.05 | 48 | 2/13 |
| GLD | 2017-01-11…2026-12-03 | 0.89 | 21.2 | +4.8% | +11.9% | -35.1% | -34.9% | 0.14 | 0.34 | 0.28 | 1 | 4/13 |
| AAPL | 2017-01-11…2026-12-03 | 0.89 | 21.2 | +20.1% | +29.3% | -39.6% | -38.5% | 0.51 | 0.76 | 0.65 | 10 | 4/13 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:qqq_n: data/derived/market_state/qqq_n.csv sha256:6f73e1d485d6eea4 lag=0 sessions
- extra:qqq_s3: data/derived/market_state/qqq_s3.csv sha256:b62b46cf7febdf05 lag=0 sessions
- extra:qqq_rv: data/derived/market_state/qqq_rv.csv sha256:450a89bfd30fa3db lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
