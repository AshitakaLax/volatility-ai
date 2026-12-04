---
name: persistent-homology-topological-landscape-crisis-predictor
title: Persistent Homology Topological Landscape Crisis Predictor
description: >-
  Track persistence landscapes and Betti curves of sliding multi-asset point clouds, using the
  landscape norm's variance as a fragility signal before a crisis (Gidea & Katz's method).
  Reach for it only as a variant of RK254's landscape-level gate (`rk255_tda_variance`); the
  evidence is the same two crashes, in sample, and topological features largely track
  volatility and correlation. Needs daily closes of several indices.
kind: algorithm
id: RK255
rank: 255
family: Topological data analysis
roles: [regime_filter, entry_gate, forecaster]
inputs: [multi_asset_closes]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk255_tda_variance]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:LandscapeGate, research.catalog.topology:persistence_landscape, research.catalog.topology:landscape_norm_series, research.catalog.topology:stress_alert]
related: [RK254, RK268, RK269]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Persistent Homology Topological Landscape Crisis Predictor

**Ledger ID RK255** · rank 255 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Track persistence landscapes and Betti curves of sliding multi-asset point clouds; growing landscape norms
(and their variance) signal fragility before a crash. This is Gidea & Katz's (2018) method, and its evidence
is theirs: landscape norms of four US indices rose before the dot-com and Lehman crashes, two events, in
sample. It needs daily closes of several indices. It is built as the grid gate `rk255_tda_variance`
(`LandscapeGate` reading the variance of the landscape norm), unmeasured. Verdict: reference only, a variant
of RK254; test RK254's level form first. The CSV's reference (arXiv 1904.04044) is mathematics lecture notes.

## The rule

```text
landscape norm series L_t as in RK254
signal: rolling variance of L_t (or of its Betti curve) above a threshold -> fragility
gate here: pause grid buys while the variance is above its trailing percentile
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Landscape level | the norm itself | RK254 |
| Multi-scale Rips score | several windows | RK268 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes of several indices | `multi_asset_closes` | the point cloud (required) | trailing window | present (QQQ SPY IWM) | — |

## How it influences the outcome

* **Channel:** a stress `forecaster` driving buy permission or the regime.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk255_tda_variance` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | two crashes, in sample | published (Gidea & Katz 2018) | in scope |
| `leveraged_etfs` | via the indices | mechanism | in scope |

## Evidence

### For

* **Gidea & Katz (2018)**, *Physica A* 491: landscape norms grow before crash peaks (2000, 2008). (Abstract.)

### Against, and what it means here

* Two crashes; free parameters; overlaps volatility and correlation.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; screen only if RK254 shows anything.

## Influence ranking

Unrated.

## Failure modes

1. **Volatility in disguise.**

## Related and equivalent algorithms

* [TDA Crash Predictor](persistent-homology-topological-data-analysis-tda-crash-predictor.md) (RK254):
  near-equivalent.
* [Multi-Scale Rips](persistent-homology-multi-scale-vietoris-rips-filtration-risk-scoring.md) (RK268),
  [Betti-0 Contagion](persistent-homology-betti-0-multiscale-filtration-contagion-clustering.md) (RK269).

## Open questions

* None beyond RK254's.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Gidea, M., Katz, Y. (2018). "Topological data analysis of financial time series: Landscapes of crashes."
  *Physica A* 491, 820–834. <https://arxiv.org/abs/1703.04385>. Abstract.
* The CSV's references: giotto-tda; arXiv 1904.04044 (not finance).
