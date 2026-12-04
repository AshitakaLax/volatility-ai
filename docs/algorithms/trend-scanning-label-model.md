---
name: trend-scanning-label-model
title: Trend-Scanning Label Model
description: >-
  For each bar, fit linear trends over several forward windows and keep the one whose slope has
  the largest t-value; its sign is the label and its size the confidence (López de Prado). A
  training target for a classifier or a regime labeller, never a feature, since it reads the
  future. Read backward over trailing windows it becomes a causal downtrend gate
  (`rk213_trend_scan`). Needs daily closes; overlapping labels need purging and embargo.
kind: algorithm
id: RK213
rank: 213
family: Machine learning / labelling
roles: [forecaster, entry_gate]
inputs: [ohlcv_daily, trained_model]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, futures]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk213_trend_scan]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:TrendScanGate, research.ml.barrier_labels:trend_scanning_labels]
related: [C-ML1, C-ML3, RK294, RK317, V14]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Trend-Scanning Label Model

**Ledger ID RK213** · rank 213 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

For each bar, fit linear trends over several forward windows and keep the window whose slope has the largest
t-value; the label is that t-value's sign and its size the confidence. López de Prado (2020) introduced it to
label training data or split history into up-, down- and no-trend regimes. It uses the future by
construction, so it is a target, never a feature, and not a strategy on its own. It needs daily closes. The
labeller is built (`ml.barrier_labels.trend_scanning_labels`, C-ML1); the grid gate `rk213_trend_scan`
(`TrendScanGate`) reads it causally over *trailing* spans (10/20/40) and blocks buys while the best t-value is
below −2, unmeasured. Verdict: reference only; its natural use is labelling regimes for a learned model (V14)
or checking the NATR regime against trend states.

## The rule

### As published (López de Prado 2020)

```text
for L in spans: fit close[t .. t+L-1] = a + b x i; t_L = b / se(b)
L* = argmax_L |t_L|; label_t = sign(t_L*); weight_t = |t_L*|; label end t1 = t + L* - 1
causal gate here: the same over trailing spans ending at t-1; block buys while t_L* < -t_min
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Triple-barrier labels | profit-take / stop / time barriers | RK294 |
| Meta-labelling | a second model on a primary signal | RK317 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | labels or the trailing gate (required) | labels use the future: training targets only; the gate uses trailing windows | present | — |
| A model trained on the labels | `trained_model` | the labelling use | purged, embargoed walk-forward (C-ML3) | present (`research/ml/`) | `cli.py train` |

## How it influences the outcome

* **Channel:** as a label, through whatever `forecaster` is trained on it; as a gate, buy permission.
* **With the grid:** the trailing gate pauses buying in a statistically significant downtrend.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Training labels | `ml.barrier_labels.trend_scanning_labels` | n/a | built |
| Causal downtrend gate | `strategy_id: rk213_trend_scan`, `signal_params: "spans=10,20,40,t_min=2"` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any price series | as a labeller | published (method) | in scope |

## Evidence

### For

* **López de Prado (2020)**, *Machine Learning for Asset Managers*, ch. 5. (Listing and secondary
  descriptions.)

### Against, and what it means here

* No study attributes trading performance to trend-scanning labels as such.
* Future-derived labels must never leak into features; overlapping windows need purging and embargo.

### What this repository has measured

Nothing.

## Evaluation

The trailing gate could be screened in `exposure` mode (decision = 1 unless the best trailing t < −2); the
label use has no screen of its own.

## Influence ranking

Unrated.

## Failure modes

1. **Leakage** if labels enter features.
2. **Late** as a trailing gate (it needs a significant trend first).

## Related and equivalent algorithms

* [Triple-Barrier Labeled ML](triple-barrier-labeled-ml-strategy.md) (RK294),
  [Meta-Labeling](meta-labeling-primary-signals.md) (RK317).
* C-ML1, C-ML3, V14.

## Open questions

* Do trend-scanning states agree with the NATR regime's turbulent spells?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* López de Prado, M. (2020). *Machine Learning for Asset Managers*. Cambridge Elements in Quantitative
  Finance. Listing and secondary descriptions.
* This repository: `research/ml/barrier_labels.py`, ledger C-ML1, C-ML3.
