# Isolated evaluation: docs/algorithms/evals/cross-sectional-return-dispersion-gate/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: marginal** (the judge's verdict is final; see judge.md).

- skill +14 (median null percentile 57)
- breadth 12%, harm breadth 12%
- consistency across halves 75%
- robust min skill across parameter sets +14
- corrections: median excess vs buy-and-hold +6.50%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | +14 |
| Uplift vs null (median Calmar) | +0.012 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.040 / -2.6% / +3.1% |
| Corrections improved | 80 of 124 (median mean excess +6.5%) |
| Deflated Sharpe (median) | 0.99 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-03-16…2026-12-03 | 0.75 | 8.3 | +26.9% | +37.1% | -82.1% | -81.7% | 0.33 | 0.45 | 0.33 | 52 | 11/15 |
| RSP | 2004-06-03…2026-12-03 | 0.75 | 8.0 | +8.1% | +10.3% | -38.5% | -59.9% | 0.21 | 0.17 | 0.13 | 90 | 9/15 |
| QQQ | 2000-04-10…2026-12-03 | 0.76 | 7.5 | +5.4% | +7.9% | -81.9% | -81.2% | 0.07 | 0.10 | 0.07 | 44 | 11/15 |
| SPY | 2000-01-26…2026-12-03 | 0.76 | 7.5 | +5.7% | +8.2% | -56.8% | -55.2% | 0.10 | 0.15 | 0.11 | 38 | 13/17 |
| IWM | 2001-06-29…2026-12-03 | 0.77 | 7.4 | +5.6% | +8.4% | -42.7% | -58.6% | 0.13 | 0.14 | 0.11 | 74 | 11/15 |
| TLT | 2003-09-02…2026-12-03 | 0.75 | 7.9 | +0.4% | +3.2% | -40.1% | -48.4% | 0.01 | 0.07 | 0.05 | 12 | 5/15 |
| GLD | 2005-12-21…2026-12-03 | 0.75 | 7.8 | +7.4% | +9.7% | -38.9% | -45.6% | 0.19 | 0.21 | 0.16 | 68 | 8/15 |
| AAPL | 2000-01-26…2026-12-03 | 0.76 | 7.5 | +20.8% | +25.2% | -84.4% | -81.8% | 0.25 | 0.31 | 0.22 | 62 | 12/17 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-05-16…2026-12-03 | 0.73 | 4.6 | +24.0% | +36.3% | -72.3% | -81.7% | 0.33 | 0.44 | 0.34 | 48 | 10/15 |
| RSP | 2004-08-04…2026-12-03 | 0.72 | 4.5 | +8.4% | +10.5% | -33.7% | -59.9% | 0.25 | 0.17 | 0.13 | 98 | 8/15 |
| QQQ | 2000-06-09…2026-12-03 | 0.74 | 4.3 | +6.6% | +8.5% | -73.3% | -80.5% | 0.09 | 0.11 | 0.08 | 60 | 10/15 |
| SPY | 2000-03-27…2026-12-03 | 0.74 | 4.2 | +6.4% | +8.0% | -46.2% | -55.2% | 0.14 | 0.14 | 0.11 | 70 | 11/16 |
| IWM | 2001-08-29…2026-12-03 | 0.74 | 4.3 | +7.1% | +8.7% | -34.8% | -58.6% | 0.20 | 0.15 | 0.11 | 89 | 9/15 |
| TLT | 2003-10-30…2026-12-03 | 0.73 | 4.3 | +0.6% | +3.2% | -41.0% | -48.4% | 0.01 | 0.07 | 0.05 | 18 | 5/15 |
| GLD | 2006-02-23…2026-12-03 | 0.73 | 4.2 | +8.8% | +9.2% | -36.7% | -45.6% | 0.24 | 0.20 | 0.15 | 91 | 5/15 |
| AAPL | 2000-03-27…2026-12-03 | 0.74 | 4.2 | +19.7% | +24.4% | -80.3% | -81.2% | 0.25 | 0.30 | 0.21 | 70 | 10/16 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:XLK: data/external/yahoo_XLK.csv sha256:362349b167014d25 lag=0 sessions
- extra:XLF: data/external/yahoo_XLF.csv sha256:8707fcd341968571 lag=0 sessions
- extra:XLV: data/external/yahoo_XLV.csv sha256:333a3b2ad5769411 lag=0 sessions
- extra:XLE: data/external/yahoo_XLE.csv sha256:110d3ee1790aca28 lag=0 sessions
- extra:XLI: data/external/yahoo_XLI.csv sha256:aab4be1ae754ecd6 lag=0 sessions
- extra:XLY: data/external/yahoo_XLY.csv sha256:10c799cbfec91ed4 lag=0 sessions
- extra:XLP: data/external/yahoo_XLP.csv sha256:309bcd3d783ffcc9 lag=0 sessions
- extra:XLU: data/external/yahoo_XLU.csv sha256:3b6272a11ca10ed5 lag=0 sessions
- extra:XLB: data/external/yahoo_XLB.csv sha256:ab36b10c2f44004c lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
