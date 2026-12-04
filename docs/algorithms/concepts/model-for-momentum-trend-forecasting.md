---
name: model-for-momentum-trend-forecasting
title: Model for momentum/trend forecasting
description: >-
  Concept page for ranked-list rows titled "model for momentum/trend forecasting", which name no
  method; this page judges the task. Time-series momentum, a security's own past return
  predicting its next, is one of the best-documented effects in finance; for this book it can
  act only as a long-or-cash overlay or a rotation. The long-or-cash form runs as
  `catalog_exposure:tsmom`; direction regimes measured poorly on the TQQQ grid. Needs daily
  closes.
kind: concept
rank: 844
family: Momentum / trend forecasting
roles: [signal, regime_filter, forecaster]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, bond_etfs, commodity_etfs, futures, individual_stocks]
project_fit: candidate
implemented: partial
strategy_ids: [catalog_exposure:tsmom]
code: [research.catalog.trend_following:tsmom_weights, research.strategies.trend_regimes:sma_risk_on]
related: [RK1, RK2, RK3, RK17, V16, X1]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Model for momentum/trend forecasting

**Concept page** · shared by **13** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #844) ·
researched 2026-10-30 · revised 2026-12-03

## At a glance

The title names no method beyond "model", so this page judges the task itself: forecast direction or
relative strength from past prices and turn the forecast into exposure or rankings. Time-series momentum, a
security's own past return predicting its next, is one of the best-documented effects in finance and has paid
in most large equity drawdowns (MOP 2012; Hurst et al. 2017). It needs daily closes. In this repository the
task is covered by RK1 and its relatives: the long-or-cash TSMOM book `catalog_exposure:tsmom`, the SMA200
regime (V16, `--regime sma`) and the intraday momentum gate (X1). Verdict: candidate, best as a re-entry
permission (RK1's conclusion); the caveat is L1: direction regimes on the TQQQ grid measured CAGR/max DD
0.06–0.63 against NATR's 1.30–1.40.

## What this page covers

The CSV rates every member *low confidence, reconstructed from the title*; with no method named, this page
researches the task.

## The task and its methods

See [Time-Series Momentum](../time-series-momentum-tsmom.md) (RK1) for the rule, its variants and the
repository's measurements; the concept pages for each method (Kalman/l1, adaptive, Bayesian, robust,
fractional, multi-scale) cover the method-specific forms.

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | the forecast (required) | sessions before D | present | — |
| Stock universe | `stock_universe` | stock-predictor members | members as of each date | missing | ask the user |

## How it influences the outcome

* **Channel:** exposure timing (`signal`, `regime_filter`).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-or-cash TSMOM book | `catalog_exposure:tsmom` | allowed | built, unmeasured |
| SMA200 regime | `--regime sma` | allowed | built; measured with lookahead (V16) |
| Re-entry permission | as Ultimate's bear filter | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `futures`, `index_etfs`, `bond_etfs`, `commodity_etfs` | yes | published (MOP 2012) | futures out of scope |
| `leveraged_etfs` | poorly as a grid regime | measured (L1) | in scope |
| `individual_stocks` | weak | mechanism | in scope |

## Evidence

### For

* **Moskowitz, Ooi & Pedersen (2012)**: 58 futures and forwards. (Standard reference.)
* **Hurst, Ooi & Pedersen (2017)**: positive in 8 of the 10 largest 60/40 drawdowns. (Abstract.)

### Against, and what it means here

* **Daniel & Moskowitz (2016)**: momentum crashes in rebounds. (Abstract.)
* Few independent episodes on one fund.

### What this repository has measured

See RK1: direction regimes on the TQQQ grid (L1); TSMOM filters on RSP/QQQ Calmar 0.23–0.47 (ultimate-rsp.md
A1).

## Evaluation

See RK1's pre-registered screen.

## Influence ranking

Unrated.

## Failure modes

1. **Late exit, late re-entry.**
2. **Liquidation cost** at each flip on the grid.

## Related and equivalent algorithms

* [Time-Series Momentum](../time-series-momentum-tsmom.md) (RK1), [Vol-Scaled Trend](../volatility-scaled-trend-following.md)
  (RK2), [Dual Momentum](../dual-momentum-absolute-relative.md) (RK3), [10-Month MA](../10-month-moving-average-risk-filter.md)
  (RK17).
* V16, X1.

## Open questions

* See RK1.

## References

Full texts could not be opened from the research environment; each item says what was checked. Not
re-searched in the 2026-12-03 revision.

* Moskowitz, T. J., Ooi, Y. H., Pedersen, L. H. (2012). "Time series momentum." *JFE* 104(2). Standard
  reference.
* Hurst, B., Ooi, Y. H., Pedersen, L. H. (2017). "A Century of Evidence on Trend-Following Investing." *JPM*.
  Abstract.
* Daniel, K., Moskowitz, T. J. (2016). "Momentum crashes." *JFE* 122(2), 221–247. Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 844 | Dynamic Scholarly Equities Momentum Predictor MK-3 | Topological data analysis / Clustering / Statistical arbitrage | 2039 | 1810 | No |
| 845 | Dynamic Scholarly Equities Momentum Predictor MK-63 | Topological data analysis / Clustering / Statistical arbitrage | 2047 | 1813 | No |
| 1190 | Transformer-Based Scholarly Equities Momentum Predictor Ver-19 | Riemannian manifold / Metric optimization / Stock portfolio | 8172 | 430 | No |
| 1194 | Transformer-Based Scholarly Equities Momentum Predictor Ver-119 | Riemannian manifold / Metric optimization / Stock portfolio | 6453 | 2771 | No |
| 1600 | Advanced Scholarly Trend-Following ETF System MK-20 | Fractional calculus / ETF trend following | 3815 | 2122 | No |
| 1602 | Cross-Sectional Scholarly Equities Momentum Predictor MK-48 | Point processes / Recurrent neural networks / Volatility | 5375 | 1812 | No |
| 1608 | Advanced Scholarly Trend-Following ETF System MK-80 | Fractional calculus / ETF trend following | 3818 | 2125 | No |
| 1620 | Advanced Scholarly Trend-Following ETF System Ver-50 | Neural operators / Continuous normalizing flows / ETF rotation | 9264 | 7564 | No |
| 1631 | Deep Scholarly Trend-Following ETF System Ver-90 | Neural operators / Continuous normalizing flows / ETF rotation | 5800 | 2130 | No |
| 1632 | Generative Scholarly Equities Momentum Predictor Ver-99 | Riemannian manifold / Metric optimization / Stock portfolio | 2064 | 434 | No |
| 1644 | Advanced Scholarly Trend-Following ETF System Ver-150 | Neural operators / Continuous normalizing flows / ETF rotation | 5802 | 2132 | No |
| 1655 | Deep Scholarly Trend-Following ETF System Ver-190 | Neural operators / Continuous normalizing flows / ETF rotation | 7626 | 2894 | No |
| 1656 | Generative Scholarly Equities Momentum Predictor Ver-199 | Riemannian manifold / Metric optimization / Stock portfolio | 3843 | 439 | No |
