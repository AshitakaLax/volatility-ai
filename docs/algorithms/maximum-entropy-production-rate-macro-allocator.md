---
name: maximum-entropy-production-rate-macro-allocator
title: Maximum Entropy Production Rate Macro Allocator
description: >-
  Treat capital flows between macro asset classes as a non-equilibrium thermodynamic
  system and allocate to maximise the rate of entropy production. The
  maximum-entropy-production principle is a contested hypothesis in physics; I found no
  finance study applying it to allocation, and the CSV's reference (arXiv 1709.08765)
  could not be identified.
kind: algorithm
id: RK222
rank: 222
family: Thermodynamic finance / Macro allocation
roles: [allocator]
inputs: [rates_curve, macro_releases, multi_asset_closes]
timeframe: daily
asset_classes: [index_etfs, bond_etfs, commodity_etfs]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.allocation:maxent_weights, research.catalog.allocation:mep_rebalance, research.catalog.allocation:entropy_production_rate]
related: [RK41, RK257]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Maximum Entropy Production Rate Macro Allocator

**Ledger ID RK222** · rank 222 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27

| | |
|---|---|
| Family | Thermodynamic finance / Macro allocation |
| Potential effectiveness rank | 222 (1 = strongest) |
| AI implementability rank | 239 (1 = easiest) |
| Retail advantage rank | 144 (1 = strongest) |
| Fit with this project | ⛔ (no evidence) |
| Implemented in volatility-ai | **Research code** in `research.catalog.allocation`: `maxent_weights`, `mep_rebalance`, `entropy_production_rate`; tested on synthetic data, not wired into the engine. |
| Related ledger entries | RK41, RK257 |

## In one paragraph

Treat capital flows between macro asset classes as a non-equilibrium
thermodynamic system and allocate to maximise the rate of entropy
production. The maximum-entropy-production principle is a contested
hypothesis in physics; I found no finance study applying it to
allocation, and the CSV's reference (arXiv 1709.08765) could not be
identified.

## Evidence

* **No finance study found.**

## Against, and failure modes

* No defined link between entropy production and expected returns.

## Fit with volatility-ai

An allocator for a multi-asset book; the engine trades one symbol and
the allocator in ledger §11 is not built. Without published evidence, it
is not a candidate.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* The CSV's references: SciPy; arXiv 1709.08765 (not identified).
