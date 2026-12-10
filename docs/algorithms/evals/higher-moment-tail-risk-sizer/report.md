# Isolated evaluation: docs/algorithms/evals/higher-moment-tail-risk-sizer/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: marginal** (the judge's verdict is final; see judge.md).

- skill +22 (median null percentile 61)
- breadth 25%, harm breadth 0%
- consistency across halves 69%
- robust min skill across parameter sets +22
- corrections: median excess vs buy-and-hold +0.49%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | +22 |
| Uplift vs null (median Calmar) | +0.003 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.006 / -0.7% / +2.2% |
| Corrections improved | 74 of 135 (median mean excess +0.5%) |
| Deflated Sharpe (median) | 0.99 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.92 | 27.3 | +32.7% | +35.5% | -81.2% | -81.7% | 0.40 | 0.43 | 0.43 | 25 | 12/15 |
| RSP | 2004-05-04…2026-12-03 | 0.92 | 30.6 | +9.9% | +10.3% | -56.5% | -59.9% | 0.18 | 0.17 | 0.16 | 84 | 8/15 |
| QQQ | 2000-03-10…2026-12-03 | 0.92 | 29.3 | +6.9% | +7.5% | -81.4% | -83.0% | 0.09 | 0.09 | 0.08 | 54 | 13/16 |
| SPY | 1994-01-31…2026-12-03 | 0.92 | 30.2 | +9.9% | +10.6% | -52.3% | -55.2% | 0.19 | 0.19 | 0.18 | 74 | 10/22 |
| IWM | 2001-05-31…2026-12-03 | 0.92 | 30.0 | +8.2% | +8.4% | -55.2% | -58.6% | 0.15 | 0.14 | 0.14 | 82 | 10/15 |
| TLT | 2003-08-01…2026-12-03 | 0.92 | 31.3 | +2.8% | +3.3% | -44.9% | -48.4% | 0.06 | 0.07 | 0.06 | 68 | 7/15 |
| GLD | 2005-11-21…2026-12-03 | 0.92 | 28.3 | +8.2% | +9.8% | -44.0% | -45.6% | 0.19 | 0.21 | 0.20 | 20 | 6/15 |
| AAPL | 1991-01-03…2026-12-03 | 0.93 | 30.8 | +20.2% | +21.6% | -82.1% | -81.8% | 0.25 | 0.26 | 0.25 | 42 | 8/22 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.84 | 27.3 | +29.4% | +35.5% | -80.9% | -81.7% | 0.36 | 0.43 | 0.40 | 28 | 12/15 |
| RSP | 2004-05-04…2026-12-03 | 0.84 | 30.6 | +9.5% | +10.3% | -53.0% | -59.9% | 0.18 | 0.17 | 0.14 | 84 | 8/15 |
| QQQ | 2000-03-10…2026-12-03 | 0.84 | 29.3 | +6.2% | +7.5% | -79.9% | -83.0% | 0.08 | 0.09 | 0.08 | 56 | 13/16 |
| SPY | 1994-01-31…2026-12-03 | 0.85 | 30.2 | +9.0% | +10.6% | -49.4% | -55.2% | 0.18 | 0.19 | 0.16 | 76 | 10/22 |
| IWM | 2001-05-31…2026-12-03 | 0.84 | 30.0 | +7.9% | +8.4% | -51.7% | -58.6% | 0.15 | 0.14 | 0.12 | 83 | 10/15 |
| TLT | 2003-08-01…2026-12-03 | 0.84 | 31.3 | +2.2% | +3.3% | -41.4% | -48.4% | 0.05 | 0.07 | 0.04 | 68 | 7/15 |
| GLD | 2005-11-21…2026-12-03 | 0.85 | 28.3 | +6.5% | +9.8% | -42.5% | -45.6% | 0.15 | 0.21 | 0.18 | 20 | 6/15 |
| AAPL | 1991-01-03…2026-12-03 | 0.85 | 30.8 | +18.5% | +21.6% | -82.7% | -81.8% | 0.22 | 0.26 | 0.23 | 46 | 8/22 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.68 | 27.3 | +21.0% | +35.5% | -80.6% | -81.7% | 0.26 | 0.43 | 0.29 | 40 | 12/15 |
| RSP | 2004-05-04…2026-12-03 | 0.69 | 30.6 | +8.5% | +10.3% | -46.2% | -59.9% | 0.18 | 0.17 | 0.10 | 86 | 8/15 |
| QQQ | 2000-03-10…2026-12-03 | 0.69 | 29.3 | +4.5% | +7.5% | -77.1% | -83.0% | 0.06 | 0.09 | 0.05 | 64 | 13/16 |
| SPY | 1994-01-31…2026-12-03 | 0.70 | 30.2 | +7.2% | +10.6% | -44.9% | -55.2% | 0.16 | 0.19 | 0.11 | 84 | 10/22 |
| IWM | 2001-05-31…2026-12-03 | 0.68 | 30.0 | +6.9% | +8.4% | -46.1% | -58.6% | 0.15 | 0.14 | 0.08 | 88 | 10/15 |
| TLT | 2003-08-01…2026-12-03 | 0.67 | 31.3 | +1.0% | +3.3% | -39.9% | -48.4% | 0.03 | 0.07 | 0.01 | 65 | 7/15 |
| GLD | 2005-11-21…2026-12-03 | 0.69 | 28.3 | +3.1% | +9.8% | -48.0% | -45.6% | 0.07 | 0.21 | 0.12 | 15 | 6/15 |
| AAPL | 1991-01-03…2026-12-03 | 0.70 | 30.8 | +14.2% | +21.6% | -84.3% | -81.8% | 0.17 | 0.26 | 0.16 | 54 | 8/22 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:skew: data/external/cboe_SKEW.csv sha256:5cc575af7ed2d941 lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
