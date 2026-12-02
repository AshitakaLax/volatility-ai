---
name: path-signature-based-approach-to-quantum-circuit-or-quantum-inspired-optimizatio
title: Path-signature-based approach to quantum-circuit or quantum-inspired optimization
description: >-
  Optimise a circuit or encode a discrete optimisation subproblem; the title names no
  financial objective and shows no quantum advantage. The path-signature version
  describes price paths by their iterated-integral signatures and fits on those
  features.
kind: concept
rank: 2515
family: Quantum-circuit or quantum-inspired optimisation
roles: [allocator]
inputs: [macro_releases, multi_asset_closes, ohlcv_daily]
timeframe: daily
asset_classes: [individual_stocks, index_etfs, bond_etfs, commodity_etfs]
project_fit: not_useful
implemented: "no"
strategy_ids: []
code: []
related: [RK397, RK420]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Path-signature-based approach to quantum-circuit or quantum-inspired optimization

**Concept page** · shared by **63** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #2,515) ·
researched 2026-10-30

| | |
|---|---|
| Task | Quantum-circuit or quantum-inspired optimisation |
| Method | Path signatures |
| Fit with this project | ⛔ not useful · out of scope or without evidence |
| Useful for volatility-ai | **Not useful.** No quantum advantage has been shown in finance, and the book has no hard optimisation for one to solve. |
| Implemented in volatility-ai | QUBO, annealing and small-circuit simulations are research code (`quantum`). |
| Evidence | Unable to find more details (no study of this method on this task) |
| Related ledger entries | RK397, RK420 |

## What this page covers

The CSV rates every member *Low confidence — reconstructed from the
algorithm title; executable rules and source support are not
established.* The member names (for example "Signature Scholarly Quantum
Circuit Optimizer Eng-325") combine a method word, "Scholarly", a task
and a serial number, and the rows' references are software libraries or
papers the CSV's own review calls unrelated. There is no specific
algorithm behind each name to research, so this page researches what the
members share: the task, done with the method.

## In one paragraph

Optimise a circuit or encode a discrete optimisation subproblem; the
title names no financial objective and shows no quantum advantage. The
path-signature version describes price paths by their iterated-integral
signatures and fits on those features. I found no study of this method
on this task.

## The CSV's description

Proposed path-signature-based approach to quantum-circuit or
quantum-inspired optimization: Optimize a circuit or encode a discrete
optimization subproblem; the title does not specify a complete financial
objective or demonstrate a quantum advantage. This is a concept-level
interpretation of the title, not a complete trading specification: the
exact model inputs/target, calibration, entry/exit or rebalance rules,
and position sizing are not fully defined here.

## Evidence

* **Herman et al. (2023), "Quantum computing for finance," *Nature
  Reviews Physics* 5, 450–465:** surveys quantum optimisation, machine
  learning and simulation for finance; its case for finance as an early
  beneficiary is a forecast, and I found no demonstrated advantage on a
  financial problem. (Abstract.)

## Against, and failure modes

* No demonstrated quantum advantage on a financial problem; at this
  book's size a classical solver is exact.
* Signature features multiply with depth and dimension; no out-of-sample
  trading evidence found (RK328).

## Fit with volatility-ai

Nothing in this book needs a hard discrete optimisation: one symbol, lot
sizes from a strategy. Out of scope as anything but a curiosity.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Herman, D., et al. (2023). "Quantum computing for finance." *Nature
  Reviews Physics* 5, 450–465. doi:10.1038/s42254-023-00603-1. Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 2515 | Signature Scholarly Quantum Circuit Optimizer Eng-325 | Rough path theory / Tensor signatures / Stock trend forecasting | 12390 | 10032 | No |
| 2570 | Signature Scholarly Quantum Circuit Optimizer Eng-805 | Rough path theory / Tensor signatures / Stock trend forecasting | 12400 | 10043 | No |
| 2625 | Signature Scholarly Quantum Circuit Optimizer Eng-1285 | Rough path theory / Tensor signatures / Stock trend forecasting | 12410 | 10054 | No |
| 2680 | Signature Scholarly Quantum Circuit Optimizer Eng-1765 | Rough path theory / Tensor signatures / Stock trend forecasting | 12420 | 10065 | No |
| 2735 | Signature Scholarly Quantum Circuit Optimizer Eng-2245 | Rough path theory / Tensor signatures / Stock trend forecasting | 12430 | 10076 | No |
| 2790 | Signature Scholarly Quantum Circuit Optimizer Eng-2725 | Rough path theory / Tensor signatures / Stock trend forecasting | 12440 | 10087 | No |
| 2845 | Signature Scholarly Quantum Circuit Optimizer Eng-3205 | Rough path theory / Tensor signatures / Stock trend forecasting | 12450 | 10098 | No |
| 2900 | Signature Scholarly Quantum Circuit Optimizer Eng-3685 | Rough path theory / Tensor signatures / Stock trend forecasting | 12460 | 10109 | No |
| 2955 | Signature Scholarly Quantum Circuit Optimizer Eng-4165 | Rough path theory / Tensor signatures / Stock trend forecasting | 12470 | 10120 | No |
| 3010 | Signature Scholarly Quantum Circuit Optimizer Eng-4645 | Rough path theory / Tensor signatures / Stock trend forecasting | 12480 | 10131 | No |
| 3065 | Signature Scholarly Quantum Circuit Optimizer Eng-5125 | Rough path theory / Tensor signatures / Stock trend forecasting | 12490 | 10142 | No |
| 3120 | Signature Scholarly Quantum Circuit Optimizer Eng-5605 | Rough path theory / Tensor signatures / Stock trend forecasting | 12500 | 10153 | No |
| 5064 | Signature Scholarly Quantum Circuit Optimizer Eng-229 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12708 | 10030 | No |
| 5150 | Signature Scholarly Quantum Circuit Optimizer Eng-709 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12713 | 10041 | No |
| 5236 | Signature Scholarly Quantum Circuit Optimizer Eng-1189 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12718 | 10052 | No |
| 5322 | Signature Scholarly Quantum Circuit Optimizer Eng-1669 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12723 | 10063 | No |
| 5408 | Signature Scholarly Quantum Circuit Optimizer Eng-2149 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12728 | 10074 | No |
| 5494 | Signature Scholarly Quantum Circuit Optimizer Eng-2629 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12733 | 10085 | No |
| 5580 | Signature Scholarly Quantum Circuit Optimizer Eng-3109 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12738 | 10096 | No |
| 5666 | Signature Scholarly Quantum Circuit Optimizer Eng-3589 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12743 | 10107 | No |
| 5752 | Signature Scholarly Quantum Circuit Optimizer Eng-4069 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12748 | 10118 | No |
| 5838 | Signature Scholarly Quantum Circuit Optimizer Eng-4549 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12753 | 10129 | No |
| 5924 | Signature Scholarly Quantum Circuit Optimizer Eng-5029 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12758 | 10140 | No |
| 6010 | Signature Scholarly Quantum Circuit Optimizer Eng-5509 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12763 | 10151 | No |
| 6096 | Signature Scholarly Quantum Circuit Optimizer Eng-5989 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12768 | 10162 | No |
| 6833 | Signature Scholarly Quantum Circuit Optimizer Eng-37 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13316 | 13040 | No |
| 6879 | Signature Scholarly Quantum Circuit Optimizer Eng-517 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13328 | 13045 | No |
| 6925 | Signature Scholarly Quantum Circuit Optimizer Eng-997 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13340 | 13050 | No |
| 6971 | Signature Scholarly Quantum Circuit Optimizer Eng-1477 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13352 | 13055 | No |
| 7017 | Signature Scholarly Quantum Circuit Optimizer Eng-1957 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13364 | 13060 | No |
| 7063 | Signature Scholarly Quantum Circuit Optimizer Eng-2437 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13376 | 13065 | No |
| 7109 | Signature Scholarly Quantum Circuit Optimizer Eng-2917 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13388 | 13070 | No |
| 7155 | Signature Scholarly Quantum Circuit Optimizer Eng-3397 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13400 | 13075 | No |
| 7201 | Signature Scholarly Quantum Circuit Optimizer Eng-3877 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13412 | 13080 | No |
| 7247 | Signature Scholarly Quantum Circuit Optimizer Eng-4357 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13424 | 13085 | No |
| 7293 | Signature Scholarly Quantum Circuit Optimizer Eng-4837 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13436 | 13090 | No |
| 7339 | Signature Scholarly Quantum Circuit Optimizer Eng-5317 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13448 | 13095 | No |
| 7385 | Signature Scholarly Quantum Circuit Optimizer Eng-5797 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13460 | 13100 | No |
| 11498 | Signature Scholarly Quantum Circuit Optimizer Eng-133 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 7957 | 6217 | No |
| 11611 | Signature Scholarly Quantum Circuit Optimizer Eng-421 | Graph attention / Sector contagion / Stock baskets | 9820 | 6228 | No |
| 11689 | Signature Scholarly Quantum Circuit Optimizer Eng-613 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 7974 | 6238 | No |
| 11802 | Signature Scholarly Quantum Circuit Optimizer Eng-901 | Graph attention / Sector contagion / Stock baskets | 9826 | 6249 | No |
| 11880 | Signature Scholarly Quantum Circuit Optimizer Eng-1093 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 7991 | 6259 | No |
| 11993 | Signature Scholarly Quantum Circuit Optimizer Eng-1381 | Graph attention / Sector contagion / Stock baskets | 9832 | 6270 | No |
| 12071 | Signature Scholarly Quantum Circuit Optimizer Eng-1573 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8008 | 6280 | No |
| 12184 | Signature Scholarly Quantum Circuit Optimizer Eng-1861 | Graph attention / Sector contagion / Stock baskets | 9838 | 6291 | No |
| 12262 | Signature Scholarly Quantum Circuit Optimizer Eng-2053 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8025 | 6301 | No |
| 12375 | Signature Scholarly Quantum Circuit Optimizer Eng-2341 | Graph attention / Sector contagion / Stock baskets | 9844 | 6312 | No |
| 12453 | Signature Scholarly Quantum Circuit Optimizer Eng-2533 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8042 | 6322 | No |
| 12566 | Signature Scholarly Quantum Circuit Optimizer Eng-2821 | Graph attention / Sector contagion / Stock baskets | 9850 | 6333 | No |
| 12644 | Signature Scholarly Quantum Circuit Optimizer Eng-3013 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8059 | 6343 | No |
| 12757 | Signature Scholarly Quantum Circuit Optimizer Eng-3301 | Graph attention / Sector contagion / Stock baskets | 9856 | 6354 | No |
| 12835 | Signature Scholarly Quantum Circuit Optimizer Eng-3493 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8076 | 6364 | No |
| 12948 | Signature Scholarly Quantum Circuit Optimizer Eng-3781 | Graph attention / Sector contagion / Stock baskets | 9862 | 6375 | No |
| 13026 | Signature Scholarly Quantum Circuit Optimizer Eng-3973 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8093 | 6385 | No |
| 13139 | Signature Scholarly Quantum Circuit Optimizer Eng-4261 | Graph attention / Sector contagion / Stock baskets | 9868 | 6396 | No |
| 13217 | Signature Scholarly Quantum Circuit Optimizer Eng-4453 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8110 | 6406 | No |
| 13330 | Signature Scholarly Quantum Circuit Optimizer Eng-4741 | Graph attention / Sector contagion / Stock baskets | 9874 | 6417 | No |
| 13408 | Signature Scholarly Quantum Circuit Optimizer Eng-4933 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8127 | 6427 | No |
| 13521 | Signature Scholarly Quantum Circuit Optimizer Eng-5221 | Graph attention / Sector contagion / Stock baskets | 9880 | 6438 | No |
| 13599 | Signature Scholarly Quantum Circuit Optimizer Eng-5413 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8144 | 6448 | No |
| 13712 | Signature Scholarly Quantum Circuit Optimizer Eng-5701 | Graph attention / Sector contagion / Stock baskets | 9886 | 6459 | No |
| 13790 | Signature Scholarly Quantum Circuit Optimizer Eng-5893 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8161 | 6469 | No |
