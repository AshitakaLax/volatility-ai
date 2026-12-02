---
name: geometry-aware-approach-to-quantum-circuit-or-quantum-inspired-optimization
title: Geometry-aware approach to quantum-circuit or quantum-inspired optimization
description: >-
  Optimise a circuit or encode a discrete optimisation subproblem; the title names no
  financial objective and shows no quantum advantage. The geometry-aware version works
  on the curved space of covariance matrices or another manifold.
kind: concept
rank: 2067
family: Quantum-circuit or quantum-inspired optimisation
roles: [allocator]
inputs: [multi_asset_closes, ohlcv_daily, macro_releases]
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
# Geometry-aware approach to quantum-circuit or quantum-inspired optimization

**Concept page** · shared by **62** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #2,067) ·
researched 2026-10-30

| | |
|---|---|
| Task | Quantum-circuit or quantum-inspired optimisation |
| Method | Geometry-aware (Riemannian) methods |
| Fit with this project | ⛔ not useful · out of scope or without evidence |
| Useful for volatility-ai | **Not useful.** No quantum advantage has been shown in finance, and the book has no hard optimisation for one to solve. |
| Implemented in volatility-ai | QUBO, annealing and small-circuit simulations are research code (`quantum`). |
| Evidence | Unable to find more details (no study of this method on this task) |
| Related ledger entries | RK397, RK420 |

## What this page covers

The CSV rates every member *Low confidence — reconstructed from the
algorithm title; executable rules and source support are not
established.* The member names (for example "Riemannian Scholarly
Quantum Circuit Optimizer Mod-265") combine a method word, "Scholarly",
a task and a serial number, and the rows' references are software
libraries or papers the CSV's own review calls unrelated. There is no
specific algorithm behind each name to research, so this page researches
what the members share: the task, done with the method.

## In one paragraph

Optimise a circuit or encode a discrete optimisation subproblem; the
title names no financial objective and shows no quantum advantage. The
geometry-aware version works on the curved space of covariance matrices
or another manifold. I found no study of this method on this task.

## The CSV's description

Proposed geometry-aware approach to quantum-circuit or quantum-inspired
optimization: Optimize a circuit or encode a discrete optimization
subproblem; the title does not specify a complete financial objective or
demonstrate a quantum advantage. This is a concept-level interpretation
of the title, not a complete trading specification: the exact model
inputs/target, calibration, entry/exit or rebalance rules, and position
sizing are not fully defined here.

## Evidence

* **Herman et al. (2023), "Quantum computing for finance," *Nature
  Reviews Physics* 5, 450–465:** surveys quantum optimisation, machine
  learning and simulation for finance; its case for finance as an early
  beneficiary is a forecast, and I found no demonstrated advantage on a
  financial problem. (Abstract.)

## Against, and failure modes

* No demonstrated quantum advantage on a financial problem; at this
  book's size a classical solver is exact.
* No portfolio study shows Riemannian methods beating shrinkage (RK230).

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
| 2067 | Riemannian Scholarly Quantum Circuit Optimizer Mod-265 | Rough path theory / Tensor signatures / Stock trend forecasting | 12321 | 9909 | No |
| 2120 | Riemannian Scholarly Quantum Circuit Optimizer Mod-745 | Rough path theory / Tensor signatures / Stock trend forecasting | 12329 | 9924 | No |
| 2173 | Riemannian Scholarly Quantum Circuit Optimizer Mod-1225 | Rough path theory / Tensor signatures / Stock trend forecasting | 12337 | 9939 | No |
| 2226 | Riemannian Scholarly Quantum Circuit Optimizer Mod-1705 | Rough path theory / Tensor signatures / Stock trend forecasting | 12345 | 9954 | No |
| 2279 | Riemannian Scholarly Quantum Circuit Optimizer Mod-2185 | Rough path theory / Tensor signatures / Stock trend forecasting | 12353 | 9969 | No |
| 2332 | Riemannian Scholarly Quantum Circuit Optimizer Mod-2665 | Rough path theory / Tensor signatures / Stock trend forecasting | 12361 | 9984 | No |
| 2385 | Riemannian Scholarly Quantum Circuit Optimizer Mod-3145 | Rough path theory / Tensor signatures / Stock trend forecasting | 12369 | 9999 | No |
| 2438 | Riemannian Scholarly Quantum Circuit Optimizer Mod-3625 | Rough path theory / Tensor signatures / Stock trend forecasting | 12377 | 10014 | No |
| 4005 | Riemannian Scholarly Quantum Circuit Optimizer Sys-295 | Neural SDEs / Adversarial robustness / Stock options hedging | 13725 | 10488 | No |
| 4091 | Riemannian Scholarly Quantum Circuit Optimizer Sys-775 | Neural SDEs / Adversarial robustness / Stock options hedging | 13726 | 10490 | No |
| 4177 | Riemannian Scholarly Quantum Circuit Optimizer Sys-1255 | Neural SDEs / Adversarial robustness / Stock options hedging | 13727 | 10492 | No |
| 4263 | Riemannian Scholarly Quantum Circuit Optimizer Sys-1735 | Neural SDEs / Adversarial robustness / Stock options hedging | 13728 | 10494 | No |
| 4344 | Riemannian Scholarly Quantum Circuit Optimizer Mod-169 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12675 | 9906 | No |
| 4429 | Riemannian Scholarly Quantum Circuit Optimizer Mod-649 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12679 | 9921 | No |
| 4514 | Riemannian Scholarly Quantum Circuit Optimizer Mod-1129 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12683 | 9936 | No |
| 4599 | Riemannian Scholarly Quantum Circuit Optimizer Mod-1609 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12687 | 9951 | No |
| 4684 | Riemannian Scholarly Quantum Circuit Optimizer Mod-2089 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12691 | 9966 | No |
| 4769 | Riemannian Scholarly Quantum Circuit Optimizer Mod-2569 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12695 | 9981 | No |
| 4854 | Riemannian Scholarly Quantum Circuit Optimizer Mod-3049 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12699 | 9996 | No |
| 4939 | Riemannian Scholarly Quantum Circuit Optimizer Mod-3529 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12703 | 10011 | No |
| 6497 | Riemannian Scholarly Quantum Circuit Optimizer Mod-457 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13814 | 13666 | No |
| 6542 | Riemannian Scholarly Quantum Circuit Optimizer Mod-937 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13819 | 13668 | No |
| 6587 | Riemannian Scholarly Quantum Circuit Optimizer Mod-1417 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13824 | 13670 | No |
| 6632 | Riemannian Scholarly Quantum Circuit Optimizer Mod-1897 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13829 | 13672 | No |
| 6677 | Riemannian Scholarly Quantum Circuit Optimizer Mod-2377 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13834 | 13674 | No |
| 6722 | Riemannian Scholarly Quantum Circuit Optimizer Mod-2857 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13839 | 13676 | No |
| 6767 | Riemannian Scholarly Quantum Circuit Optimizer Mod-3337 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13844 | 13678 | No |
| 6812 | Riemannian Scholarly Quantum Circuit Optimizer Mod-3817 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13849 | 13680 | No |
| 9076 | Riemannian Scholarly Quantum Circuit Optimizer Sys-7 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 13992 | 13648 | No |
| 9114 | Riemannian Scholarly Quantum Circuit Optimizer Sys-103 | Topological data analysis / Betti persistence / Stock pairs | 10572 | 9832 | No |
| 9150 | Riemannian Scholarly Quantum Circuit Optimizer Sys-199 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 12654 | 9834 | No |
| 9263 | Riemannian Scholarly Quantum Circuit Optimizer Sys-487 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 14001 | 13652 | No |
| 9301 | Riemannian Scholarly Quantum Circuit Optimizer Sys-583 | Topological data analysis / Betti persistence / Stock pairs | 10580 | 9849 | No |
| 9337 | Riemannian Scholarly Quantum Circuit Optimizer Sys-679 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 12659 | 9851 | No |
| 9450 | Riemannian Scholarly Quantum Circuit Optimizer Sys-967 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 14010 | 13656 | No |
| 9488 | Riemannian Scholarly Quantum Circuit Optimizer Sys-1063 | Topological data analysis / Betti persistence / Stock pairs | 10588 | 9866 | No |
| 9524 | Riemannian Scholarly Quantum Circuit Optimizer Sys-1159 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 12664 | 9868 | No |
| 9637 | Riemannian Scholarly Quantum Circuit Optimizer Sys-1447 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 14019 | 13660 | No |
| 9675 | Riemannian Scholarly Quantum Circuit Optimizer Sys-1543 | Topological data analysis / Betti persistence / Stock pairs | 10596 | 9883 | No |
| 9711 | Riemannian Scholarly Quantum Circuit Optimizer Sys-1639 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 12669 | 9885 | No |
| 9824 | Riemannian Scholarly Quantum Circuit Optimizer Sys-1927 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 14028 | 13664 | No |
| 9881 | Riemannian Scholarly Quantum Circuit Optimizer Mod-73 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 10605 | 9904 | No |
| 9997 | Riemannian Scholarly Quantum Circuit Optimizer Mod-361 | Graph attention / Sector contagion / Stock baskets | 11118 | 9911 | No |
| 10072 | Riemannian Scholarly Quantum Circuit Optimizer Mod-553 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 10611 | 9919 | No |
| 10188 | Riemannian Scholarly Quantum Circuit Optimizer Mod-841 | Graph attention / Sector contagion / Stock baskets | 11124 | 9926 | No |
| 10263 | Riemannian Scholarly Quantum Circuit Optimizer Mod-1033 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 10617 | 9934 | No |
| 10379 | Riemannian Scholarly Quantum Circuit Optimizer Mod-1321 | Graph attention / Sector contagion / Stock baskets | 11130 | 9941 | No |
| 10454 | Riemannian Scholarly Quantum Circuit Optimizer Mod-1513 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 10623 | 9949 | No |
| 10570 | Riemannian Scholarly Quantum Circuit Optimizer Mod-1801 | Graph attention / Sector contagion / Stock baskets | 11136 | 9956 | No |
| 10645 | Riemannian Scholarly Quantum Circuit Optimizer Mod-1993 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 10629 | 9964 | No |
| 10761 | Riemannian Scholarly Quantum Circuit Optimizer Mod-2281 | Graph attention / Sector contagion / Stock baskets | 11142 | 9971 | No |
| 10836 | Riemannian Scholarly Quantum Circuit Optimizer Mod-2473 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 10635 | 9979 | No |
| 10952 | Riemannian Scholarly Quantum Circuit Optimizer Mod-2761 | Graph attention / Sector contagion / Stock baskets | 11148 | 9986 | No |
| 11027 | Riemannian Scholarly Quantum Circuit Optimizer Mod-2953 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 10641 | 9994 | No |
| 11143 | Riemannian Scholarly Quantum Circuit Optimizer Mod-3241 | Graph attention / Sector contagion / Stock baskets | 11154 | 10001 | No |
| 11218 | Riemannian Scholarly Quantum Circuit Optimizer Mod-3433 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 10647 | 10009 | No |
| 11334 | Riemannian Scholarly Quantum Circuit Optimizer Mod-3721 | Graph attention / Sector contagion / Stock baskets | 11160 | 10016 | No |
| 11409 | Riemannian Scholarly Quantum Circuit Optimizer Mod-3913 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 10653 | 10024 | No |
| 13911 | Riemannian Scholarly Quantum Circuit Optimizer Sys-391 | Delay differential equations / Controlled ODEs / Stock execution | 11100 | 9841 | No |
| 13929 | Riemannian Scholarly Quantum Circuit Optimizer Sys-871 | Delay differential equations / Controlled ODEs / Stock execution | 11104 | 9858 | No |
| 13947 | Riemannian Scholarly Quantum Circuit Optimizer Sys-1351 | Delay differential equations / Controlled ODEs / Stock execution | 11108 | 9875 | No |
| 13965 | Riemannian Scholarly Quantum Circuit Optimizer Sys-1831 | Delay differential equations / Controlled ODEs / Stock execution | 11112 | 9892 | No |
