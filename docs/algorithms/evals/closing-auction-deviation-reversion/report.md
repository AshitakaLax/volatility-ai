# Isolated evaluation: docs/algorithms/evals/closing-auction-deviation-reversion/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: harmful** (the judge's verdict is final; see judge.md).

- skill -36 (median null percentile 32)
- breadth 12%, harm breadth 25%
- consistency across halves 56%
- robust min skill across parameter sets -90
- corrections: median excess vs buy-and-hold +0.41%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | -36 |
| Uplift vs null (median Calmar) | -0.005 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.010 / -0.3% / +0.1% |
| Corrections improved | 26 of 104 (median mean excess +0.4%) |
| Deflated Sharpe (median) | 0.99 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2016-01-06…2026-12-03 | 1.00 | 1.7 | +34.0% | +34.7% | -81.0% | -81.7% | 0.42 | 0.42 | 0.42 | 48 | 4/13 |
| RSP | 2016-01-06…2026-12-03 | 1.00 | 1.7 | +11.9% | +12.1% | -41.0% | -39.0% | 0.29 | 0.31 | 0.31 | 2 | 4/13 |
| QQQ | 2016-01-06…2026-12-03 | 1.00 | 1.7 | +18.4% | +19.0% | -34.6% | -35.1% | 0.53 | 0.54 | 0.53 | 46 | 3/13 |
| SPY | 2016-01-06…2026-12-03 | 1.00 | 1.7 | +14.2% | +14.5% | -35.4% | -33.7% | 0.40 | 0.43 | 0.42 | 2 | 4/13 |
| IWM | 2016-01-06…2026-12-03 | 1.00 | 1.7 | +10.2% | +10.2% | -42.6% | -41.1% | 0.24 | 0.25 | 0.24 | 31 | 4/13 |
| TLT | 2016-01-06…2026-12-03 | 1.00 | 1.7 | -0.6% | -1.0% | -48.1% | -48.4% | -0.01 | -0.02 | -0.02 | 98 | 1/13 |
| GLD | 2016-01-06…2026-12-03 | 1.00 | 1.7 | +11.3% | +11.7% | -34.9% | -34.9% | 0.32 | 0.33 | 0.33 | 24 | 3/13 |
| AAPL | 2016-01-06…2026-12-03 | 1.00 | 1.7 | +27.7% | +28.3% | -38.4% | -38.5% | 0.72 | 0.73 | 0.73 | 32 | 3/13 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2016-01-06…2026-12-03 | 1.00 | 2.6 | +34.5% | +34.7% | -81.9% | -81.7% | 0.42 | 0.42 | 0.42 | 31 | 1/13 |
| RSP | 2016-01-06…2026-12-03 | 1.00 | 2.6 | +12.0% | +12.1% | -40.0% | -39.0% | 0.30 | 0.31 | 0.31 | 2 | 2/13 |
| QQQ | 2016-01-06…2026-12-03 | 1.00 | 2.6 | +19.0% | +19.0% | -35.4% | -35.1% | 0.54 | 0.54 | 0.54 | 33 | 1/13 |
| SPY | 2016-01-06…2026-12-03 | 1.00 | 2.6 | +14.4% | +14.5% | -34.5% | -33.7% | 0.42 | 0.43 | 0.43 | 2 | 1/13 |
| IWM | 2016-01-06…2026-12-03 | 1.00 | 2.6 | +10.1% | +10.2% | -42.4% | -41.1% | 0.24 | 0.25 | 0.25 | 5 | 2/13 |
| TLT | 2016-01-06…2026-12-03 | 1.00 | 2.6 | -1.0% | -1.0% | -48.5% | -48.4% | -0.02 | -0.02 | -0.02 | 50 | 3/13 |
| GLD | 2016-01-06…2026-12-03 | 1.00 | 2.6 | +11.7% | +11.7% | -35.2% | -34.9% | 0.33 | 0.33 | 0.33 | 53 | 5/13 |
| AAPL | 2016-01-06…2026-12-03 | 1.00 | 2.6 | +28.1% | +28.3% | -38.8% | -38.5% | 0.73 | 0.73 | 0.73 | 10 | 2/13 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2016-01-06…2026-12-03 | 1.00 | 0.4 | +34.0% | +34.7% | -81.7% | -81.7% | 0.42 | 0.42 | 0.42 | 18 | 1/13 |
| RSP | 2016-01-06…2026-12-03 | 1.00 | 0.4 | +11.8% | +12.1% | -41.0% | -39.0% | 0.29 | 0.31 | 0.31 | 0 | 1/13 |
| QQQ | 2016-01-06…2026-12-03 | 1.00 | 0.4 | +18.5% | +19.0% | -35.1% | -35.1% | 0.53 | 0.54 | 0.54 | 6 | 1/13 |
| SPY | 2016-01-06…2026-12-03 | 1.00 | 0.4 | +14.2% | +14.5% | -35.4% | -33.7% | 0.40 | 0.43 | 0.43 | 0 | 1/13 |
| IWM | 2016-01-06…2026-12-03 | 1.00 | 0.4 | +9.9% | +10.2% | -42.7% | -41.1% | 0.23 | 0.25 | 0.25 | 0 | 1/13 |
| TLT | 2016-01-06…2026-12-03 | 1.00 | 0.4 | -0.5% | -1.0% | -48.4% | -48.4% | -0.01 | -0.02 | -0.02 | 100 | 0/13 |
| GLD | 2016-01-06…2026-12-03 | 1.00 | 0.4 | +11.2% | +11.7% | -34.9% | -34.9% | 0.32 | 0.33 | 0.33 | 4 | 0/13 |
| AAPL | 2016-01-06…2026-12-03 | 1.00 | 0.4 | +28.1% | +28.3% | -38.5% | -38.5% | 0.73 | 0.73 | 0.73 | 36 | 1/13 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:qqq_moc_ret: data/derived/market_state/qqq_moc_ret.csv sha256:a835ae9d22b47a43 lag=0 sessions
- extra:qqq_moc_vol: data/derived/market_state/qqq_moc_vol.csv sha256:804c52b50aa2fd3c lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
