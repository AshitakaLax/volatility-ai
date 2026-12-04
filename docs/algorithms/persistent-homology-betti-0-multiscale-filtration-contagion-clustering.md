---
name: persistent-homology-betti-0-multiscale-filtration-contagion-clustering
title: Persistent Homology Betti-0 Multiscale Filtration Contagion Clustering
description: >-
  Track how clusters of assets merge as the correlation-distance threshold rises (Betti-0
  persistence, which equals single-linkage merge heights) and flag contagion when clusters fuse
  suddenly. Built as a multi-ETF allocator that cuts exposure on fusion (`book:contagion_guard`);
  the dendrogram is the same one HRP builds. As a signal it mostly restates rising correlation,
  and the family's evidence is two crashes in sample. Needs daily closes of the universe.
kind: algorithm
id: RK269
rank: 269
family: Topological data analysis
roles: [allocator, risk_overlay, forecaster]
inputs: [multi_asset_closes]
timeframe: daily
asset_classes: [index_etfs, sector_etfs, bond_etfs, commodity_etfs]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:contagion_guard]
code: [research.strategies.allocators:contagion_guard, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.strategies.hrp:hrp_weights]
related: [RK254, RK255, RK268, RK56, A5]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Persistent Homology Betti-0 Multiscale Filtration Contagion Clustering

**Ledger ID RK269** · rank 269 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Track how clusters of assets merge as the correlation-distance threshold rises (zero-dimensional
persistence), and flag contagion when clusters fuse suddenly. Betti-0 persistence of a distance filtration is
exactly the merge heights of single-linkage hierarchical clustering, so this is a single-linkage dendrogram
watched over time; HRP (A5) already builds that dendrogram. It needs daily closes of the universe. It is built
as the `contagion_guard` allocator (backtest only), unmeasured. Verdict: reference only; cluster fusion in a
selloff is rising correlation, which simpler measures track, and the TDA family's evidence is Gidea & Katz's
two crashes.

## The rule

```text
d_ij = sqrt(2 (1 - corr_ij)) over a trailing window; single-linkage merge heights h_1..h_(n-1) (= Betti-0 deaths)
contagion score = drop in mean merge height vs its trailing level
allocator here: HRP-style weights scaled down toward cash while the score signals fusion
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| HRP | the dendrogram for weights | RK56 (A5) |
| Landscape norms | higher-dimensional persistence | RK254, RK255 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | correlations (required) | trailing window | present for core ETFs | — |

## How it influences the outcome

* **Channel:** weights (`allocator`) with a correlation-based `risk_overlay`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Contagion-guarded allocator | `python -m tools.portfolio_book --allocator contagion_guard` | allowed; backtest only (roadmap §1) | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| multi-asset ETF universes | as a correlation monitor | mechanism (a standard TDA identity) | in scope |

## Evidence

### For

* **Gidea & Katz (2018)**: landscape norms before 2000 and 2008. (Abstract; the family's evidence.)
* Betti-0 persistence equals single-linkage merge heights (standard TDA result).

### Against, and what it means here

* Restates rising correlation.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; screen `allocator` mode against HRP on the core spread, the guard being the only difference.

## Influence ranking

Unrated.

## Failure modes

1. **Correlation in disguise.**

## Related and equivalent algorithms

* [HRP](hierarchical-risk-parity-hrp.md) (RK56): the same dendrogram.
* [TDA Crash Predictor](persistent-homology-topological-data-analysis-tda-crash-predictor.md) (RK254),
  [Landscape Crisis Predictor](persistent-homology-topological-landscape-crisis-predictor.md) (RK255),
  [Multi-Scale Rips](persistent-homology-multi-scale-vietoris-rips-filtration-risk-scoring.md) (RK268).

## Open questions

* Does the guard beat plain HRP in 2020 and 2022?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Gidea, M., Katz, Y. (2018). *Physica A* 491, 820–834. <https://arxiv.org/abs/1703.04385>. Abstract.
* This repository: `research/strategies/hrp.py`, ledger A5.
