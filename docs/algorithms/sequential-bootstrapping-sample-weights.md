---
name: sequential-bootstrapping-sample-weights
title: Sequential Bootstrapping Sample Weights
description: >-
  Draw bootstrap samples of overlapping financial labels with probability proportional to
  their average uniqueness given what has already been drawn, so each bagged model sees
  closer-to-independent data (López de Prado). A training-hygiene step, not a strategy; built
  inside a random-forest gate (`rk271_rf_seqboot`). It fixes neither leakage nor overfitting,
  and the project's learned sizers are weak for reasons sampling will not fix. Needs labelled
  training data.
kind: algorithm
id: RK271
rank: 271
family: Machine learning / training
roles: [forecaster, entry_gate]
inputs: [ohlcv_daily, trained_model]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, futures]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk271_rf_seqboot]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:RandomForestGate, research.catalog.technical_ml:sequential_bootstrap, research.catalog.technical_ml:average_uniqueness, research.catalog.technical_ml:indicator_matrix]
related: [C-ML3, RK290, RK294, RK213, V13, V14]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Sequential Bootstrapping Sample Weights

**Ledger ID RK271** · rank 271 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Financial labels overlap in time (a label spanning ten bars shares information with its neighbours), so
ordinary bootstrapping over-samples redundant observations. López de Prado's (2018) sequential bootstrap draws
samples with probability proportional to their average uniqueness given what has been drawn, so each bagged
tree sees closer-to-independent data. It is a training step, not a strategy. It needs labelled training data
from daily bars. It is built as research code (`technical_ml.sequential_bootstrap`, `average_uniqueness`) and
inside the grid gate `rk271_rf_seqboot` (a random forest trained with it), unmeasured. Verdict: reference
only; a cheap addition to the LightGBM sizers' training (V13, V14), whose weakness sampling will not fix.

## The rule

```text
c_t = number of labels spanning bar t; uniqueness_i = mean over label i's span of 1 / c_t
draw sequentially: P(i) proportional to i's average uniqueness given the draws so far; bag models on the draws
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Uniqueness sample weights | weight instead of resample | López de Prado 2018 |
| Purged / embargoed CV | the validation counterpart | C-ML3 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily bars | `ohlcv_daily` | features and label spans (required) | inside training folds only | present | — |
| A bagged model | `trained_model` | the use | walk-forward | built in the gate | — |

## How it influences the outcome

* **Channel:** model quality, through whatever `forecaster` it trains; the gate uses that forecaster.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Random-forest gate with sequential bootstrap | `strategy_id: rk271_rf_seqboot` | allowed | built, unmeasured |
| Weights for the LightGBM sizers | `research/ml/` training | n/a | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any labelled series | as a training step | published (method; Monte Carlo) | in scope |

## Evidence

### For

* **López de Prado (2018)**, *AFML* ch. 4: average uniqueness, sample weights and the sequential bootstrap,
  with Monte Carlo evidence of higher sample uniqueness. (Not re-opened.)

### Against, and what it means here

* No independent study of trading impact; does not remove leakage or overfitting.

### What this repository has measured

Nothing.

## Evaluation

Not applicable as a timing screen; compare `rk271_rf_seqboot` with `rk290_random_forest` if both are run.

## Influence ranking

Unrated.

## Failure modes

1. **False confidence** that resampling cures overfitting.

## Related and equivalent algorithms

* [Random Forest](random-forest-return-classification.md) (RK290), [Triple-Barrier](triple-barrier-labeled-ml-strategy.md)
  (RK294), [Trend-Scanning Labels](trend-scanning-label-model.md) (RK213).
* C-ML3, V13, V14.

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley. Not re-opened.
* This repository: `research/optimization/purged_cv.py` (C-ML3), [ml_plan.md](../ml_plan.md).
