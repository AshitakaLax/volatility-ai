---
name: quantum-annealing-binary-matrix-factorization-statistical-arbitrage
title: Quantum Annealing Binary Matrix Factorization Statistical Arbitrage
description: >-
  Factor a stock return matrix into binary factor memberships by QUBOs on an annealer
  and trade the independent latent factors (O'Malley et al.'s factorisation, RK270).
kind: algorithm
id: RK186
rank: 186
family: Quantum computing / Matrix factorization / Statistical arbitrage
roles: [relative_value, allocator]
inputs: [ohlcv_intraday, fundamentals, stock_universe, ohlcv_daily]
timeframe: intraday
asset_classes: [individual_stocks, stock_universe]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.quantum:binary_matrix_factorization]
related: [RK175, RK270, RK305]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Quantum Annealing Binary Matrix Factorization Statistical Arbitrage

**Ledger ID RK186** · rank 186 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-30

| | |
|---|---|
| Family | Quantum computing / Matrix factorization / Statistical arbitrage |
| Potential effectiveness rank | 186 (1 = strongest) |
| AI implementability rank | 323 (1 = easiest) |
| Retail advantage rank | 290 (1 = strongest) |
| Fit with this project | ⛔ not useful |
| Useful for volatility-ai | **Not useful.** A short-leg stock-universe trade on hardware with no demonstrated advantage. |
| Implemented in volatility-ai | **Research code** `research.catalog.quantum`: `binary_matrix_factorization`. |
| Related ledger entries | RK175, RK270, RK305 |

## In one paragraph

Factor a stock return matrix into binary factor memberships by QUBOs on
an annealer and trade the independent latent factors (O'Malley et al.'s
factorisation, RK270). The combinatorial step (partitioning, cuts,
independent sets) is solved just as well by classical heuristics at
these sizes, and the strategy needs a stock universe and short legs.

## Evidence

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

* Brandhofer, S. et al. (2023). Benchmarking the performance of
  portfolio optimization with QAOA. *Quantum Information Processing* 22.
  <https://arxiv.org/abs/2207.10555>. Abstract.
