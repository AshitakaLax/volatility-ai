# Isolated evaluation: docs/algorithms/evals/nfci-growth-at-risk-gate/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: moderate** (the judge's verdict is final; see judge.md).

- skill +30 (median null percentile 65)
- breadth 38%, harm breadth 38%
- consistency across halves 31%
- robust min skill across parameter sets -98
- corrections: median excess vs buy-and-hold +0.00%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | +30 |
| Uplift vs null (median Calmar) | +0.006 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.012 / -0.5% / -0.0% |
| Corrections improved | 0 of 140 (median mean excess +0.0%) |
| Deflated Sharpe (median) | 0.99 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-03-16…2026-12-03 | 0.99 | 0.1 | +32.9% | +37.7% | -81.7% | -81.7% | 0.40 | 0.46 | 0.46 | 0 | 0/15 |
| RSP | 2003-06-03…2026-12-03 | 0.96 | 0.6 | +12.4% | +10.8% | -38.9% | -59.9% | 0.32 | 0.18 | 0.17 | 98 | 0/15 |
| QQQ | 1999-04-12…2026-12-03 | 0.96 | 0.6 | +10.3% | +10.1% | -85.8% | -83.0% | 0.12 | 0.12 | 0.11 | 68 | 0/21 |
| SPY | 1993-03-03…2026-12-03 | 0.96 | 0.5 | +10.8% | +10.6% | -50.3% | -55.2% | 0.21 | 0.19 | 0.18 | 94 | 0/22 |
| IWM | 2000-06-28…2026-12-03 | 0.96 | 0.6 | +9.1% | +8.0% | -41.5% | -58.6% | 0.22 | 0.14 | 0.13 | 97 | 0/15 |
| TLT | 2002-08-29…2026-12-03 | 0.96 | 0.6 | +1.3% | +3.2% | -50.8% | -48.4% | 0.03 | 0.07 | 0.06 | 0 | 0/15 |
| GLD | 2004-12-21…2026-12-03 | 0.95 | 0.6 | +7.6% | +9.8% | -45.6% | -45.6% | 0.17 | 0.21 | 0.21 | 4 | 0/15 |
| AAPL | 1981-01-15…2026-12-03 | 0.90 | 0.9 | +18.2% | +19.3% | -85.0% | -81.8% | 0.21 | 0.24 | 0.21 | 62 | 0/22 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-14…2026-12-03 | 0.77 | 2.9 | +47.5% | +35.5% | -58.0% | -81.7% | 0.82 | 0.43 | 0.34 | 100 | 8/15 |
| RSP | 2004-05-04…2026-12-03 | 0.73 | 2.9 | +12.1% | +10.3% | -30.3% | -59.9% | 0.40 | 0.17 | 0.13 | 100 | 8/15 |
| QQQ | 2000-03-10…2026-12-03 | 0.75 | 2.6 | +9.1% | +7.5% | -80.1% | -83.0% | 0.11 | 0.09 | 0.07 | 86 | 9/16 |
| SPY | 1994-01-31…2026-12-03 | 0.74 | 2.7 | +9.8% | +10.6% | -49.0% | -55.2% | 0.20 | 0.19 | 0.14 | 83 | 9/22 |
| IWM | 2001-05-31…2026-12-03 | 0.75 | 2.6 | +10.8% | +8.4% | -36.0% | -58.6% | 0.30 | 0.14 | 0.11 | 98 | 8/15 |
| TLT | 2003-08-01…2026-12-03 | 0.74 | 2.8 | +0.2% | +3.3% | -25.9% | -48.4% | 0.01 | 0.07 | 0.05 | 6 | 1/15 |
| GLD | 2005-11-21…2026-12-03 | 0.74 | 2.8 | +8.4% | +9.8% | -34.7% | -45.6% | 0.24 | 0.21 | 0.16 | 85 | 3/15 |
| AAPL | 1981-12-15…2026-12-03 | 0.77 | 2.3 | +16.7% | +21.2% | -81.2% | -81.8% | 0.21 | 0.26 | 0.19 | 60 | 8/22 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2010-03-16…2026-12-03 | 0.97 | 0.5 | +32.6% | +37.7% | -81.7% | -81.7% | 0.40 | 0.46 | 0.44 | 8 | 0/15 |
| RSP | 2003-06-03…2026-12-03 | 0.94 | 0.9 | +10.7% | +10.8% | -38.9% | -59.9% | 0.27 | 0.18 | 0.17 | 98 | 0/15 |
| QQQ | 1999-04-12…2026-12-03 | 0.92 | 1.1 | +9.9% | +10.1% | -78.3% | -83.0% | 0.13 | 0.12 | 0.11 | 78 | 4/21 |
| SPY | 1993-03-03…2026-12-03 | 0.93 | 0.9 | +9.5% | +10.6% | -47.2% | -55.2% | 0.20 | 0.19 | 0.18 | 84 | 4/22 |
| IWM | 2000-06-28…2026-12-03 | 0.94 | 0.9 | +7.5% | +8.0% | -41.5% | -58.6% | 0.18 | 0.14 | 0.13 | 94 | 0/15 |
| TLT | 2002-08-29…2026-12-03 | 0.94 | 0.8 | +1.1% | +3.2% | -50.8% | -48.4% | 0.02 | 0.07 | 0.06 | 0 | 0/15 |
| GLD | 2004-12-21…2026-12-03 | 0.94 | 0.9 | +9.0% | +9.8% | -42.1% | -45.6% | 0.21 | 0.21 | 0.20 | 66 | 0/15 |
| AAPL | 1981-01-15…2026-12-03 | 0.87 | 1.7 | +20.3% | +19.3% | -81.2% | -81.8% | 0.25 | 0.24 | 0.19 | 88 | 4/22 |

## Parameters: {"form": "c"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2015-01-05…2026-12-03 | 1.00 | 0.2 | +28.1% | +32.4% | -81.7% | -81.7% | 0.34 | 0.40 | 0.39 | 0 | 0/15 |
| RSP | 2015-01-05…2026-12-03 | 1.00 | 0.2 | +9.8% | +10.7% | -39.0% | -39.0% | 0.25 | 0.27 | 0.27 | 0 | 0/15 |
| QQQ | 2015-01-05…2026-12-03 | 1.00 | 0.2 | +16.6% | +17.9% | -35.1% | -35.1% | 0.47 | 0.51 | 0.51 | 1 | 0/15 |
| SPY | 2015-01-05…2026-12-03 | 1.00 | 0.2 | +12.2% | +13.2% | -33.7% | -33.7% | 0.36 | 0.39 | 0.39 | 0 | 0/15 |
| IWM | 2015-01-05…2026-12-03 | 1.00 | 0.2 | +8.0% | +8.7% | -41.1% | -41.1% | 0.19 | 0.21 | 0.21 | 2 | 0/15 |
| TLT | 2015-01-05…2026-12-03 | 1.00 | 0.2 | -1.2% | -1.1% | -48.6% | -48.4% | -0.03 | -0.02 | -0.02 | 33 | 0/15 |
| GLD | 2015-01-05…2026-12-03 | 1.00 | 0.2 | +9.1% | +9.7% | -34.9% | -34.9% | 0.26 | 0.28 | 0.28 | 4 | 0/15 |
| AAPL | 2015-01-05…2026-12-03 | 1.00 | 0.2 | +23.5% | +25.1% | -38.5% | -38.5% | 0.61 | 0.65 | 0.65 | 0 | 0/15 |

## Parameters: {"form": "d"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2015-01-05…2026-12-03 | 0.80 | 2.5 | +29.3% | +32.4% | -63.0% | -81.7% | 0.46 | 0.40 | 0.32 | 90 | 7/15 |
| RSP | 2015-01-05…2026-12-03 | 0.80 | 2.5 | +5.2% | +10.7% | -34.6% | -39.0% | 0.15 | 0.27 | 0.22 | 6 | 6/15 |
| QQQ | 2015-01-05…2026-12-03 | 0.80 | 2.5 | +14.3% | +17.9% | -25.6% | -35.1% | 0.56 | 0.51 | 0.43 | 90 | 6/15 |
| SPY | 2015-01-05…2026-12-03 | 0.80 | 2.5 | +8.7% | +13.2% | -29.3% | -33.7% | 0.30 | 0.39 | 0.32 | 37 | 6/15 |
| IWM | 2015-01-05…2026-12-03 | 0.80 | 2.5 | +4.6% | +8.7% | -38.4% | -41.1% | 0.12 | 0.21 | 0.17 | 17 | 7/15 |
| TLT | 2015-01-05…2026-12-03 | 0.80 | 2.5 | +0.6% | -1.1% | -30.5% | -48.4% | 0.02 | -0.02 | -0.02 | 88 | 1/15 |
| GLD | 2015-01-05…2026-12-03 | 0.80 | 2.5 | +7.1% | +9.7% | -26.8% | -34.9% | 0.27 | 0.28 | 0.24 | 58 | 3/15 |
| AAPL | 2015-01-05…2026-12-03 | 0.80 | 2.5 | +19.3% | +25.1% | -33.4% | -38.5% | 0.58 | 0.65 | 0.51 | 66 | 5/15 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:nfci: data/external/fred_NFCI.csv sha256:1c10101053787eca lag=0 sessions
- extra:anfci: data/external/fred_ANFCI.csv sha256:1f277a89c6e61cc4 lag=0 sessions
- extra:nfci_pit: data/external/alfred_NFCI_LEVEL.csv sha256:e85662420d3145a7 lag=0 sessions
- extra:nfci_pit_chg4: data/external/alfred_NFCI_CHG4.csv sha256:7439e603687eaf4c lag=0 sessions
- extra:nfci_pit_rank52: data/external/alfred_NFCI_RANK52.csv sha256:96d3bf27d8c1c5b2 lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
