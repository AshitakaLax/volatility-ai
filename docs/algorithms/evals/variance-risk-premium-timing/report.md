# Isolated evaluation: docs/algorithms/evals/variance-risk-premium-timing/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: harmful** (the judge's verdict is final; see judge.md).

- skill -94 (median null percentile 3)
- breadth 0%, harm breadth 88%
- consistency across halves 19%
- robust min skill across parameter sets -94
- corrections: median excess vs buy-and-hold +0.00%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | -94 |
| Uplift vs null (median Calmar) | -0.033 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.039 / -1.4% / +0.0% |
| Corrections improved | 0 of 104 (median mean excess +0.0%) |
| Deflated Sharpe (median) | 0.93 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2017-03-06…2026-12-03 | 0.99 | 2.3 | +26.2% | +32.9% | -81.1% | -81.7% | 0.32 | 0.40 | 0.40 | 0 | 0/13 |
| RSP | 2017-03-06…2026-12-03 | 0.99 | 2.3 | +10.3% | +11.3% | -39.0% | -39.0% | 0.26 | 0.29 | 0.28 | 2 | 0/13 |
| QQQ | 2017-03-06…2026-12-03 | 0.99 | 2.3 | +16.8% | +19.1% | -35.1% | -35.1% | 0.48 | 0.54 | 0.53 | 4 | 0/13 |
| SPY | 2017-03-06…2026-12-03 | 0.99 | 2.3 | +12.4% | +14.1% | -33.7% | -33.7% | 0.37 | 0.42 | 0.41 | 0 | 0/13 |
| IWM | 2017-03-06…2026-12-03 | 0.99 | 2.3 | +7.9% | +8.7% | -41.1% | -41.1% | 0.19 | 0.21 | 0.21 | 14 | 0/13 |
| TLT | 2017-03-06…2026-12-03 | 0.99 | 2.3 | -1.5% | -1.2% | -47.7% | -48.4% | -0.03 | -0.03 | -0.03 | 29 | 0/13 |
| GLD | 2017-03-06…2026-12-03 | 0.99 | 2.3 | +10.8% | +11.6% | -34.9% | -34.9% | 0.31 | 0.33 | 0.33 | 12 | 0/13 |
| AAPL | 2017-03-06…2026-12-03 | 0.99 | 2.3 | +24.1% | +27.7% | -39.3% | -38.5% | 0.61 | 0.72 | 0.71 | 0 | 0/13 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2018-03-06…2026-12-03 | 0.51 | 26.1 | -4.6% | +27.1% | -88.0% | -81.7% | -0.05 | 0.33 | 0.19 | 6 | 8/12 |
| RSP | 2018-03-06…2026-12-03 | 0.51 | 26.1 | +2.4% | +11.2% | -39.1% | -39.0% | 0.06 | 0.29 | 0.14 | 18 | 4/12 |
| QQQ | 2018-03-06…2026-12-03 | 0.51 | 26.3 | +3.4% | +18.0% | -41.3% | -35.1% | 0.08 | 0.51 | 0.27 | 11 | 8/12 |
| SPY | 2018-03-06…2026-12-03 | 0.51 | 26.1 | +2.6% | +13.8% | -33.9% | -33.7% | 0.08 | 0.41 | 0.21 | 10 | 7/12 |
| IWM | 2018-03-06…2026-12-03 | 0.51 | 25.9 | +1.9% | +8.3% | -42.9% | -41.1% | 0.04 | 0.20 | 0.09 | 34 | 5/12 |
| TLT | 2018-03-06…2026-12-03 | 0.51 | 26.3 | -1.6% | -1.5% | -41.4% | -48.4% | -0.04 | -0.03 | -0.05 | 62 | 5/12 |
| GLD | 2018-03-06…2026-12-03 | 0.51 | 26.6 | +3.9% | +12.2% | -29.2% | -34.9% | 0.13 | 0.35 | 0.18 | 34 | 4/12 |
| AAPL | 2018-03-06…2026-12-03 | 0.51 | 26.3 | +4.5% | +27.6% | -44.5% | -38.5% | 0.10 | 0.72 | 0.35 | 5 | 6/12 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2018-03-06…2026-12-03 | 1.07 | 23.7 | +21.2% | +27.1% | -85.4% | -81.7% | 0.25 | 0.33 | 0.31 | 7 | 1/12 |
| RSP | 2018-03-06…2026-12-03 | 1.07 | 23.5 | +11.0% | +11.2% | -46.2% | -39.0% | 0.24 | 0.29 | 0.29 | 14 | 1/12 |
| QQQ | 2018-03-06…2026-12-03 | 1.07 | 23.9 | +18.2% | +18.0% | -38.3% | -35.1% | 0.48 | 0.51 | 0.50 | 32 | 0/12 |
| SPY | 2018-03-06…2026-12-03 | 1.07 | 23.5 | +13.8% | +13.8% | -40.0% | -33.7% | 0.35 | 0.41 | 0.42 | 14 | 1/12 |
| IWM | 2018-03-06…2026-12-03 | 1.07 | 23.7 | +8.2% | +8.3% | -48.8% | -41.1% | 0.17 | 0.20 | 0.19 | 24 | 1/12 |
| TLT | 2018-03-06…2026-12-03 | 1.07 | 23.3 | -2.1% | -1.5% | -51.6% | -48.4% | -0.04 | -0.03 | -0.04 | 42 | 8/12 |
| GLD | 2018-03-06…2026-12-03 | 1.07 | 23.0 | +12.5% | +12.2% | -37.8% | -34.9% | 0.33 | 0.35 | 0.34 | 36 | 4/12 |
| AAPL | 2018-03-06…2026-12-03 | 1.07 | 23.3 | +25.4% | +27.6% | -43.8% | -38.5% | 0.58 | 0.72 | 0.73 | 0 | 1/12 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:vix: data/external/cboe_VIX.csv sha256:974ff31e9616e516 lag=0 sessions
- extra:spy_rv: data/derived/market_state/spy_rv.csv sha256:d20f6a9fb3d54c49 lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
