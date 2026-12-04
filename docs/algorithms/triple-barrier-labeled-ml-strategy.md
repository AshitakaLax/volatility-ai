---
name: triple-barrier-labeled-ml-strategy
title: Triple-Barrier Labeled ML Strategy
description: >-
  Label each candidate trade by which barrier it touches first (profit target, lower barrier,
  or time limit), then train a classifier on those labels, often as a meta-model deciding
  whether and how large to take a primary signal's trade (López de Prado). The barriers map one
  to one onto a grid lot, and `ml_meta_label` trains on them for the champion's trigger. A
  labelling method, not a strategy; overlapping labels need purged validation. Needs bars and
  walk-forward training.
kind: algorithm
id: RK294
rank: 294
family: Machine learning / labelling
roles: [entry_gate, sizer, forecaster]
inputs: [ohlcv_intraday, ohlcv_daily, trained_model]
timeframe: intraday
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, futures]
project_fit: worth_testing
implemented: "yes"
strategy_ids: [rk294_triple_barrier, ml_meta_label]
code: [research.strategies.signal_gates:TripleBarrierGate, research.strategies.signal_gated_sizing:SignalGatedSizing, research.ml.barrier_labels:triple_barrier_labels, research.ml.meta_dataset:barrier_outcomes, research.ml.meta_label_sizing:MetaLabelSizing]
related: [C-ML1, C-ML3, RK317, RK213, RK291, V13]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Triple-Barrier Labeled ML Strategy

**Ledger ID RK294** · rank 294 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Label each candidate trade by which barrier it touches first: a profit target, a lower barrier or a time
limit; then train a classifier on those labels, often as a meta-model deciding whether to take a primary
signal's trade and how large (López de Prado 2018, ch. 3). The method maps unusually well onto this project:
a grid lot is a trade with a fixed target, a regime-exit level and a maximum hold. It needs bars and
walk-forward training, present. The labels are built (`ml.barrier_labels`, C-ML1); `ml_meta_label` trains
its model on barrier outcomes for the champion's trigger (`cli.py train`), unmeasured on real bars; the gate
`rk294_triple_barrier` (`TripleBarrierGate`, `barrier_gate=classifier`) uses a classifier on them,
unmeasured. Verdict: worth testing through `ml_meta_label`; the caveat is the ML plan's bar: beat the
champion out of sample, not on AUC.

## The rule

### As published (López de Prado 2018)

```text
for each event t0: upper = p0 x (1 + target), lower = p0 x (1 - stop), vertical = t0 + max_hold
label = +1 / -1 / 0 by the first barrier touched; train a (meta-)classifier on features known at t0
grid mapping: upper = the lot's target; lower = the regime-exit level; vertical = the maximum hold
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Two-barrier (reach target within horizon) | no lower barrier | V13's `reached` label |
| Trend-scanning labels | t-value of forward trends | RK213 |
| Meta-labelling | a model on a primary signal | RK317 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Minute / daily bars | `ohlcv_intraday`, `ohlcv_daily` | barrier outcomes and features (required) | labels are targets only; features causal | present | — |
| The classifier | `trained_model` | the gate / sizer | purged, embargoed walk-forward (C-ML3) | present (`research/ml/meta_training.py`) | `cli.py train` |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`) or lot size (`sizer`) from a trade-outcome `forecaster`.
* **With the grid:** skips or shrinks triggers the model expects to hit the lower barrier first; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Meta-labeller on the champion | `strategy_id: ml_meta_label` (`cli.py train --config config/ml/meta_label_tqqq.yaml`) | allowed | built, unmeasured on real bars |
| Classifier gate | `strategy_id: rk294_triple_barrier` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any labelled series | as a labelling method | published (method) | in scope |

## Evidence

### For

* **López de Prado (2018)**, *AFML* ch. 3: the triple-barrier method and meta-labelling. (Not re-opened.)

### Against, and what it means here

* A labelling method, not a strategy; overlapping labels need purged validation (the CSV's caveat).

### What this repository has measured

* The two-barrier `reached` label (V13): LightGBM AUCs 0.52–0.63 ([ml_plan.md](../ml_plan.md), Phase 0).
* `ml_meta_label` is not yet measured on real bars.

## Evaluation

The isolated screen does not fit; the measurement is ml_plan.md's: `ml_meta_label` against
`hf_local_reference` out of sample through the engine.

## Influence ranking

Unrated.

## Failure modes

1. **Overlapping-label leakage.**
2. **Weak underlying features.**

## Related and equivalent algorithms

* [Meta-Labeling](meta-labeling-primary-signals.md) (RK317), [Trend-Scanning Labels](trend-scanning-label-model.md)
  (RK213), [Gradient-Boosted Trees](gradient-boosted-trees-return-prediction.md) (RK291).
* C-ML1, C-ML3, V13.

## Open questions

* Does `ml_meta_label` beat the champion on held-out sessions?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley. Not re-opened.
* This repository: `research/ml/barrier_labels.py`, `research/ml/meta_dataset.py`,
  `research/ml/meta_label_sizing.py`, [ml_plan.md](../ml_plan.md).
