---
name: quantum-annealing-graph-partitioning-statistical-arbitrage
title: Quantum Annealing Graph Partitioning Statistical Arbitrage
description: >-
  Partition a stock cointegration network into market-neutral clusters by solving
  Max-Cut QUBOs on a quantum annealer. The combinatorial step (partitioning, cuts,
  independent sets) is solved just as well by classical heuristics at these sizes, and
  the strategy needs a stock universe and short legs.
kind: algorithm
id: RK182
rank: 182
family: Quantum computing / Graph partitioning / Statistical arbitrage
roles: [relative_value]
inputs: [ohlcv_intraday, multi_asset_closes, ohlcv_daily]
timeframe: intraday
asset_classes: [stock_universe]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.quantum:simulated_annealing]
related: [RK175, RK270, RK305]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Quantum Annealing Graph Partitioning Statistical Arbitrage

**Ledger ID RK182** · rank 182 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-30

| | |
|---|---|
| Family | Quantum computing / Graph partitioning / Statistical arbitrage |
| Potential effectiveness rank | 182 (1 = strongest) |
| AI implementability rank | 326 (1 = easiest) |
| Retail advantage rank | 1,809 (1 = strongest) |
| Fit with this project | ⛔ not useful |
| Useful for volatility-ai | **Not useful.** A short-leg stock-universe trade on hardware with no demonstrated advantage. |
| Implemented in volatility-ai | **Research code** `research.catalog.quantum`: `simulated_annealing`. |
| Related ledger entries | RK175, RK270, RK305 |

## In one paragraph

Partition a stock cointegration network into market-neutral clusters by
solving Max-Cut QUBOs on a quantum annealer. The combinatorial step
(partitioning, cuts, independent sets) is solved just as well by
classical heuristics at these sizes, and the strategy needs a stock
universe and short legs.

## Evidence

* **Sharma, Mysore Venkatesh & Kachroo (2025, arXiv 2509.07766):** stock
  clustering by QUBO on a D-Wave annealer, with claimed solution-quality
  gains; the authors' claim. (Abstract.)
* **No quantum advantage for portfolio problems** has been shown: QAOA
  benchmarks (Brandhofer et al. 2023, *Quantum Information Processing*)
  study circuit choices and noise on toy portfolios. (Abstract.)
* **No study found** that tests this combination as a trading strategy.

## Against, and failure modes

* Today's quantum devices solve toy instances; classical annealing
  matches them.

## Fit with volatility-ai

A relative-value trade between assets: it needs a short leg and a
universe of related instruments, and the engine trades one leveraged ETF
long-only. Out of scope as a strategy.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Sharma, Mysore Venkatesh, Kachroo (2025). Toward Quantum Utility in
  Finance. <https://arxiv.org/abs/2509.07766>. Abstract.
* Brandhofer, S. et al. (2023). Benchmarking the performance of
  portfolio optimization with QAOA. *Quantum Information Processing* 22.
  <https://arxiv.org/abs/2207.10555>. Abstract.
