# Isolated evaluation: docs/algorithms/evals/overnight-daytime-tug-of-war/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: moderate** (the judge's verdict is final; see judge.md).

- skill +46 (median null percentile 73)
- breadth 50%, harm breadth 0%
- consistency across halves 75%
- robust min skill across parameter sets +46
- corrections: median excess vs buy-and-hold -0.34%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | +46 |
| Uplift vs null (median Calmar) | +0.012 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | +0.009 / +0.7% / -0.1% |
| Corrections improved | 16 of 104 (median mean excess -0.3%) |
| Deflated Sharpe (median) | 0.97 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2017-02-06…2026-12-03 | 1.05 | 13.9 | +36.0% | +34.3% | -81.7% | -81.7% | 0.44 | 0.42 | 0.40 | 82 | 1/13 |
| RSP | 2017-02-06…2026-12-03 | 1.05 | 13.9 | +11.4% | +11.6% | -39.0% | -39.0% | 0.29 | 0.30 | 0.30 | 41 | 1/13 |
| QQQ | 2017-02-06…2026-12-03 | 1.05 | 13.9 | +20.4% | +19.4% | -35.3% | -35.1% | 0.58 | 0.55 | 0.54 | 80 | 2/13 |
| SPY | 2017-02-06…2026-12-03 | 1.05 | 13.9 | +14.8% | +14.4% | -33.7% | -33.7% | 0.44 | 0.43 | 0.43 | 66 | 0/13 |
| IWM | 2017-02-06…2026-12-03 | 1.05 | 13.9 | +8.8% | +8.8% | -41.6% | -41.1% | 0.21 | 0.21 | 0.20 | 62 | 2/13 |
| TLT | 2017-02-06…2026-12-03 | 1.05 | 13.9 | -0.8% | -1.2% | -48.7% | -48.4% | -0.02 | -0.02 | -0.03 | 94 | 4/13 |
| GLD | 2017-02-06…2026-12-03 | 1.05 | 13.9 | +12.8% | +11.7% | -34.8% | -34.9% | 0.37 | 0.33 | 0.33 | 92 | 5/13 |
| AAPL | 2017-02-06…2026-12-03 | 1.05 | 13.9 | +30.1% | +28.5% | -40.5% | -38.5% | 0.74 | 0.74 | 0.74 | 55 | 1/13 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2017-01-20…2026-12-03 | 1.04 | 19.3 | +36.8% | +35.0% | -82.3% | -81.7% | 0.45 | 0.43 | 0.41 | 82 | 0/13 |
| RSP | 2017-01-20…2026-12-03 | 1.04 | 19.3 | +11.8% | +11.7% | -39.0% | -39.0% | 0.30 | 0.30 | 0.30 | 65 | 4/13 |
| QQQ | 2017-01-20…2026-12-03 | 1.04 | 19.3 | +20.6% | +19.6% | -36.0% | -35.1% | 0.57 | 0.56 | 0.54 | 81 | 1/13 |
| SPY | 2017-01-20…2026-12-03 | 1.04 | 19.3 | +15.0% | +14.5% | -33.7% | -33.7% | 0.44 | 0.43 | 0.43 | 76 | 1/13 |
| IWM | 2017-01-20…2026-12-03 | 1.04 | 19.3 | +9.1% | +9.0% | -41.1% | -41.1% | 0.22 | 0.22 | 0.21 | 70 | 3/13 |
| TLT | 2017-01-20…2026-12-03 | 1.04 | 19.3 | -2.2% | -1.2% | -51.9% | -48.4% | -0.04 | -0.03 | -0.03 | 6 | 2/13 |
| GLD | 2017-01-20…2026-12-03 | 1.04 | 19.3 | +11.8% | +11.8% | -34.3% | -34.9% | 0.35 | 0.34 | 0.33 | 74 | 5/13 |
| AAPL | 2017-01-20…2026-12-03 | 1.04 | 19.3 | +30.6% | +29.3% | -37.6% | -38.5% | 0.81 | 0.76 | 0.76 | 92 | 2/13 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2017-02-06…2026-12-03 | 0.41 | 23.6 | +14.2% | +34.3% | -60.8% | -81.7% | 0.23 | 0.42 | 0.16 | 64 | 13/13 |
| RSP | 2017-02-06…2026-12-03 | 0.41 | 23.6 | +5.0% | +11.6% | -15.4% | -39.0% | 0.32 | 0.30 | 0.12 | 90 | 10/13 |
| QQQ | 2017-02-06…2026-12-03 | 0.41 | 23.6 | +6.6% | +19.4% | -24.0% | -35.1% | 0.28 | 0.55 | 0.21 | 64 | 12/13 |
| SPY | 2017-02-06…2026-12-03 | 0.41 | 23.6 | +5.6% | +14.4% | -14.2% | -33.7% | 0.40 | 0.43 | 0.18 | 93 | 13/13 |
| IWM | 2017-02-06…2026-12-03 | 0.41 | 23.6 | +3.3% | +8.8% | -23.8% | -41.1% | 0.14 | 0.21 | 0.06 | 74 | 11/13 |
| TLT | 2017-02-06…2026-12-03 | 0.41 | 23.6 | -0.5% | -1.2% | -31.1% | -48.4% | -0.02 | -0.02 | -0.05 | 76 | 5/13 |
| GLD | 2017-02-06…2026-12-03 | 0.41 | 23.6 | +3.5% | +11.7% | -27.8% | -34.9% | 0.13 | 0.33 | 0.15 | 44 | 7/13 |
| AAPL | 2017-02-06…2026-12-03 | 0.41 | 23.6 | +11.7% | +28.5% | -24.5% | -38.5% | 0.48 | 0.74 | 0.31 | 82 | 12/13 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:qqq_open: data/derived/market_state/qqq_open.csv sha256:6af603f3b739f6cd lag=0 sessions
- extra:qqq_close: data/derived/market_state/qqq_close.csv sha256:75634189f49dc5db lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
