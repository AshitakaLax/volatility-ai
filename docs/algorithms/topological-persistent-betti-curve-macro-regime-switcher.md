---
name: topological-persistent-betti-curve-macro-regime-switcher
title: Topological Persistent Betti Curve Macro Regime Switcher
description: >-
  Build multi-scale Betti curves from sliding correlation point clouds and switch macro
  allocations before structural crises. It is RK255's crash warning with Betti curves in
  place of landscape norms; the landscape version has the in-sample evidence, and the
  CSV's reference, arXiv 2004.01234, could not be identified.
kind: algorithm
id: RK197
rank: 197
family: Topological data analysis / Regime switching / Macro strategy
roles: [regime_filter]
inputs: [macro_releases, multi_asset_closes]
timeframe: daily
asset_classes: [index_etfs, bond_etfs, commodity_etfs]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.topology:betti_curve, research.catalog.topology:stress_alert]
related: [RK255, RK265, RK268]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Topological Persistent Betti Curve Macro Regime Switcher

**Ledger ID RK197** · rank 197 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-30

| | |
|---|---|
| Family | Topological data analysis / Regime switching / Macro strategy |
| Potential effectiveness rank | 197 (1 = strongest) |
| AI implementability rank | 177 (1 = easiest) |
| Retail advantage rank | 190 (1 = strongest) |
| Fit with this project | ⛔ not useful |
| Useful for volatility-ai | **Not useful.** Betti curves as a regime trigger have no study; if topology is tried, RK255's landscape norm is the one with evidence. |
| Implemented in volatility-ai | **Research code** `research.catalog.topology`: `betti_curve`, `stress_alert`. |
| Related ledger entries | RK255, RK265, RK268 |

## In one paragraph

Build multi-scale Betti curves from sliding correlation point clouds and
switch macro allocations before structural crises. It is RK255's crash
warning with Betti curves in place of landscape norms; the landscape
version has the in-sample evidence, and the CSV's reference, arXiv
2004.01234, could not be identified.

## Evidence

* **Gidea & Katz (2018), *Physica A* 491:** persistence-landscape norms
  of four US indices rose before the 2000 and 2008 crashes, in sample
  (see RK255).
* **No study found** that tests this combination as a trading strategy.

## Against, and failure modes

* Betti curves of small clouds are step functions dominated by noise.

## Fit with volatility-ai

A regime input would have to beat the NATR regime; only RK255's
landscape norm has evidence enough to be worth that test.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Gidea, M., Katz, Y. (2018). *Physica A* 491, 820–834.
  <https://arxiv.org/abs/1703.04385>. Abstract.
* The CSV's reference, arXiv 2004.01234 (not identified).
