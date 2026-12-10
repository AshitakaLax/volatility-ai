# Isolated evaluation: docs/algorithms/evals/gold-to-platinum-ratio/signal.py:signal

*2026-12-05 · mode exposure · execution next_close · costs 5 bps per unit turnover · cash yield 0.00% · null: 200 circular shifts (seed 7) · corrections from QQQ*

**Suggested tier: harmful** (the judge's verdict is final; see judge.md).

- skill -56 (median null percentile 22)
- breadth 25%, harm breadth 50%
- consistency across halves 25%
- robust min skill across parameter sets -58
- corrections: median excess vs buy-and-hold -2.20%

| | |
|---|---|
| Causality audit | pass |
| Core assets | AAPL, GLD, IWM, QQQ, RSP, SPY, TLT, TQQQ |
| Skill score | -56 |
| Uplift vs null (median Calmar) | -0.020 |
| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | -0.026 / +1.0% / -6.2% |
| Corrections improved | 18 of 120 (median mean excess -2.2%) |
| Deflated Sharpe (median) | 0.99 |

## Parameters: {"form": "p"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-11…2026-12-03 | 1.15 | 8.9 | +32.4% | +35.6% | -87.3% | -81.7% | 0.37 | 0.44 | 0.42 | 6 | 0/15 |
| RSP | 2011-01-10…2026-12-03 | 1.15 | 8.9 | +12.9% | +11.9% | -46.6% | -39.0% | 0.28 | 0.31 | 0.30 | 12 | 1/15 |
| QQQ | 2011-01-10…2026-12-03 | 1.15 | 8.9 | +19.5% | +18.0% | -39.9% | -35.1% | 0.49 | 0.51 | 0.50 | 32 | 0/15 |
| SPY | 2011-01-10…2026-12-03 | 1.15 | 8.9 | +15.0% | +13.7% | -40.6% | -33.7% | 0.37 | 0.41 | 0.40 | 10 | 0/15 |
| IWM | 2011-01-10…2026-12-03 | 1.15 | 8.9 | +9.8% | +9.7% | -49.5% | -41.1% | 0.20 | 0.24 | 0.23 | 8 | 0/15 |
| TLT | 2011-01-10…2026-12-03 | 1.15 | 8.9 | +2.4% | +2.0% | -56.0% | -48.4% | 0.04 | 0.04 | 0.04 | 75 | 9/15 |
| GLD | 2011-01-10…2026-12-03 | 1.15 | 8.9 | +7.1% | +6.1% | -49.8% | -45.6% | 0.14 | 0.13 | 0.13 | 84 | 7/15 |
| AAPL | 2011-01-10…2026-12-03 | 1.15 | 8.9 | +28.6% | +25.0% | -44.4% | -43.8% | 0.64 | 0.57 | 0.57 | 92 | 1/15 |

## Parameters: {"form": "a"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-11…2026-12-03 | 0.59 | 8.9 | +9.7% | +35.6% | -70.3% | -81.7% | 0.14 | 0.44 | 0.26 | 12 | 10/15 |
| RSP | 2011-01-10…2026-12-03 | 0.59 | 8.9 | +5.0% | +11.9% | -38.5% | -39.0% | 0.13 | 0.31 | 0.20 | 18 | 7/15 |
| QQQ | 2011-01-10…2026-12-03 | 0.59 | 8.9 | +7.6% | +18.0% | -28.6% | -35.1% | 0.26 | 0.51 | 0.33 | 30 | 10/15 |
| SPY | 2011-01-10…2026-12-03 | 0.59 | 8.9 | +6.0% | +13.7% | -32.8% | -33.7% | 0.18 | 0.41 | 0.25 | 16 | 10/15 |
| IWM | 2011-01-10…2026-12-03 | 0.59 | 8.9 | +2.6% | +9.7% | -42.1% | -41.1% | 0.06 | 0.24 | 0.14 | 13 | 9/15 |
| TLT | 2011-01-10…2026-12-03 | 0.59 | 8.9 | +2.6% | +2.0% | -45.5% | -48.4% | 0.06 | 0.04 | 0.02 | 72 | 4/15 |
| GLD | 2011-01-10…2026-12-03 | 0.59 | 8.9 | +4.9% | +6.1% | -30.8% | -45.6% | 0.16 | 0.13 | 0.07 | 84 | 6/15 |
| AAPL | 2011-01-10…2026-12-03 | 0.59 | 8.9 | +15.6% | +25.0% | -33.4% | -43.8% | 0.47 | 0.57 | 0.35 | 80 | 9/15 |

## Parameters: {"form": "b"}

| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | Null median | Null pct | Corrections (improved/n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| TQQQ | 2011-02-11…2026-12-03 | 1.15 | 9.6 | +31.5% | +35.6% | -88.0% | -81.7% | 0.36 | 0.44 | 0.42 | 2 | 0/15 |
| RSP | 2004-05-03…2026-12-03 | 1.13 | 10.9 | +10.7% | +10.3% | -66.9% | -59.9% | 0.16 | 0.17 | 0.17 | 18 | 1/15 |
| QQQ | 2001-08-31…2026-12-03 | 1.12 | 10.3 | +13.4% | +13.1% | -60.6% | -53.4% | 0.22 | 0.24 | 0.24 | 22 | 0/15 |
| SPY | 2001-08-31…2026-12-03 | 1.12 | 10.3 | +10.0% | +9.7% | -62.4% | -55.2% | 0.16 | 0.18 | 0.18 | 21 | 0/15 |
| IWM | 2001-08-31…2026-12-03 | 1.12 | 10.3 | +8.4% | +8.7% | -66.7% | -58.6% | 0.13 | 0.15 | 0.14 | 7 | 0/15 |
| TLT | 2003-07-31…2026-12-03 | 1.13 | 10.8 | +3.3% | +3.2% | -55.6% | -48.4% | 0.06 | 0.07 | 0.06 | 27 | 9/15 |
| GLD | 2005-11-18…2026-12-03 | 1.13 | 10.8 | +11.1% | +9.8% | -49.8% | -45.6% | 0.22 | 0.21 | 0.21 | 78 | 7/15 |
| AAPL | 2001-08-31…2026-12-03 | 1.12 | 10.3 | +35.8% | +32.9% | -69.4% | -60.9% | 0.52 | 0.54 | 0.55 | 22 | 2/15 |

## Data

- TQQQ: data/external/yahoo_TQQQ.csv sha256:74bd91bf9da7ddad rows=4229 2010-02-11..2026-12-03 cols=close,volume
- RSP: data/external/yahoo_RSP.csv sha256:4770298d974c63e0 rows=5937 2003-05-01..2026-12-03 cols=close,volume
- QQQ: data/external/yahoo_QQQ.csv sha256:439d53299567b374 rows=6978 1999-03-10..2026-12-03 cols=close,volume
- SPY: data/external/yahoo_SPY.csv sha256:346be9aa5f781ba6 rows=8520 1993-01-29..2026-12-03 cols=close,volume
- IWM: data/external/yahoo_IWM.csv sha256:eb26f7ab6bb25ce4 rows=6670 2000-05-26..2026-12-03 cols=close,volume
- TLT: data/external/yahoo_TLT.csv sha256:4e0243a4b28aa249 rows=6127 2002-07-30..2026-12-03 cols=close,volume
- GLD: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 rows=5545 2004-11-18..2026-12-03 cols=close,volume
- AAPL: data/external/yahoo_AAPL.csv sha256:b515817915e6ba2c rows=11587 1980-12-12..2026-12-03 cols=close,volume
- extra:gld: data/external/yahoo_GLD.csv sha256:946cc19baa08ecb3 lag=0 sessions
- extra:pplt: data/external/yahoo_PPLT.csv sha256:c828a3e3806b16e0 lag=0 sessions
- extra:gcf: data/external/yahoo_GCF.csv sha256:073620f21a67274b lag=0 sessions
- extra:plf: data/external/yahoo_PLF.csv sha256:341777287c5efa9a lag=0 sessions

Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.
