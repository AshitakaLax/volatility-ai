---
name: neural-network-based-approach-to-quantum-circuit-or-quantum-inspired-optimizatio
title: Neural-network-based approach to quantum-circuit or quantum-inspired optimization
description: >-
  Optimise a circuit or encode a discrete optimisation subproblem; the title names no
  financial objective and shows no quantum advantage. The neural-network version fits a
  neural network to the task.
kind: concept
rank: 2529
family: Quantum-circuit or quantum-inspired optimisation
roles: [allocator]
inputs: [trained_model, macro_releases, multi_asset_closes, ohlcv_daily]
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
# Neural-network-based approach to quantum-circuit or quantum-inspired optimization

**Concept page** · shared by **62** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #2,529) ·
researched 2026-10-30

| | |
|---|---|
| Task | Quantum-circuit or quantum-inspired optimisation |
| Method | Neural networks |
| Fit with this project | ⛔ not useful · out of scope or without evidence |
| Useful for volatility-ai | **Not useful.** No quantum advantage has been shown in finance, and the book has no hard optimisation for one to solve. |
| Implemented in volatility-ai | QUBO, annealing and small-circuit simulations are research code (`quantum`). |
| Evidence | Unable to find more details (no study of this method on this task) |
| Related ledger entries | RK397, RK420 |

## What this page covers

The CSV rates every member *Low confidence — reconstructed from the
algorithm title; executable rules and source support are not
established.* The member names (for example "Neural Scholarly Quantum
Circuit Optimizer Eng-445") combine a method word, "Scholarly", a task
and a serial number, and the rows' references are software libraries or
papers the CSV's own review calls unrelated. There is no specific
algorithm behind each name to research, so this page researches what the
members share: the task, done with the method.

## In one paragraph

Optimise a circuit or encode a discrete optimisation subproblem; the
title names no financial objective and shows no quantum advantage. The
neural-network version fits a neural network to the task. I found no
study of this method on this task.

## The CSV's description

Proposed neural-network-based approach to quantum-circuit or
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
* Neural forecasts on one index have not reliably beaten simple rules;
  an LSTM's stock picks were largely short-term reversal (Fischer &
  Krauss 2018, RK292).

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
| 2529 | Neural Scholarly Quantum Circuit Optimizer Eng-445 | Rough path theory / Tensor signatures / Stock trend forecasting | 12393 | 10034 | No |
| 2584 | Neural Scholarly Quantum Circuit Optimizer Eng-925 | Rough path theory / Tensor signatures / Stock trend forecasting | 12403 | 10045 | No |
| 2639 | Neural Scholarly Quantum Circuit Optimizer Eng-1405 | Rough path theory / Tensor signatures / Stock trend forecasting | 12413 | 10056 | No |
| 2694 | Neural Scholarly Quantum Circuit Optimizer Eng-1885 | Rough path theory / Tensor signatures / Stock trend forecasting | 12423 | 10067 | No |
| 2749 | Neural Scholarly Quantum Circuit Optimizer Eng-2365 | Rough path theory / Tensor signatures / Stock trend forecasting | 12433 | 10078 | No |
| 2804 | Neural Scholarly Quantum Circuit Optimizer Eng-2845 | Rough path theory / Tensor signatures / Stock trend forecasting | 12443 | 10089 | No |
| 2859 | Neural Scholarly Quantum Circuit Optimizer Eng-3325 | Rough path theory / Tensor signatures / Stock trend forecasting | 12453 | 10100 | No |
| 2914 | Neural Scholarly Quantum Circuit Optimizer Eng-3805 | Rough path theory / Tensor signatures / Stock trend forecasting | 12463 | 10111 | No |
| 2969 | Neural Scholarly Quantum Circuit Optimizer Eng-4285 | Rough path theory / Tensor signatures / Stock trend forecasting | 12473 | 10122 | No |
| 3024 | Neural Scholarly Quantum Circuit Optimizer Eng-4765 | Rough path theory / Tensor signatures / Stock trend forecasting | 12483 | 10133 | No |
| 3079 | Neural Scholarly Quantum Circuit Optimizer Eng-5245 | Rough path theory / Tensor signatures / Stock trend forecasting | 12493 | 10144 | No |
| 3134 | Neural Scholarly Quantum Circuit Optimizer Eng-5725 | Rough path theory / Tensor signatures / Stock trend forecasting | 12503 | 10155 | No |
| 5086 | Neural Scholarly Quantum Circuit Optimizer Eng-349 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12709 | 10033 | No |
| 5172 | Neural Scholarly Quantum Circuit Optimizer Eng-829 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12714 | 10044 | No |
| 5258 | Neural Scholarly Quantum Circuit Optimizer Eng-1309 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12719 | 10055 | No |
| 5344 | Neural Scholarly Quantum Circuit Optimizer Eng-1789 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12724 | 10066 | No |
| 5430 | Neural Scholarly Quantum Circuit Optimizer Eng-2269 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12729 | 10077 | No |
| 5516 | Neural Scholarly Quantum Circuit Optimizer Eng-2749 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12734 | 10088 | No |
| 5602 | Neural Scholarly Quantum Circuit Optimizer Eng-3229 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12739 | 10099 | No |
| 5688 | Neural Scholarly Quantum Circuit Optimizer Eng-3709 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12744 | 10110 | No |
| 5774 | Neural Scholarly Quantum Circuit Optimizer Eng-4189 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12749 | 10121 | No |
| 5860 | Neural Scholarly Quantum Circuit Optimizer Eng-4669 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12754 | 10132 | No |
| 5946 | Neural Scholarly Quantum Circuit Optimizer Eng-5149 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12759 | 10143 | No |
| 6032 | Neural Scholarly Quantum Circuit Optimizer Eng-5629 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12764 | 10154 | No |
| 6843 | Neural Scholarly Quantum Circuit Optimizer Eng-157 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13320 | 13041 | No |
| 6889 | Neural Scholarly Quantum Circuit Optimizer Eng-637 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13332 | 13046 | No |
| 6935 | Neural Scholarly Quantum Circuit Optimizer Eng-1117 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13344 | 13051 | No |
| 6981 | Neural Scholarly Quantum Circuit Optimizer Eng-1597 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13356 | 13056 | No |
| 7027 | Neural Scholarly Quantum Circuit Optimizer Eng-2077 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13368 | 13061 | No |
| 7073 | Neural Scholarly Quantum Circuit Optimizer Eng-2557 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13380 | 13066 | No |
| 7119 | Neural Scholarly Quantum Circuit Optimizer Eng-3037 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13392 | 13071 | No |
| 7165 | Neural Scholarly Quantum Circuit Optimizer Eng-3517 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13404 | 13076 | No |
| 7211 | Neural Scholarly Quantum Circuit Optimizer Eng-3997 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13416 | 13081 | No |
| 7257 | Neural Scholarly Quantum Circuit Optimizer Eng-4477 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13428 | 13086 | No |
| 7303 | Neural Scholarly Quantum Circuit Optimizer Eng-4957 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13440 | 13091 | No |
| 7349 | Neural Scholarly Quantum Circuit Optimizer Eng-5437 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13452 | 13096 | No |
| 7395 | Neural Scholarly Quantum Circuit Optimizer Eng-5917 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13464 | 13101 | No |
| 11467 | Neural Scholarly Quantum Circuit Optimizer Eng-61 | Graph attention / Sector contagion / Stock baskets | 9815 | 6212 | No |
| 11544 | Neural Scholarly Quantum Circuit Optimizer Eng-253 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 7962 | 6222 | No |
| 11658 | Neural Scholarly Quantum Circuit Optimizer Eng-541 | Graph attention / Sector contagion / Stock baskets | 9821 | 6233 | No |
| 11735 | Neural Scholarly Quantum Circuit Optimizer Eng-733 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 7979 | 6243 | No |
| 11849 | Neural Scholarly Quantum Circuit Optimizer Eng-1021 | Graph attention / Sector contagion / Stock baskets | 9827 | 6254 | No |
| 11926 | Neural Scholarly Quantum Circuit Optimizer Eng-1213 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 7996 | 6264 | No |
| 12040 | Neural Scholarly Quantum Circuit Optimizer Eng-1501 | Graph attention / Sector contagion / Stock baskets | 9833 | 6275 | No |
| 12117 | Neural Scholarly Quantum Circuit Optimizer Eng-1693 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8013 | 6285 | No |
| 12231 | Neural Scholarly Quantum Circuit Optimizer Eng-1981 | Graph attention / Sector contagion / Stock baskets | 9839 | 6296 | No |
| 12308 | Neural Scholarly Quantum Circuit Optimizer Eng-2173 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8030 | 6306 | No |
| 12422 | Neural Scholarly Quantum Circuit Optimizer Eng-2461 | Graph attention / Sector contagion / Stock baskets | 9845 | 6317 | No |
| 12499 | Neural Scholarly Quantum Circuit Optimizer Eng-2653 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8047 | 6327 | No |
| 12613 | Neural Scholarly Quantum Circuit Optimizer Eng-2941 | Graph attention / Sector contagion / Stock baskets | 9851 | 6338 | No |
| 12690 | Neural Scholarly Quantum Circuit Optimizer Eng-3133 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8064 | 6348 | No |
| 12804 | Neural Scholarly Quantum Circuit Optimizer Eng-3421 | Graph attention / Sector contagion / Stock baskets | 9857 | 6359 | No |
| 12881 | Neural Scholarly Quantum Circuit Optimizer Eng-3613 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8081 | 6369 | No |
| 12995 | Neural Scholarly Quantum Circuit Optimizer Eng-3901 | Graph attention / Sector contagion / Stock baskets | 9863 | 6380 | No |
| 13072 | Neural Scholarly Quantum Circuit Optimizer Eng-4093 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8098 | 6390 | No |
| 13186 | Neural Scholarly Quantum Circuit Optimizer Eng-4381 | Graph attention / Sector contagion / Stock baskets | 9869 | 6401 | No |
| 13263 | Neural Scholarly Quantum Circuit Optimizer Eng-4573 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8115 | 6411 | No |
| 13377 | Neural Scholarly Quantum Circuit Optimizer Eng-4861 | Graph attention / Sector contagion / Stock baskets | 9875 | 6422 | No |
| 13454 | Neural Scholarly Quantum Circuit Optimizer Eng-5053 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8132 | 6432 | No |
| 13568 | Neural Scholarly Quantum Circuit Optimizer Eng-5341 | Graph attention / Sector contagion / Stock baskets | 9881 | 6443 | No |
| 13645 | Neural Scholarly Quantum Circuit Optimizer Eng-5533 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 8149 | 6453 | No |
| 13759 | Neural Scholarly Quantum Circuit Optimizer Eng-5821 | Graph attention / Sector contagion / Stock baskets | 9887 | 6464 | No |
