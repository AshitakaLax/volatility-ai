# Isolated evaluation: docs/algorithms/evals/harq-realized-volatility-regime/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: harmful** (the judge's verdict is final; see judge.md).

- skill -36 (median null percentile 32)
- breadth 12%, harm breadth 38%
- consistency across halves 31%
- robust min skill across parameter sets -36
- corrections: median excess vs buy-and-hold +6.99%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | -36 |
| Uplift vs null (median Calmar) | -0.066 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.329 / -13.3% / +4.9% |
| Corrections improved | 81 of 104 (median mean excess +7.0%) |
| Deflated Sharpe (median) | 0.56 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2017-06-26…2026-12-03 | 0.51 | 51.2 | +11.3% | +31.0% | -75.2% | -81.7% | 0.15 | 0.38 | 0.16 | 50 | 13/13 |
| RSP | 2017-06-26…2026-12-03 | 0.51 | 50.5 | -1.6% | +11.5% | -34.0% | -39.0% | -0.05 | 0.29 | 0.10 | 5 | 10/13 |
| QQQ | 2017-06-26…2026-12-03 | 0.51 | 50.5 | +5.3% | +18.8% | -35.5% | -35.1% | 0.15 | 0.53 | 0.19 | 40 | 13/13 |
| SPY | 2017-06-26…2026-12-03 | 0.51 | 50.5 | +1.6% | +14.2% | -28.0% | -33.7% | 0.06 | 0.42 | 0.15 | 25 | 11/13 |
| IWM | 2017-06-26…2026-12-03 | 0.50 | 50.7 | -4.7% | +8.8% | -46.9% | -41.1% | -0.10 | 0.21 | 0.03 | 3 | 10/13 |
| TLT | 2017-06-26…2026-12-03 | 0.50 | 51.0 | -0.9% | -2.1% | -21.9% | -48.4% | -0.04 | -0.04 | -0.08 | 80 | 7/13 |
| GLD | 2017-06-26…2026-12-03 | 0.50 | 51.6 | -0.1% | +11.8% | -32.2% | -34.9% | -0.00 | 0.34 | 0.12 | 10 | 7/13 |
| AAPL | 2017-06-26…2026-12-03 | 0.50 | 51.0 | +13.9% | +28.0% | -33.7% | -38.5% | 0.41 | 0.73 | 0.27 | 79 | 10/13 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2017-06-26…2026-12-03 | 0.51 | 42.2 | +21.3% | +31.0% | -75.3% | -81.7% | 0.28 | 0.38 | 0.17 | 74 | 13/13 |
| RSP | 2017-06-26…2026-12-03 | 0.51 | 42.7 | +2.3% | +11.5% | -29.6% | -39.0% | 0.08 | 0.29 | 0.10 | 40 | 10/13 |
| QQQ | 2017-06-26…2026-12-03 | 0.51 | 42.2 | +8.8% | +18.8% | -33.9% | -35.1% | 0.26 | 0.53 | 0.23 | 60 | 13/13 |
| SPY | 2017-06-26…2026-12-03 | 0.51 | 42.7 | +5.1% | +14.2% | -28.6% | -33.7% | 0.18 | 0.42 | 0.17 | 52 | 11/13 |
| IWM | 2017-06-26…2026-12-03 | 0.51 | 42.0 | +0.6% | +8.8% | -38.1% | -41.1% | 0.02 | 0.21 | 0.05 | 34 | 11/13 |
| TLT | 2017-06-26…2026-12-03 | 0.51 | 42.7 | -0.1% | -2.1% | -20.5% | -48.4% | -0.00 | -0.04 | -0.07 | 91 | 6/13 |
| GLD | 2017-06-26…2026-12-03 | 0.51 | 43.7 | +0.6% | +11.8% | -34.1% | -34.9% | 0.02 | 0.34 | 0.13 | 10 | 8/13 |
| AAPL | 2017-06-26…2026-12-03 | 0.51 | 42.7 | +17.8% | +28.0% | -32.6% | -38.5% | 0.55 | 0.73 | 0.30 | 88 | 10/13 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:qqq_rv: data/derived/market_state/qqq_rv.csv sha256:450a89bfd30fa3db lag=0 sessions
- extra:qqq_rq: data/derived/market_state/qqq_rq.csv sha256:34d871276adc5398 lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
