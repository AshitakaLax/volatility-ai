# Isolated evaluation: docs/algorithms/evals/short-sale-volume-ratio/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: moderate** (the judge's verdict is final; see judge.md).

- skill +49 (median null percentile 74)
- breadth 38%, harm breadth 0%
- consistency across halves 94%
- robust min skill across parameter sets +4
- corrections: median excess vs buy-and-hold +0.55%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | +49 |
| Uplift vs null (median Calmar) | +0.032 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.006 / -0.2% / +0.0% |
| Corrections improved | 38 of 104 (median mean excess +0.5%) |
| Deflated Sharpe (median) | 0.99 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2017-01-06…2026-12-03 | 0.96 | 18.6 | +43.0% | +35.5% | -79.7% | -81.7% | 0.54 | 0.43 | 0.41 | 92 | 6/13 |
| RSP | 2017-01-06…2026-12-03 | 0.96 | 18.6 | +10.6% | +11.6% | -39.0% | -39.0% | 0.27 | 0.30 | 0.26 | 62 | 4/13 |
| QQQ | 2017-01-06…2026-12-03 | 0.96 | 18.6 | +20.8% | +19.7% | -34.9% | -35.1% | 0.60 | 0.56 | 0.51 | 86 | 6/13 |
| SPY | 2017-01-06…2026-12-03 | 0.96 | 18.6 | +14.1% | +14.5% | -33.7% | -33.7% | 0.42 | 0.43 | 0.39 | 72 | 6/13 |
| IWM | 2017-01-06…2026-12-03 | 0.96 | 18.6 | +8.7% | +8.8% | -41.1% | -41.1% | 0.21 | 0.21 | 0.18 | 78 | 6/13 |
| TLT | 2017-01-06…2026-12-03 | 0.96 | 18.6 | -2.1% | -1.4% | -48.4% | -48.4% | -0.04 | -0.03 | -0.04 | 56 | 3/13 |
| GLD | 2017-01-06…2026-12-03 | 0.96 | 18.6 | +11.2% | +11.9% | -35.2% | -34.9% | 0.32 | 0.34 | 0.30 | 66 | 2/13 |
| AAPL | 2017-01-06…2026-12-03 | 0.96 | 18.6 | +29.8% | +29.6% | -33.9% | -38.5% | 0.88 | 0.77 | 0.71 | 96 | 5/13 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2017-01-12…2026-12-03 | 0.97 | 13.0 | +37.2% | +34.9% | -83.4% | -81.7% | 0.45 | 0.43 | 0.41 | 74 | 4/13 |
| RSP | 2017-01-12…2026-12-03 | 0.97 | 13.0 | +11.3% | +11.6% | -39.0% | -39.0% | 0.29 | 0.30 | 0.27 | 69 | 3/13 |
| QQQ | 2017-01-12…2026-12-03 | 0.97 | 13.0 | +19.6% | +19.6% | -38.3% | -35.1% | 0.51 | 0.56 | 0.52 | 46 | 4/13 |
| SPY | 2017-01-12…2026-12-03 | 0.97 | 13.0 | +14.1% | +14.5% | -33.7% | -33.7% | 0.42 | 0.43 | 0.40 | 70 | 4/13 |
| IWM | 2017-01-12…2026-12-03 | 0.97 | 13.0 | +9.5% | +8.8% | -41.1% | -41.1% | 0.23 | 0.21 | 0.19 | 85 | 4/13 |
| TLT | 2017-01-12…2026-12-03 | 0.97 | 13.0 | -0.9% | -1.4% | -46.7% | -48.4% | -0.02 | -0.03 | -0.04 | 92 | 5/13 |
| GLD | 2017-01-12…2026-12-03 | 0.97 | 13.0 | +11.4% | +11.9% | -36.0% | -34.9% | 0.32 | 0.34 | 0.31 | 54 | 2/13 |
| AAPL | 2017-01-12…2026-12-03 | 0.97 | 13.0 | +27.7% | +29.3% | -38.5% | -38.5% | 0.72 | 0.76 | 0.72 | 48 | 3/13 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2017-01-06…2026-12-03 | 0.92 | 17.4 | +41.0% | +35.5% | -77.5% | -81.7% | 0.53 | 0.43 | 0.40 | 88 | 5/13 |
| RSP | 2017-01-06…2026-12-03 | 0.92 | 17.4 | +9.6% | +11.6% | -39.0% | -39.0% | 0.25 | 0.30 | 0.26 | 36 | 3/13 |
| QQQ | 2017-01-06…2026-12-03 | 0.92 | 17.4 | +20.0% | +19.7% | -33.6% | -35.1% | 0.60 | 0.56 | 0.50 | 83 | 5/13 |
| SPY | 2017-01-06…2026-12-03 | 0.92 | 17.4 | +13.2% | +14.5% | -33.7% | -33.7% | 0.39 | 0.43 | 0.38 | 56 | 4/13 |
| IWM | 2017-01-06…2026-12-03 | 0.92 | 17.4 | +7.0% | +8.8% | -41.1% | -41.1% | 0.17 | 0.21 | 0.17 | 48 | 5/13 |
| TLT | 2017-01-06…2026-12-03 | 0.92 | 17.4 | -2.6% | -1.4% | -53.3% | -48.4% | -0.05 | -0.03 | -0.04 | 39 | 2/13 |
| GLD | 2017-01-06…2026-12-03 | 0.92 | 17.4 | +9.8% | +11.9% | -39.7% | -34.9% | 0.25 | 0.34 | 0.30 | 28 | 2/13 |
| AAPL | 2017-01-06…2026-12-03 | 0.92 | 17.4 | +27.8% | +29.6% | -32.2% | -38.5% | 0.86 | 0.77 | 0.69 | 94 | 5/13 |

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
- extra:qqq_short: data/external/finra_QQQ_SHORT_RATIO.csv sha256:78010580eff378d6 lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
