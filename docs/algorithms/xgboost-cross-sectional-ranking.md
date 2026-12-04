---
name: xgboost-cross-sectional-ranking
title: XGBoost Cross-Sectional Ranking
description: >-
  Train a gradient-boosted tree model (XGBoost, LightGBM; a LambdaRank loss here) to rank assets
  by next-period return and hold the top k. Trees and neural networks were the best
  cross-sectional forecasters in the largest academic comparison, but the evidence is
  long-short, equal-weighted and before costs, and turnover is the practical enemy. Reach for
  it as a learned score for an ETF rotation only after plain relative strength is measured.
  Needs daily closes of the universe.
kind: algorithm
id: RK214
rank: 214
family: Machine learning / ranking
roles: [allocator, forecaster]
inputs: [multi_asset_closes, trained_model]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks, sector_etfs, index_etfs]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:lambdarank]
code: [research.strategies.allocator_library:lambdarank, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.technical_ml:train_ranker, research.catalog.technical_ml:rank_select, research.catalog.technical_ml:relevance_labels]
related: [RK7, RK290, RK291, RK216, RK98]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# XGBoost Cross-Sectional Ranking

**Ledger ID RK214** · rank 214 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Train a gradient-boosted tree model to predict relative returns, or with a ranking loss, and hold the top of
the ranking. In the largest academic comparison (Gu, Kelly & Xiu 2020), trees and neural networks were the
best cross-sectional forecasters, through nonlinear interactions of momentum, liquidity and volatility
signals; Krauss, Do & Huck (2017) report 0.45% a day before costs on S&P 500 constituents, declining in
recent years. It needs daily closes of the universe. It is built as the `lambdarank` allocator (LightGBM
LambdaRank on lagged-return features, 750-session training, top 3, backtest only), unmeasured. Verdict:
candidate, but X3's plain relative-strength rotation is unmeasured, so a learned ranker is not the next step;
the caveat is long-short, pre-cost evidence and turnover.

## The rule

### As published (Gu, Kelly & Xiu 2020; practitioner LambdaRank)

```text
features x_i,t (momentum, volatility, liquidity, ...); target = next-period return rank (or LambdaRank loss)
fit on rolling training windows with purged validation; each period hold the top k by predicted score
```

Here: `allocator_library.lambdarank(closes, horizon=21, train=750, k=3)` via `technical_ml.train_ranker`,
`relevance_labels`, `rank_select`.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Plain momentum ranking | no model | RK7 |
| Random forest / boosted classifier | per-asset direction | RK290, RK291 |
| Top-K with dropout | turnover cap | RK216 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | features and labels (required) | labels only inside training windows before the decision | present for core ETFs | — |
| The ranker | `trained_model` | scores | refitted walk-forward | built in the allocator | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) from a learned `forecaster`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF ranking allocator | `python -m tools.portfolio_book --allocator lambdarank` | allowed; backtest only (roadmap §1) | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | yes (long-short, pre-cost) | published (Gu et al. 2020; Krauss et al. 2017) | in scope; universe missing |
| `sector_etfs`, `index_etfs` | unknown | mechanism | in scope; a small cross-section |

## Evidence

### For

* **Gu, Kelly & Xiu (2020)**, *RFS* 33(5): trees and nets forecast best; momentum, liquidity and volatility
  dominate; gains in some cases double regression strategies. (Abstract.)
* **Krauss, Do & Huck (2017)**, *EJOR* 259(2): ensemble of nets, boosted trees and forests on S&P 500
  constituents, 1992–2015, over 0.45% a day before costs, declining. (Abstract.)

### Against, and what it means here

* Out-of-sample rank IC and net returns are what count; turnover can be excessive.
* Most gains are long-short, equal-weighted and pre-cost.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; compare against `cross_sectional_momentum` on the same universe in `allocator` mode.

## Influence ranking

Unrated.

## Failure modes

1. **Turnover** consuming the edge.
2. **Overfitting** in a small cross-section.

## Related and equivalent algorithms

* [Cross-Sectional Momentum](cross-sectional-momentum.md) (RK7): the model-free baseline.
* [Random Forest](random-forest-return-classification.md) (RK290), [Gradient-Boosted Trees](gradient-boosted-trees-return-prediction.md)
  (RK291), [Top-K Dropout](top-k-with-dropout-portfolio-rotation.md) (RK216),
  [Domain-Adversarial Momentum](adversarial-domain-generalization-cross-market-momentum.md) (RK98).

## Open questions

* Does a learned score beat trailing return on the sector ETFs?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Gu, S., Kelly, B., Xiu, D. (2020). "Empirical Asset Pricing via Machine Learning." *Review of Financial
  Studies* 33(5), 2223–2273. Abstract.
* Krauss, C., Do, X. A., Huck, N. (2017). "Deep neural networks, gradient-boosted trees, random forests:
  Statistical arbitrage on the S&P 500." *European Journal of Operational Research* 259(2), 689–702.
  Abstract.
* Chen, T., Guestrin, C. (2016). "XGBoost: A Scalable Tree Boosting System." KDD 2016. Standard reference.
