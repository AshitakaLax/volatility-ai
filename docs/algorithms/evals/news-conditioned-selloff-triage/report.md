# Isolated evaluation: docs/algorithms/evals/news-conditioned-selloff-triage/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: negligible** (the judge's verdict is final; see judge.md).

- skill -18 (median null percentile 41)
- breadth 12%, harm breadth 12%
- consistency across halves 69%
- robust min skill across parameter sets -78
- corrections: median excess vs buy-and-hold -0.31%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | -18 |
| Uplift vs null (median Calmar) | -0.002 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.005 / -0.3% / +0.0% |
| Corrections improved | 35 of 135 (median mean excess -0.3%) |
| Deflated Sharpe (median) | 0.99 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-05-18…2026-12-03 | 0.99 | 4.4 | +36.2% | +38.4% | -80.2% | -81.7% | 0.45 | 0.47 | 0.47 | 34 | 4/15 |
| RSP | 2003-08-05…2026-12-03 | 0.99 | 3.1 | +10.6% | +10.8% | -59.9% | -59.9% | 0.18 | 0.18 | 0.18 | 48 | 4/15 |
| QQQ | 1999-06-14…2026-12-03 | 0.99 | 2.6 | +10.0% | +10.5% | -83.0% | -83.0% | 0.12 | 0.13 | 0.12 | 17 | 4/20 |
| SPY | 1999-06-14…2026-12-03 | 0.99 | 2.6 | +8.1% | +8.4% | -55.2% | -55.2% | 0.15 | 0.15 | 0.15 | 34 | 4/20 |
| IWM | 2000-08-30…2026-12-03 | 0.99 | 2.7 | +7.7% | +7.9% | -58.6% | -58.6% | 0.13 | 0.13 | 0.13 | 48 | 4/15 |
| TLT | 2002-10-31…2026-12-03 | 0.99 | 3.0 | +3.4% | +3.2% | -46.8% | -48.4% | 0.07 | 0.07 | 0.06 | 94 | 5/15 |
| GLD | 2005-02-24…2026-12-03 | 0.99 | 3.3 | +9.3% | +10.0% | -45.6% | -45.6% | 0.21 | 0.22 | 0.21 | 24 | 5/15 |
| AAPL | 1999-06-14…2026-12-03 | 0.99 | 2.6 | +28.5% | +28.6% | -81.8% | -81.8% | 0.35 | 0.35 | 0.35 | 58 | 5/20 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-05-18…2026-12-03 | 1.02 | 28.5 | +36.7% | +38.4% | -82.2% | -81.7% | 0.45 | 0.47 | 0.47 | 16 | 5/15 |
| RSP | 2003-08-05…2026-12-03 | 1.02 | 30.5 | +10.5% | +10.8% | -61.0% | -59.9% | 0.17 | 0.18 | 0.17 | 43 | 5/15 |
| QQQ | 1999-06-14…2026-12-03 | 1.02 | 30.4 | +10.3% | +10.5% | -82.8% | -83.0% | 0.12 | 0.13 | 0.12 | 70 | 5/20 |
| SPY | 1999-06-14…2026-12-03 | 1.02 | 30.4 | +8.1% | +8.4% | -56.4% | -55.2% | 0.14 | 0.15 | 0.15 | 42 | 6/20 |
| IWM | 2000-08-30…2026-12-03 | 1.02 | 30.5 | +7.6% | +7.9% | -60.6% | -58.6% | 0.12 | 0.13 | 0.13 | 37 | 4/15 |
| TLT | 2002-10-31…2026-12-03 | 1.02 | 30.0 | +2.9% | +3.2% | -48.4% | -48.4% | 0.06 | 0.07 | 0.06 | 80 | 9/15 |
| GLD | 2005-02-24…2026-12-03 | 1.02 | 29.9 | +9.5% | +10.0% | -47.7% | -45.6% | 0.20 | 0.22 | 0.21 | 24 | 2/15 |
| AAPL | 1999-06-14…2026-12-03 | 1.02 | 30.4 | +28.5% | +28.6% | -81.7% | -81.8% | 0.35 | 0.35 | 0.35 | 62 | 8/20 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-05-18…2026-12-03 | 0.96 | 4.1 | +31.3% | +38.4% | -82.0% | -81.7% | 0.38 | 0.47 | 0.45 | 10 | 9/15 |
| RSP | 2003-08-05…2026-12-03 | 0.97 | 2.9 | +9.8% | +10.8% | -59.9% | -59.9% | 0.16 | 0.18 | 0.17 | 26 | 6/15 |
| QQQ | 1999-06-14…2026-12-03 | 0.97 | 2.5 | +8.8% | +10.5% | -83.0% | -83.0% | 0.11 | 0.13 | 0.12 | 5 | 8/20 |
| SPY | 1999-06-14…2026-12-03 | 0.97 | 2.5 | +7.3% | +8.4% | -55.2% | -55.2% | 0.13 | 0.15 | 0.15 | 10 | 7/20 |
| IWM | 2000-08-30…2026-12-03 | 0.97 | 2.6 | +6.8% | +7.9% | -58.6% | -58.6% | 0.12 | 0.13 | 0.13 | 16 | 7/15 |
| TLT | 2002-10-31…2026-12-03 | 0.97 | 2.8 | +2.8% | +3.2% | -47.5% | -48.4% | 0.06 | 0.07 | 0.06 | 40 | 6/15 |
| GLD | 2005-02-24…2026-12-03 | 0.97 | 3.1 | +7.6% | +10.0% | -45.9% | -45.6% | 0.17 | 0.22 | 0.21 | 2 | 3/15 |
| AAPL | 1999-06-14…2026-12-03 | 0.97 | 2.5 | +25.6% | +28.6% | -81.8% | -81.8% | 0.31 | 0.35 | 0.34 | 12 | 5/20 |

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
- extra:news: data/derived/market_state/news.csv sha256:14fd197fde796c4f lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
