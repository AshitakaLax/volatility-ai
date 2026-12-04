---
name: fractional-differentiation-feature-pipeline
title: Fractional Differentiation Feature Pipeline
description: >-
  Difference prices to the smallest fractional order d that passes a unit-root test, keeping as
  much memory as possible while making the series stationary (Hosking; López de Prado). A
  preprocessing step for ML features, not alpha; built as research code and a grid gate
  (`rk300_fracdiff`). Choosing d on the full sample leaks; tune it inside training folds. Worth a
  feature-ablation run only once the ML plan's held-out test exists. Needs closes.
kind: algorithm
id: RK300
rank: 300
family: Machine learning / features
roles: [forecaster, entry_gate]
inputs: [ohlcv_daily, trained_model]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, futures]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk300_fracdiff]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:FracDiffGate, research.ml.info_bars:frac_diff_ffd]
related: [C-ML5, RK253, RK291]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Fractional Differentiation Feature Pipeline

**Ledger ID RK300** · rank 300 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Ordinary differencing (returns) makes prices stationary but throws away their memory; levels keep the memory
but are not stationary. Fractional differencing with an order d between 0 and 1 finds the smallest d that
passes a unit-root test (Hosking 1981; López de Prado 2018). It is a preprocessing step and creates no alpha
on its own. It needs closes. It is built (`ml.info_bars.frac_diff_ffd`, C-ML5) and as the grid gate
`rk300_fracdiff` (`FracDiffGate`), unmeasured. Verdict: reference only; a candidate transform for the ML
feature set (whose 22 bar-local features use plain returns), worth an ablation once the held-out ML test
exists.

## The rule

```text
weights w_0 = 1, w_k = -w_(k-1) (d - k + 1) / k; truncate when |w_k| < tau (fixed-width window)
x~_t = sum_k w_k x_(t-k); choose the smallest d with ADF p < 0.05 on the training fold only
gate here: pause buys while the fractionally differenced series is below a threshold
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Expanding-window weights | no truncation | López de Prado 2018 |
| Information-driven bars | resampled input | RK253 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Closes | `ohlcv_daily` | the series (required) | d chosen inside training folds | present | — |
| A model using the feature | `trained_model` | the intended use | walk-forward | present (`research/ml/`) | — |

## How it influences the outcome

* **Channel:** a feature for a `forecaster`; the gate form uses it directly.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ML feature | `ml.info_bars.frac_diff_ffd` | n/a | built |
| Grid gate | `strategy_id: rk300_fracdiff` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any price series | as a transform | published (method) | in scope |

## Evidence

### For

* **López de Prado (2018)**, *AFML* ch. 5: most financial series become stationary at d well below 1 while
  staying highly correlated with the original. (Not re-opened.)
* **Hosking (1981)**, *Biometrika* 68(1): fractional differencing. (Standard reference.)

### Against, and what it means here

* No study isolates its trading contribution; full-sample d leaks.

### What this repository has measured

Nothing.

## Evaluation

Not applicable as a timing screen; a feature ablation in the ML plan is the right test.

## Influence ranking

Unrated.

## Failure modes

1. **Leakage** through d chosen on the full sample.

## Related and equivalent algorithms

* [Volume-Clock Imbalance](information-driven-volume-clock-imbalance-momentum.md) (RK253),
  [Gradient-Boosted Trees](gradient-boosted-trees-return-prediction.md) (RK291).
* C-ML5.

## Open questions

* Does a fracdiff feature lift the held-out AUC?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley. Not re-opened.
* Hosking, J. R. M. (1981). "Fractional differencing." *Biometrika* 68(1). Standard reference.
* This repository: `research/ml/info_bars.py`, ledger C-ML5.
