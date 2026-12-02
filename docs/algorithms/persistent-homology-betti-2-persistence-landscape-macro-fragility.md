---
name: persistent-homology-betti-2-persistence-landscape-macro-fragility
title: Persistent Homology Betti-2 Persistence Landscape Macro Fragility
description: >-
  Track two-dimensional voids (Betti-2) in persistence landscapes of rolling cross-asset
  correlations as a measure of macro fragility before currency and bond crises. Gidea
  and Katz's landscape norms, which pool all dimensions, rose before two crashes in
  sample; I found nothing isolating this dimension, and the CSV's reference, arXiv
  2004.01234, could not be identified.
kind: algorithm
id: RK403
rank: 403
family: Topological data analysis / Persistence landscapes / Macro risk
roles: [signal]
inputs: [rates_curve, macro_releases, multi_asset_closes]
timeframe: daily
asset_classes: [index_etfs, bond_etfs, commodity_etfs]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.topology:landscape_norm_series, research.catalog.topology:tda_exposure]
related: [RK398, RK265, RK401]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Persistent Homology Betti-2 Persistence Landscape Macro Fragility

**Ledger ID RK403** · rank 403 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-29

| | |
|---|---|
| Family | Topological data analysis / Persistence landscapes / Macro risk |
| Potential effectiveness rank | 403 (1 = strongest) |
| AI implementability rank | 164 (1 = easiest) |
| Retail advantage rank | 213 (1 = strongest) |
| Fit with this project | ⛔ (no evidence) |
| Implemented in volatility-ai | **Research code** in `research.catalog.topology`: `landscape_norm_series`, `tda_exposure`; tested on synthetic data, not wired into the engine. |
| Related ledger entries | RK398, RK265, RK401 |

## In one paragraph

Track two-dimensional voids (Betti-2) in persistence landscapes of
rolling cross-asset correlations as a measure of macro fragility before
currency and bond crises. Gidea and Katz's landscape norms, which pool
all dimensions, rose before two crashes in sample; I found nothing
isolating this dimension, and the CSV's reference, arXiv 2004.01234,
could not be identified.

## Evidence

* **Gidea & Katz (2018), *Physica A* 491, 820–834:**
  persistence-landscape norms of four US indices grew before the 2000
  and 2008 crashes, in sample (see RK255).
* **No study found** of this Betti dimension as a warning signal.

## Against, and failure modes

* Higher Betti numbers are rare and noisy in small point clouds; window
  and embedding are free parameters.

## Fit with volatility-ai

Test RK255's landscape norms first; higher Betti numbers add nothing
with evidence.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Gidea, M., Katz, Y. (2018). *Physica A* 491, 820–834.
  <https://arxiv.org/abs/1703.04385>. Abstract.
