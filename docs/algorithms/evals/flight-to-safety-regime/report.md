# Isolated evaluation: docs/algorithms/evals/flight-to-safety-regime/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: moderate** (the judge's verdict is final; see judge.md).

- skill +52 (median null percentile 76)
- breadth 38%, harm breadth 25%
- consistency across halves 62%
- robust min skill across parameter sets -44
- corrections: median excess vs buy-and-hold +3.48%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | +52 |
| Uplift vs null (median Calmar) | +0.036 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | +0.004 / -1.4% / +8.2% |
| Corrections improved | 66 of 120 (median mean excess +3.5%) |
| Deflated Sharpe (median) | 1.00 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-05-18…2026-12-03 | 0.88 | 10.0 | +37.3% | +38.4% | -82.7% | -81.7% | 0.45 | 0.47 | 0.41 | 66 | 11/15 |
| RSP | 2003-08-05…2026-12-03 | 0.88 | 9.8 | +9.5% | +10.8% | -51.3% | -59.9% | 0.19 | 0.18 | 0.16 | 74 | 8/15 |
| QQQ | 2002-10-31…2026-12-03 | 0.88 | 9.6 | +14.4% | +15.6% | -42.9% | -53.4% | 0.34 | 0.29 | 0.25 | 94 | 11/15 |
| SPY | 2002-10-31…2026-12-03 | 0.88 | 9.6 | +9.7% | +11.2% | -46.9% | -55.2% | 0.21 | 0.20 | 0.18 | 78 | 10/15 |
| IWM | 2002-10-31…2026-12-03 | 0.88 | 9.6 | +9.8% | +10.1% | -50.6% | -58.6% | 0.19 | 0.17 | 0.15 | 86 | 9/15 |
| TLT | 2002-10-31…2026-12-03 | 0.88 | 9.6 | +0.9% | +3.2% | -48.4% | -48.4% | 0.02 | 0.07 | 0.05 | 4 | 3/15 |
| GLD | 2005-02-24…2026-12-03 | 0.88 | 10.1 | +5.8% | +10.0% | -44.9% | -45.6% | 0.13 | 0.22 | 0.19 | 7 | 6/15 |
| AAPL | 2002-10-31…2026-12-03 | 0.88 | 9.6 | +30.9% | +35.4% | -48.3% | -60.9% | 0.64 | 0.58 | 0.50 | 90 | 8/15 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-05-18…2026-12-03 | 0.97 | 13.3 | +38.3% | +38.4% | -82.6% | -81.7% | 0.46 | 0.47 | 0.44 | 68 | 8/15 |
| RSP | 2003-08-05…2026-12-03 | 0.97 | 13.1 | +9.9% | +10.8% | -63.2% | -59.9% | 0.16 | 0.18 | 0.16 | 30 | 7/15 |
| QQQ | 2002-10-31…2026-12-03 | 0.97 | 12.9 | +13.8% | +15.6% | -55.7% | -53.4% | 0.25 | 0.29 | 0.27 | 16 | 7/15 |
| SPY | 2002-10-31…2026-12-03 | 0.97 | 12.9 | +10.1% | +11.2% | -57.9% | -55.2% | 0.17 | 0.20 | 0.18 | 25 | 8/15 |
| IWM | 2002-10-31…2026-12-03 | 0.97 | 12.9 | +9.2% | +10.1% | -61.2% | -58.6% | 0.15 | 0.17 | 0.16 | 39 | 6/15 |
| TLT | 2002-10-31…2026-12-03 | 0.97 | 12.9 | +2.4% | +3.2% | -49.3% | -48.4% | 0.05 | 0.07 | 0.05 | 47 | 3/15 |
| GLD | 2005-02-24…2026-12-03 | 0.97 | 13.7 | +7.5% | +10.0% | -46.1% | -45.6% | 0.16 | 0.22 | 0.19 | 7 | 6/15 |
| AAPL | 2002-10-31…2026-12-03 | 0.97 | 12.9 | +32.1% | +35.4% | -62.5% | -60.9% | 0.51 | 0.58 | 0.55 | 20 | 7/15 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-05-18…2026-12-03 | 0.91 | 2.2 | +37.3% | +38.4% | -83.4% | -81.7% | 0.45 | 0.47 | 0.43 | 62 | 7/15 |
| RSP | 2003-08-05…2026-12-03 | 0.91 | 2.5 | +11.5% | +10.8% | -41.9% | -59.9% | 0.27 | 0.18 | 0.17 | 98 | 5/15 |
| QQQ | 2002-10-31…2026-12-03 | 0.91 | 2.5 | +15.3% | +15.6% | -37.6% | -53.4% | 0.41 | 0.29 | 0.26 | 96 | 7/15 |
| SPY | 2002-10-31…2026-12-03 | 0.91 | 2.5 | +11.1% | +11.2% | -40.9% | -55.2% | 0.27 | 0.20 | 0.18 | 92 | 5/15 |
| IWM | 2002-10-31…2026-12-03 | 0.91 | 2.5 | +10.8% | +10.1% | -42.5% | -58.6% | 0.26 | 0.17 | 0.15 | 96 | 6/15 |
| TLT | 2002-10-31…2026-12-03 | 0.91 | 2.5 | +1.3% | +3.2% | -46.5% | -48.4% | 0.03 | 0.07 | 0.06 | 5 | 2/15 |
| GLD | 2005-02-24…2026-12-03 | 0.90 | 2.7 | +6.2% | +10.0% | -46.7% | -45.6% | 0.13 | 0.22 | 0.20 | 2 | 3/15 |
| AAPL | 2002-10-31…2026-12-03 | 0.91 | 2.5 | +34.4% | +35.4% | -44.4% | -60.9% | 0.77 | 0.58 | 0.52 | 95 | 5/15 |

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
- extra:tlt: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 lag=0 sessions
- extra:vix: data/external/cboe_VIX.csv sha256:974ff31e9616e516 lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
