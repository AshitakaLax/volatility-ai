---
name: dynamic-copula-quantile-regression-neural-network-alpha-model
title: Dynamic Copula-Quantile Regression Neural Network Alpha Model
description: >-
  Forecast each stock's full return distribution with quantile neural networks and tie
  the margins together with a dynamic copula to rank stocks. Quantile networks for
  return distributions have recent support: across US and international markets, the
  means and variances they imply beat standard models out of sample.
kind: algorithm
id: RK388
rank: 388
family: Econometric copulas / Quantile regression / Deep learning
roles: [signal]
inputs: [macro_releases, fundamentals, stock_universe, trained_model, ohlcv_daily]
timeframe: daily
asset_classes: [individual_stocks, stock_universe]
project_fit: out_of_scope
implemented: research
strategy_ids: []
code: [research.catalog.cross_section:QuantileNetwork, research.catalog.cross_section:copula_quantile_rank]
related: [RK296, RK94]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Dynamic Copula-Quantile Regression Neural Network Alpha Model

**Ledger ID RK388** · rank 388 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-28

| | |
|---|---|
| Family | Econometric copulas / Quantile regression / Deep learning |
| Potential effectiveness rank | 388 (1 = strongest) |
| AI implementability rank | 243 (1 = easiest) |
| Retail advantage rank | 167 (1 = strongest) |
| Fit with this project | ⛔ (stock-level alpha) |
| Implemented in volatility-ai | **Research code** in `research.catalog.cross_section`: `QuantileNetwork`, `copula_quantile_rank`; tested on synthetic data, not wired into the engine. |
| Related ledger entries | RK296, RK94 |

## In one paragraph

Forecast each stock's full return distribution with quantile neural
networks and tie the margins together with a dynamic copula to rank
stocks. Quantile networks for return distributions have recent support:
across US and international markets, the means and variances they imply
beat standard models out of sample. I found no study adding the copula
layer for alpha, and the CSV's reference, arXiv 2001.05432, could not be
identified.

## Evidence

* **Baruník, Hronec & Tobek, "Forecasting stock return distributions
  around the globe with quantile neural networks" (arXiv 2408.07497):**
  two-stage quantile network with spline interpolation; significantly
  better out-of-sample mean and variance forecasts than standard models
  in US and international markets. No copula. (Abstract.)
* **No study found** combining quantile networks with a copula for
  alpha.

## Against, and failure modes

* The copula layer adds estimation error that a ranking does not need.

## Fit with volatility-ai

A cross-sectional stock-selection model; this project trades one
leveraged index ETF and has no stock universe, fundamentals or relation
data.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Baruník, J., Hronec, M., Tobek, O. "Forecasting stock return
  distributions around the globe with quantile neural networks."
  <https://arxiv.org/abs/2408.07497>. Abstract.
