# Isolated evaluation: docs/algorithms/evals/vvix-volatility-of-volatility-gate/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: marginal** (the judge's verdict is final; see judge.md).

- skill +34 (median null percentile 67)
- breadth 25%, harm breadth 38%
- consistency across halves 44%
- robust min skill across parameter sets -13
- corrections: median excess vs buy-and-hold +5.30%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | +34 |
| Uplift vs null (median Calmar) | +0.033 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.055 / -4.2% / +8.0% |
| Corrections improved | 80 of 120 (median mean excess +5.3%) |
| Deflated Sharpe (median) | 0.98 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.78 | 24.5 | +19.9% | +35.5% | -86.4% | -81.7% | 0.23 | 0.43 | 0.34 | 16 | 12/15 |
| RSP | 2007-03-09…2026-12-03 | 0.78 | 22.0 | +8.6% | +9.8% | -40.0% | -59.9% | 0.21 | 0.16 | 0.11 | 95 | 12/15 |
| QQQ | 2007-03-09…2026-12-03 | 0.78 | 22.0 | +10.7% | +15.9% | -43.3% | -53.4% | 0.25 | 0.30 | 0.22 | 68 | 12/15 |
| SPY | 2007-03-09…2026-12-03 | 0.78 | 22.0 | +7.7% | +10.8% | -42.6% | -55.2% | 0.18 | 0.20 | 0.14 | 76 | 12/15 |
| IWM | 2007-03-09…2026-12-03 | 0.78 | 22.0 | +6.5% | +8.1% | -43.1% | -58.6% | 0.15 | 0.14 | 0.09 | 87 | 12/15 |
| TLT | 2007-03-09…2026-12-03 | 0.78 | 22.0 | -0.7% | +2.5% | -51.0% | -48.4% | -0.01 | 0.05 | 0.02 | 16 | 4/15 |
| GLD | 2007-03-09…2026-12-03 | 0.78 | 22.0 | +2.7% | +8.8% | -46.8% | -45.6% | 0.06 | 0.19 | 0.13 | 4 | 7/15 |
| AAPL | 2007-03-09…2026-12-03 | 0.78 | 22.0 | +22.1% | +28.1% | -55.0% | -60.9% | 0.40 | 0.46 | 0.35 | 66 | 9/15 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.46 | 20.0 | +18.5% | +35.5% | -79.1% | -81.7% | 0.23 | 0.43 | 0.19 | 60 | 12/15 |
| RSP | 2007-03-09…2026-12-03 | 0.47 | 18.2 | +4.0% | +9.8% | -57.3% | -59.9% | 0.07 | 0.16 | 0.09 | 40 | 9/15 |
| QQQ | 2007-03-09…2026-12-03 | 0.47 | 18.2 | +6.4% | +15.9% | -49.4% | -53.4% | 0.13 | 0.30 | 0.16 | 32 | 12/15 |
| SPY | 2007-03-09…2026-12-03 | 0.47 | 18.2 | +4.5% | +10.8% | -52.4% | -55.2% | 0.09 | 0.20 | 0.11 | 42 | 12/15 |
| IWM | 2007-03-09…2026-12-03 | 0.47 | 18.2 | +3.2% | +8.1% | -57.7% | -58.6% | 0.06 | 0.14 | 0.06 | 46 | 10/15 |
| TLT | 2007-03-09…2026-12-03 | 0.47 | 18.2 | +0.7% | +2.5% | -39.9% | -48.4% | 0.02 | 0.05 | 0.01 | 56 | 6/15 |
| GLD | 2007-03-09…2026-12-03 | 0.47 | 18.2 | +3.7% | +8.8% | -34.1% | -45.6% | 0.11 | 0.19 | 0.09 | 59 | 6/15 |
| AAPL | 2007-03-09…2026-12-03 | 0.47 | 18.2 | +9.8% | +28.1% | -54.7% | -60.9% | 0.18 | 0.46 | 0.24 | 30 | 9/15 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.48 | 29.3 | +13.7% | +35.5% | -58.7% | -81.7% | 0.23 | 0.43 | 0.20 | 60 | 14/15 |
| RSP | 2007-03-09…2026-12-03 | 0.49 | 28.4 | +6.1% | +9.8% | -20.5% | -59.9% | 0.30 | 0.16 | 0.08 | 99 | 13/15 |
| QQQ | 2007-03-09…2026-12-03 | 0.49 | 28.4 | +7.5% | +15.9% | -22.9% | -53.4% | 0.33 | 0.30 | 0.15 | 92 | 14/15 |
| SPY | 2007-03-09…2026-12-03 | 0.49 | 28.4 | +5.9% | +10.8% | -20.1% | -55.2% | 0.29 | 0.20 | 0.10 | 98 | 13/15 |
| IWM | 2007-03-09…2026-12-03 | 0.49 | 28.4 | +4.4% | +8.1% | -31.6% | -58.6% | 0.14 | 0.14 | 0.06 | 90 | 13/15 |
| TLT | 2007-03-09…2026-12-03 | 0.49 | 28.4 | -1.6% | +2.5% | -43.7% | -48.4% | -0.04 | 0.05 | -0.00 | 18 | 7/15 |
| GLD | 2007-03-09…2026-12-03 | 0.49 | 28.4 | +2.2% | +8.8% | -33.1% | -45.6% | 0.07 | 0.19 | 0.07 | 49 | 5/15 |
| AAPL | 2007-03-09…2026-12-03 | 0.49 | 28.4 | +15.8% | +28.1% | -40.4% | -60.9% | 0.39 | 0.46 | 0.23 | 84 | 14/15 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:vvix: data/external/cboe_VVIX.csv sha256:69eb43dbe3cb4062 lag=0 sessions
- extra:vix: data/external/cboe_VIX.csv sha256:974ff31e9616e516 lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
