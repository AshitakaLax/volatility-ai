# Isolated evaluation: docs/algorithms/evals/realized-semibeta-reentry/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: harmful** (the judge's verdict is final; see judge.md).

- skill -84 (median null percentile 8)
- breadth 0%, harm breadth 75%
- consistency across halves 19%
- robust min skill across parameter sets -84
- corrections: median excess vs buy-and-hold +5.41%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | -84 |
| Uplift vs null (median Calmar) | -0.137 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.301 / -11.0% / +0.2% |
| Corrections improved | 58 of 104 (median mean excess +5.4%) |
| Deflated Sharpe (median) | 0.35 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2017-02-03…2026-12-03 | 0.50 | 15.0 | -7.5% | +34.4% | -86.8% | -81.7% | -0.09 | 0.42 | 0.21 | 0 | 9/13 |
| RSP | 2017-02-03…2026-12-03 | 0.50 | 15.0 | +2.6% | +11.7% | -26.3% | -39.0% | 0.10 | 0.30 | 0.17 | 28 | 7/13 |
| QQQ | 2017-02-03…2026-12-03 | 0.50 | 15.0 | +0.8% | +19.5% | -44.5% | -35.1% | 0.02 | 0.55 | 0.30 | 0 | 9/13 |
| SPY | 2017-02-03…2026-12-03 | 0.50 | 15.0 | +1.7% | +14.5% | -32.2% | -33.7% | 0.05 | 0.43 | 0.23 | 4 | 9/13 |
| IWM | 2017-02-03…2026-12-03 | 0.50 | 15.0 | -0.3% | +8.9% | -42.2% | -41.1% | -0.01 | 0.22 | 0.09 | 12 | 8/13 |
| TLT | 2017-02-03…2026-12-03 | 0.50 | 15.0 | -3.6% | -1.2% | -45.7% | -48.4% | -0.08 | -0.02 | -0.04 | 14 | 3/13 |
| GLD | 2017-02-03…2026-12-03 | 0.50 | 15.0 | +6.1% | +11.7% | -26.4% | -34.9% | 0.23 | 0.34 | 0.22 | 52 | 5/13 |
| AAPL | 2017-02-03…2026-12-03 | 0.50 | 15.0 | +2.1% | +28.6% | -49.6% | -38.5% | 0.04 | 0.74 | 0.36 | 1 | 8/13 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2017-01-11…2026-12-03 | 0.52 | 38.3 | +3.6% | +35.0% | -61.8% | -81.7% | 0.06 | 0.43 | 0.18 | 20 | 10/13 |
| RSP | 2017-01-11…2026-12-03 | 0.52 | 38.3 | +4.6% | +11.6% | -17.2% | -39.0% | 0.27 | 0.30 | 0.12 | 80 | 9/13 |
| QQQ | 2017-01-11…2026-12-03 | 0.52 | 38.3 | +3.7% | +19.6% | -23.3% | -35.1% | 0.16 | 0.56 | 0.23 | 30 | 10/13 |
| SPY | 2017-01-11…2026-12-03 | 0.52 | 38.3 | +4.1% | +14.5% | -15.3% | -33.7% | 0.27 | 0.43 | 0.19 | 71 | 10/13 |
| IWM | 2017-01-11…2026-12-03 | 0.52 | 38.3 | +1.3% | +8.8% | -28.9% | -41.1% | 0.04 | 0.21 | 0.04 | 50 | 9/13 |
| TLT | 2017-01-11…2026-12-03 | 0.52 | 38.3 | -2.5% | -1.4% | -41.0% | -48.4% | -0.06 | -0.03 | -0.06 | 52 | 3/13 |
| GLD | 2017-01-11…2026-12-03 | 0.52 | 38.3 | +2.8% | +11.9% | -30.8% | -34.9% | 0.09 | 0.34 | 0.16 | 30 | 6/13 |
| AAPL | 2017-01-11…2026-12-03 | 0.52 | 38.3 | +11.3% | +29.3% | -29.6% | -38.5% | 0.38 | 0.76 | 0.31 | 69 | 8/13 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2017-02-03…2026-12-03 | 1.07 | 11.6 | +30.3% | +34.4% | -85.0% | -81.7% | 0.36 | 0.42 | 0.41 | 13 | 0/13 |
| RSP | 2017-02-03…2026-12-03 | 1.07 | 11.6 | +11.7% | +11.7% | -40.5% | -39.0% | 0.29 | 0.30 | 0.31 | 33 | 3/13 |
| QQQ | 2017-02-03…2026-12-03 | 1.07 | 11.6 | +19.2% | +19.5% | -38.5% | -35.1% | 0.50 | 0.55 | 0.55 | 16 | 1/13 |
| SPY | 2017-02-03…2026-12-03 | 1.07 | 11.6 | +14.6% | +14.5% | -35.2% | -33.7% | 0.41 | 0.43 | 0.44 | 30 | 1/13 |
| IWM | 2017-02-03…2026-12-03 | 1.07 | 11.6 | +7.9% | +8.9% | -44.5% | -41.1% | 0.18 | 0.22 | 0.21 | 16 | 1/13 |
| TLT | 2017-02-03…2026-12-03 | 1.07 | 11.6 | -2.1% | -1.2% | -52.5% | -48.4% | -0.04 | -0.02 | -0.03 | 9 | 3/13 |
| GLD | 2017-02-03…2026-12-03 | 1.07 | 11.6 | +11.9% | +11.7% | -37.8% | -34.9% | 0.31 | 0.34 | 0.33 | 23 | 2/13 |
| AAPL | 2017-02-03…2026-12-03 | 1.07 | 11.6 | +29.5% | +28.6% | -39.1% | -38.5% | 0.75 | 0.74 | 0.74 | 62 | 2/13 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:qqq_spy_nn: data/derived/market_state/qqq_spy_nn.csv sha256:c794e65d4440b202 lag=0 sessions
- extra:qqq_spy_mn: data/derived/market_state/qqq_spy_mn.csv sha256:ee00418a173261fb lag=0 sessions
- extra:qqq_spy_m2: data/derived/market_state/qqq_spy_m2.csv sha256:80ee9feb7db05025 lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
