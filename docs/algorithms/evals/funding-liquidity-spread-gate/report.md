# Isolated evaluation: docs/algorithms/evals/funding-liquidity-spread-gate/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: moderate** (the judge's verdict is final; see judge.md).

- skill +32 (median null percentile 66)
- breadth 38%, harm breadth 12%
- consistency across halves 69%
- robust min skill across parameter sets +32
- corrections: median excess vs buy-and-hold +3.04%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | +32 |
| Uplift vs null (median Calmar) | +0.015 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.011 / -1.1% / +4.6% |
| Corrections improved | 53 of 120 (median mean excess +3.0%) |
| Deflated Sharpe (median) | 0.98 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.86 | 13.6 | +35.4% | +35.5% | -68.1% | -81.7% | 0.52 | 0.43 | 0.37 | 94 | 7/15 |
| RSP | 2004-05-04…2026-12-03 | 0.87 | 12.0 | +10.4% | +10.3% | -51.4% | -59.9% | 0.20 | 0.17 | 0.14 | 90 | 7/15 |
| QQQ | 2001-01-10…2026-12-03 | 0.87 | 11.8 | +9.2% | +10.7% | -69.3% | -70.4% | 0.13 | 0.15 | 0.13 | 54 | 7/15 |
| SPY | 2001-01-10…2026-12-03 | 0.87 | 11.8 | +8.0% | +8.9% | -49.9% | -55.2% | 0.16 | 0.16 | 0.13 | 78 | 8/15 |
| IWM | 2001-05-31…2026-12-03 | 0.87 | 11.9 | +9.6% | +8.4% | -51.0% | -58.6% | 0.19 | 0.14 | 0.12 | 96 | 7/15 |
| TLT | 2003-08-01…2026-12-03 | 0.87 | 11.6 | +2.0% | +3.3% | -44.4% | -48.4% | 0.04 | 0.07 | 0.05 | 41 | 4/15 |
| GLD | 2005-11-21…2026-12-03 | 0.86 | 12.9 | +7.5% | +9.8% | -55.0% | -45.6% | 0.14 | 0.21 | 0.17 | 22 | 5/15 |
| AAPL | 2001-01-10…2026-12-03 | 0.87 | 11.8 | +25.1% | +32.2% | -72.4% | -60.9% | 0.35 | 0.53 | 0.45 | 2 | 8/15 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2019-04-08…2026-12-03 | 0.86 | 19.0 | +35.8% | +29.8% | -80.6% | -81.7% | 0.44 | 0.37 | 0.31 | 80 | 4/10 |
| RSP | 2019-04-08…2026-12-03 | 0.86 | 19.0 | +13.4% | +11.8% | -21.4% | -39.0% | 0.63 | 0.30 | 0.24 | 98 | 3/10 |
| QQQ | 2019-04-08…2026-12-03 | 0.86 | 19.0 | +18.2% | +19.1% | -35.1% | -35.1% | 0.52 | 0.54 | 0.45 | 68 | 4/10 |
| SPY | 2019-04-08…2026-12-03 | 0.86 | 19.0 | +14.5% | +14.7% | -24.5% | -33.7% | 0.59 | 0.44 | 0.36 | 93 | 4/10 |
| IWM | 2019-04-08…2026-12-03 | 0.86 | 19.0 | +13.0% | +9.0% | -32.1% | -41.1% | 0.41 | 0.22 | 0.18 | 96 | 3/10 |
| TLT | 2019-04-08…2026-12-03 | 0.86 | 19.0 | -0.3% | -2.8% | -42.2% | -48.4% | -0.01 | -0.06 | -0.07 | 97 | 2/10 |
| GLD | 2019-04-08…2026-12-03 | 0.86 | 19.0 | +9.4% | +14.5% | -34.9% | -34.9% | 0.27 | 0.41 | 0.34 | 20 | 1/10 |
| AAPL | 2019-04-08…2026-12-03 | 0.86 | 19.0 | +32.2% | +29.9% | -31.6% | -33.4% | 1.02 | 0.90 | 0.73 | 96 | 5/10 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.53 | 10.8 | +16.2% | +35.5% | -58.1% | -81.7% | 0.28 | 0.43 | 0.23 | 69 | 10/15 |
| RSP | 2004-05-04…2026-12-03 | 0.55 | 9.8 | +7.1% | +10.3% | -23.0% | -59.9% | 0.31 | 0.17 | 0.10 | 94 | 8/15 |
| QQQ | 2001-01-10…2026-12-03 | 0.55 | 10.1 | +3.8% | +10.7% | -64.3% | -70.4% | 0.06 | 0.15 | 0.09 | 24 | 10/15 |
| SPY | 2001-01-10…2026-12-03 | 0.55 | 10.1 | +4.4% | +8.9% | -37.9% | -55.2% | 0.12 | 0.16 | 0.09 | 64 | 10/15 |
| IWM | 2001-05-31…2026-12-03 | 0.55 | 10.2 | +4.5% | +8.4% | -31.6% | -58.6% | 0.14 | 0.14 | 0.07 | 84 | 8/15 |
| TLT | 2003-08-01…2026-12-03 | 0.56 | 10.2 | +0.9% | +3.3% | -30.1% | -48.4% | 0.03 | 0.07 | 0.03 | 50 | 3/15 |
| GLD | 2005-11-21…2026-12-03 | 0.52 | 10.1 | +4.3% | +9.8% | -34.2% | -45.6% | 0.13 | 0.21 | 0.13 | 48 | 4/15 |
| AAPL | 2001-01-10…2026-12-03 | 0.55 | 10.1 | +19.3% | +32.2% | -43.8% | -60.9% | 0.44 | 0.53 | 0.30 | 91 | 8/15 |

## Parameters: {"form": "c"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.87 | 34.7 | +38.6% | +35.5% | -83.2% | -81.7% | 0.46 | 0.43 | 0.36 | 83 | 10/15 |
| RSP | 2004-05-04…2026-12-03 | 0.85 | 33.7 | +12.1% | +10.3% | -43.9% | -59.9% | 0.28 | 0.17 | 0.12 | 100 | 8/15 |
| QQQ | 2000-03-10…2026-12-03 | 0.86 | 31.6 | +6.3% | +7.5% | -85.1% | -83.0% | 0.07 | 0.09 | 0.06 | 70 | 8/16 |
| SPY | 1998-01-06…2026-12-03 | 0.86 | 30.8 | +8.1% | +9.1% | -51.4% | -55.2% | 0.16 | 0.17 | 0.10 | 94 | 9/22 |
| IWM | 2001-05-31…2026-12-03 | 0.86 | 32.5 | +8.8% | +8.4% | -46.6% | -58.6% | 0.19 | 0.14 | 0.09 | 98 | 9/15 |
| TLT | 2003-08-01…2026-12-03 | 0.85 | 34.0 | +0.7% | +3.3% | -45.3% | -48.4% | 0.02 | 0.07 | 0.02 | 44 | 4/15 |
| GLD | 2005-11-21…2026-12-03 | 0.86 | 32.1 | +7.6% | +9.8% | -45.4% | -45.6% | 0.17 | 0.21 | 0.14 | 75 | 6/15 |
| AAPL | 1998-01-06…2026-12-03 | 0.86 | 30.8 | +23.3% | +31.9% | -86.1% | -81.8% | 0.27 | 0.39 | 0.30 | 23 | 7/22 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:fsi_funding: data/external/ofr_FSI_FUNDING.csv sha256:adcf32a15e4b81b0 lag=0 sessions
- extra:sofr: data/external/fred_SOFR.csv sha256:c742b5de76f2f33a lag=0 sessions
- extra:dgs3mo: data/external/fred_DGS3MO.csv sha256:034fe2c164b166d3 lag=0 sessions
- extra:dcpf3m: data/external/fred_DCPF3M.csv sha256:4b9df6e67d490dbb lag=0 sessions
- extra:dtb3: data/external/fred_DTB3.csv sha256:8975ccc76a348b35 lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
