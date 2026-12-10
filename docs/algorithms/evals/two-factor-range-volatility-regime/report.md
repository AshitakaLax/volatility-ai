# Isolated evaluation: docs/algorithms/evals/two-factor-range-volatility-regime/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: marginal** (the judge's verdict is final; see judge.md).

- skill +26 (median null percentile 63)
- breadth 12%, harm breadth 12%
- consistency across halves 44%
- robust min skill across parameter sets +8
- corrections: median excess vs buy-and-hold +9.27%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | +26 |
| Uplift vs null (median Calmar) | +0.051 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.125 / -7.1% / +8.2% |
| Corrections improved | 87 of 104 (median mean excess +9.3%) |
| Deflated Sharpe (median) | 0.95 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2017-05-25…2026-12-03 | 0.53 | 22.0 | +24.1% | +31.2% | -72.3% | -81.7% | 0.33 | 0.38 | 0.21 | 74 | 13/13 |
| RSP | 2017-05-25…2026-12-03 | 0.53 | 22.0 | +4.4% | +11.6% | -26.4% | -39.0% | 0.17 | 0.30 | 0.14 | 59 | 11/13 |
| QQQ | 2017-05-25…2026-12-03 | 0.53 | 22.0 | +9.9% | +18.7% | -32.2% | -35.1% | 0.31 | 0.53 | 0.28 | 54 | 13/13 |
| SPY | 2017-05-25…2026-12-03 | 0.53 | 22.0 | +6.9% | +14.3% | -23.8% | -33.7% | 0.29 | 0.42 | 0.20 | 67 | 13/13 |
| IWM | 2017-05-25…2026-12-03 | 0.53 | 22.0 | +5.2% | +9.0% | -34.8% | -41.1% | 0.15 | 0.22 | 0.08 | 68 | 12/13 |
| TLT | 2017-05-25…2026-12-03 | 0.53 | 22.0 | -1.0% | -1.6% | -23.8% | -48.4% | -0.04 | -0.03 | -0.05 | 54 | 6/13 |
| GLD | 2017-05-25…2026-12-03 | 0.53 | 22.0 | +1.9% | +11.7% | -27.8% | -34.9% | 0.07 | 0.34 | 0.17 | 11 | 8/13 |
| AAPL | 2017-05-25…2026-12-03 | 0.53 | 22.0 | +21.8% | +27.1% | -37.5% | -38.5% | 0.58 | 0.70 | 0.35 | 90 | 11/13 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2018-01-03…2026-12-03 | 1.01 | 8.8 | +27.0% | +28.5% | -81.2% | -81.7% | 0.33 | 0.35 | 0.35 | 27 | 6/13 |
| RSP | 2018-01-03…2026-12-03 | 1.01 | 8.8 | +10.3% | +10.9% | -46.2% | -39.0% | 0.22 | 0.28 | 0.28 | 0 | 6/13 |
| QQQ | 2018-01-03…2026-12-03 | 1.01 | 8.8 | +18.7% | +18.4% | -34.6% | -35.1% | 0.54 | 0.52 | 0.52 | 80 | 6/13 |
| SPY | 2018-01-03…2026-12-03 | 1.01 | 8.8 | +13.4% | +13.7% | -40.3% | -33.7% | 0.33 | 0.41 | 0.41 | 0 | 6/13 |
| IWM | 2018-01-03…2026-12-03 | 1.01 | 8.8 | +7.4% | +8.1% | -48.2% | -41.1% | 0.15 | 0.20 | 0.20 | 0 | 6/13 |
| TLT | 2018-01-03…2026-12-03 | 1.01 | 8.8 | -1.9% | -2.1% | -48.2% | -48.4% | -0.04 | -0.04 | -0.05 | 96 | 6/13 |
| GLD | 2018-01-03…2026-12-03 | 1.01 | 8.8 | +12.4% | +12.0% | -34.3% | -34.9% | 0.36 | 0.34 | 0.34 | 92 | 4/13 |
| AAPL | 2018-01-03…2026-12-03 | 1.01 | 8.8 | +27.8% | +27.4% | -37.9% | -38.5% | 0.73 | 0.71 | 0.71 | 88 | 5/13 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2017-05-25…2026-12-03 | 0.49 | 29.9 | +24.9% | +31.2% | -59.0% | -81.7% | 0.42 | 0.38 | 0.19 | 86 | 13/13 |
| RSP | 2017-05-25…2026-12-03 | 0.49 | 29.9 | +3.8% | +11.6% | -19.9% | -39.0% | 0.19 | 0.30 | 0.13 | 62 | 11/13 |
| QQQ | 2017-05-25…2026-12-03 | 0.49 | 29.9 | +9.6% | +18.7% | -24.0% | -35.1% | 0.40 | 0.53 | 0.25 | 80 | 13/13 |
| SPY | 2017-05-25…2026-12-03 | 0.49 | 29.9 | +6.2% | +14.3% | -19.1% | -33.7% | 0.33 | 0.42 | 0.20 | 78 | 12/13 |
| IWM | 2017-05-25…2026-12-03 | 0.49 | 29.9 | +4.0% | +9.0% | -26.3% | -41.1% | 0.15 | 0.22 | 0.07 | 74 | 12/13 |
| TLT | 2017-05-25…2026-12-03 | 0.49 | 29.9 | -2.0% | -1.6% | -25.5% | -48.4% | -0.08 | -0.03 | -0.05 | 24 | 7/13 |
| GLD | 2017-05-25…2026-12-03 | 0.49 | 29.9 | +2.3% | +11.7% | -24.3% | -34.9% | 0.09 | 0.34 | 0.16 | 25 | 9/13 |
| AAPL | 2017-05-25…2026-12-03 | 0.49 | 29.9 | +20.4% | +27.1% | -28.8% | -38.5% | 0.71 | 0.70 | 0.31 | 94 | 11/13 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:qqq_high: data/derived/market_state/qqq_high.csv sha256:9a578902d60c4336 lag=0 sessions
- extra:qqq_low: data/derived/market_state/qqq_low.csv sha256:584537d261916f5a lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
