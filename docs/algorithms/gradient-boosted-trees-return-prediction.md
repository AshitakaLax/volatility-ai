---
name: gradient-boosted-trees-return-prediction
title: Gradient-Boosted Trees Return Prediction
description: >-
  Boosted decision trees (LightGBM, XGBoost) predict returns, probabilities or ranks from
  technical, fundamental or macro features; among the best cross-sectional forecasters in
  academic comparisons. Here they size grid lots instead: target reachability (V13), crash
  regime (V14) and a walk-forward meta-labeller (`ml_meta_label`). Measured AUCs are weak
  (0.52–0.63) and no learned sizer has beaten the champion out of sample. Needs daily or minute
  bars and walk-forward training.
kind: algorithm
id: RK291
rank: 291
family: Machine learning / gradient boosting
roles: [sizer, forecaster, entry_gate]
inputs: [ohlcv_daily, ohlcv_intraday, trained_model, macro_releases]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, stock_universe, individual_stocks]
project_fit: in_use
implemented: "yes"
strategy_ids: [ml_reachability_rsp, ml_regime_tqqq, ml_meta_label]
code: [research.ml.reachability_sizing:MLReachabilitySizing, research.ml.regime_scaled_sizing:MLRegimeScaledSizing, research.ml.meta_label_sizing:MetaLabelSizing]
related: [V13, V14, RK290, RK214, RK294, RK317]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Gradient-Boosted Trees Return Prediction

**Ledger ID RK291** · rank 291 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Boosted decision trees predict returns, probabilities or ranks from technical, fundamental or macro
features; they are among the best cross-sectional forecasters in the academic comparisons (Gu, Kelly & Xiu
2020). This repository uses them to size grid lots, not to pick assets: `ml_reachability_*` (V13, the chance
of reaching a lot's target), `ml_regime_*` (V14, crash/regime risk) and `ml_meta_label` (a walk-forward
meta-labeller on the champion's trigger, `cli.py train`). They need bars and walk-forward training, all
present. Measured, the models' AUCs are 0.52–0.63, one macro lift in six comparisons, not yet connected to
P&L (ml_plan Phase 0). Verdict: in use as research sizing levers; the bar ml_plan.md sets is to beat
`hf_local_reference` out of sample through the strategy interface, not on AUC, and none has yet.

## The rule

```text
features at t (returns, volatility, volume, macro, calendar) -> LightGBM classifier / regressor, purged walk-forward CV
V13: P(lot reaches target within horizon) -> lot size multiplier
V14: P(turbulent / crash) -> lot size multiplier
meta-label (RK317): P(the champion's trigger is a winner) -> take / size the trade
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Random forest | bagging | RK290 |
| Learning to rank | ranking loss across assets | RK214 |
| Triple-barrier labels | path-dependent targets | RK294 |
| Meta-labelling | a model on top of a primary signal | RK317 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Bars | `ohlcv_daily`, `ohlcv_intraday` | features and labels (required) | causal transforms: trailing window then shift | present | — |
| Fitted models | `trained_model` | the sizer | walk-forward | present (`research/ml/`) | `cli.py train` |
| Macro series | `macro_releases` | optional features | lagged by publication delay | present (FRED) | — |

## How it influences the outcome

* **Channel:** lot size (`sizer`) from a probability `forecaster`; the meta-labeller acts as an `entry_gate`.
* **With the grid:** smaller lots where the model is pessimistic; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Reachability sizing | `ml_reachability_rsp` / `_cowz` / `_spyd` (V13) | allowed | built, measured (AUC) |
| Regime sizing | `ml_regime_tqqq` and siblings (V14) | allowed | built |
| Meta-labelling | `ml_meta_label` | allowed | built, unmeasured on real bars |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | best cross-sectional forecasters | published (Gu et al. 2020; Krauss et al. 2017) | in scope |
| `index_etfs`, `leveraged_etfs` | weak AUCs | measured (ml_plan Phase 0) | in scope |

## Evidence

### For

* **Gu, Kelly & Xiu (2020)**, *RFS* 33(5): trees and nets forecast the cross-section best. (Abstract.)
* **Krauss, Do & Huck (2017)**, *EJOR* 259(2): over 0.45% a day before costs, declining. (Abstract.)

### Against, and what it means here

* Forecast accuracy is not profitability (the CSV's caveat).
* One reproducible lift in six comparisons is close to chance (ml_plan.md's own reading).

### What this repository has measured

* Purged five-fold LightGBM AUCs 0.52–0.63 (RSP, COWZ, SPYD); macro helped only COWZ (+0.046)
  ([ml_plan.md](../ml_plan.md), Phase 0).
* No learned sizer has cleared the ML plan's bar (README lessons).

## Evaluation

The isolated screen does not fit a sizer that needs the grid's own trades; the ML plan's protocol is the
measurement.

## Influence ranking

Unrated.

## Failure modes

1. **Leakage** in features or overlapping labels.
2. **Selection bias** across many model variants.

## Related and equivalent algorithms

* [Random Forest](random-forest-return-classification.md) (RK290), [XGBoost Ranking](xgboost-cross-sectional-ranking.md)
  (RK214), [Triple-Barrier](triple-barrier-labeled-ml-strategy.md) (RK294), [Meta-Labeling](meta-labeling-primary-signals.md)
  (RK317).
* V13, V14.

## Open questions

* The pre-registered COWZ held-out test (ml_plan.md).

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Gu, S., Kelly, B., Xiu, D. (2020). "Empirical Asset Pricing via Machine Learning." *Review of Financial
  Studies* 33(5), 2223–2273. Abstract.
* Krauss, C., Do, X. A., Huck, N. (2017). *European Journal of Operational Research* 259(2), 689–702.
  Abstract.
* This repository: `research/ml/`, [ml_plan.md](../ml_plan.md), ledger V13, V14.
