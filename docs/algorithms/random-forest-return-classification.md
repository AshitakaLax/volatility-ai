---
name: random-forest-return-classification
title: Random Forest Return Classification
description: >-
  Train a random forest to classify the next period's return direction (or cross-sectional
  rank) from lagged-return and volatility features, refitted walk-forward. The strongest single
  model on S&P 500 constituents in one comparison (0.43% a day before costs, fading after the
  early 2000s). Built as a grid gate (`rk290_random_forest`) and an exposure book
  (`catalog_exposure:random_forest`); interchangeable with the LightGBM learners here, whose
  measured AUCs are weak. Needs daily closes.
kind: algorithm
id: RK290
rank: 290
family: Machine learning / classification
roles: [signal, entry_gate, forecaster]
inputs: [ohlcv_daily, trained_model]
timeframe: daily
asset_classes: [stock_universe, individual_stocks, index_etfs, leveraged_etfs]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk290_random_forest, catalog_exposure:random_forest]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:RandomForestGate, research.catalog.technical_ml:random_forest_signal, research.catalog.technical_ml:lag_feature_matrix]
related: [RK291, RK214, RK271, RK294, V13, V14]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Random Forest Return Classification

**Ledger ID RK290** · rank 290 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Train an ensemble of decision trees to classify the next period's return (up or down, or top versus bottom of
the cross-section) from engineered features. On S&P 500 constituents the random forest was the strongest
single model in one comparison (about 0.43% a day before costs, 1992–2015; Krauss, Do & Huck 2017), with
profits fading after the early 2000s. It needs daily closes. It is built as the grid gate
`rk290_random_forest` (`RandomForestGate`) and as `catalog_exposure:random_forest` (lags 1–21, 100 trees,
refit every 28 days on sessions before the bucket, long when P(up) > 0.55), unmeasured. Verdict: reference
only; the repository's LightGBM sizers (V13, V14) reached AUCs of 0.52–0.63 with no P&L link yet, and a
random forest is an interchangeable learner that would not change that.

## The rule

```text
features x_t (returns over lags 1,2,3,5,10,21, volatility, ...) -> P(r_(t+1) > 0) (or > median) by random forest
single fund: long while P(up) > threshold; cross-section: long the top k (academic: short the bottom k)
walk-forward refits on past data only
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Gradient-boosted trees | boosting | RK291; V13/V14 (LightGBM) |
| Learning to rank | ranking loss | RK214 |
| Sequential bootstrap | uniqueness-weighted bagging | RK271 |
| Triple-barrier labels | path-dependent targets | RK294 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | features and labels (required) | labels only inside training windows | present | — |
| The forest | `trained_model` | P(up) | refitted per calendar bucket on the past | built in the components | — |

## How it influences the outcome

* **Channel:** a direction `forecaster` used as a `signal` or `entry_gate`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk290_random_forest` | allowed | built, unmeasured |
| Long-or-cash exposure book | `catalog_exposure`, `catalog_signal: random_forest` | allowed | built, unmeasured |
| Cross-sectional long/short | — | excluded | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | pre-cost, fading | published (Krauss et al. 2017) | in scope |
| `index_etfs`, `leveraged_etfs` | weak AUCs measured for boosted trees | measured (ml_plan Phase 0) | in scope |

## Evidence

### For

* **Krauss, Do & Huck (2017)**, *EJOR* 259(2): forests, boosted trees and nets on S&P 500 constituents; the
  ensemble earned over 0.45% a day before costs, declining; RF alone about 0.43% (secondary). (Abstract.)

### Against, and what it means here

* Leakage, nonstationarity, class imbalance and repeated selection (the CSV's caveat); daily long-short
  turnover; pre-cost results.

### What this repository has measured

* LightGBM (not RF), purged five-fold walk-forward: AUCs 0.52–0.63 on RSP, COWZ and SPYD for reaching a
  0.5% target within a session; macro features helped only COWZ (+0.046) ([ml_plan.md](../ml_plan.md), Phase 0).
* No learned sizer has beaten the champion grid out of sample (README lessons).

## Evaluation

Not evaluated; `exposure` mode with `catalog_exposure:random_forest`'s rule on the core spread is runnable now.

## Influence ranking

Unrated.

## Failure modes

1. **Overfitting** with many trials.
2. **Nonstationarity** degrading refits.

## Related and equivalent algorithms

* [Gradient-Boosted Trees](gradient-boosted-trees-return-prediction.md) (RK291), [XGBoost Ranking](xgboost-cross-sectional-ranking.md)
  (RK214), [Sequential Bootstrap](sequential-bootstrapping-sample-weights.md) (RK271),
  [Triple-Barrier](triple-barrier-labeled-ml-strategy.md) (RK294).
* V13, V14.

## Open questions

* Does any tree model beat the timing null on QQQ daily?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Krauss, C., Do, X. A., Huck, N. (2017). "Deep neural networks, gradient-boosted trees, random forests:
  Statistical arbitrage on the S&P 500." *European Journal of Operational Research* 259(2), 689–702.
  Abstract.
* This repository: [ml_plan.md](../ml_plan.md), `tools/evaluate_ml_features.py`.
