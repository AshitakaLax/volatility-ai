---
name: persistent-homology-multi-scale-vietoris-rips-filtration-risk-scoring
title: Persistent Homology Multi-Scale Vietoris-Rips Filtration Risk Scoring
description: >-
  Turn Vietoris-Rips filtrations of rolling correlation-distance matrices, at several window
  lengths, into one fragility score. Reach for it only as a variant of RK254's landscape gate
  (`rk268_tda_rips`); the evidence is the same two crashes, in sample, and the score largely
  restates rising correlation and volatility. Needs daily closes of several assets.
kind: algorithm
id: RK268
rank: 268
family: Topological data analysis
roles: [regime_filter, entry_gate, forecaster]
inputs: [multi_asset_closes]
timeframe: daily
asset_classes: [index_etfs, sector_etfs, leveraged_etfs]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk268_tda_rips]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:RipsScoreGate, research.catalog.topology:multiscale_rips_score, research.catalog.topology:rips_persistence]
related: [RK254, RK255, RK269]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Persistent Homology Multi-Scale Vietoris-Rips Filtration Risk Scoring

**Ledger ID RK268** · rank 268 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Turn multi-scale Vietoris–Rips filtrations of rolling correlation matrices into a single fragility score. The
only evidence for the family is Gidea & Katz (2018): landscape norms of four US indices rose before the 2000
and 2008 crashes, two events in sample. It needs daily closes of several assets. It is built as the grid gate
`rk268_tda_rips` (`RipsScoreGate` over `topology.multiscale_rips_score`), unmeasured. Verdict: reference only,
a variant of RK254; a persistence score on correlation distances largely restates rising correlation.

## The rule

```text
for each window w in {20, 60, 120}: d_ij = sqrt(2 (1 - corr_ij)); Rips persistence of d -> total persistence P_w
score_t = mean_w z(P_w); gate here: pause grid buys while score_t is above its trailing percentile
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Landscape norm | returns point cloud | RK254 |
| Betti-0 merges | single-linkage heights | RK269 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | correlations (required) | trailing windows | present for core ETFs | — |

## How it influences the outcome

* **Channel:** a stress `forecaster` for buy permission.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk268_tda_rips` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `sector_etfs` | family evidence only | published (Gidea & Katz 2018, related method) | in scope |
| `leveraged_etfs` | via the indices | mechanism | in scope |

## Evidence

### For

* **Gidea & Katz (2018)**: landscape norms before 2000 and 2008. (Abstract; a related, not identical, method.)

### Against, and what it means here

* Two crashes; free windows and thresholds; restates correlation.
* The CSV's reference (arXiv 1904.04044) is mathematics lecture notes.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; screen only if RK254 shows anything.

## Influence ranking

Unrated.

## Failure modes

1. **Correlation in disguise.**

## Related and equivalent algorithms

* [TDA Crash Predictor](persistent-homology-topological-data-analysis-tda-crash-predictor.md) (RK254),
  [Landscape Crisis Predictor](persistent-homology-topological-landscape-crisis-predictor.md) (RK255),
  [Betti-0 Contagion](persistent-homology-betti-0-multiscale-filtration-contagion-clustering.md) (RK269).

## Open questions

* None beyond RK254's.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Gidea, M., Katz, Y. (2018). *Physica A* 491, 820–834. <https://arxiv.org/abs/1703.04385>. Abstract.
* The CSV's references: giotto-tda; arXiv 1904.04044 (not finance).
