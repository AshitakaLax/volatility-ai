---
name: nonlinear-approach-to-quantum-circuit-or-quantum-inspired-optimization
title: Nonlinear approach to quantum-circuit or quantum-inspired optimization
description: >-
  Optimise a circuit or encode a discrete optimisation subproblem; the title names no
  financial objective and shows no quantum advantage. The nonlinear version replaces
  linear rules with nonlinear regressions or filters.
kind: concept
rank: 2043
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
# Nonlinear approach to quantum-circuit or quantum-inspired optimization

**Concept page** · shared by **63** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #2,043) ·
researched 2026-10-30

| | |
|---|---|
| Task | Quantum-circuit or quantum-inspired optimisation |
| Method | Nonlinear models |
| Fit with this project | ⛔ not useful · out of scope or without evidence |
| Useful for volatility-ai | **Not useful.** No quantum advantage has been shown in finance, and the book has no hard optimisation for one to solve. |
| Implemented in volatility-ai | QUBO, annealing and small-circuit simulations are research code (`quantum`). |
| Evidence | Unable to find more details (no study of this method on this task) |
| Related ledger entries | RK397, RK420 |

## What this page covers

The CSV rates every member *Low confidence — reconstructed from the
algorithm title; executable rules and source support are not
established.* The member names (for example "Non-Linear Scholarly
Quantum Circuit Optimizer Mod-25") combine a method word, "Scholarly", a
task and a serial number, and the rows' references are software
libraries or papers the CSV's own review calls unrelated. There is no
specific algorithm behind each name to research, so this page researches
what the members share: the task, done with the method.

## In one paragraph

Optimise a circuit or encode a discrete optimisation subproblem; the
title names no financial objective and shows no quantum advantage. The
nonlinear version replaces linear rules with nonlinear regressions or
filters. I found no study of this method on this task.

## The CSV's description

Proposed nonlinear approach to quantum-circuit or quantum-inspired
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
* Nonlinear fits on a few thousand daily bars overfit easily; gains over
  linear rules are usually small out of sample.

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
| 2043 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-25 | Rough path theory / Tensor signatures / Stock trend forecasting | 12317 | 9901 | No |
| 2096 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-505 | Rough path theory / Tensor signatures / Stock trend forecasting | 12325 | 9916 | No |
| 2149 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-985 | Rough path theory / Tensor signatures / Stock trend forecasting | 12333 | 9931 | No |
| 2202 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-1465 | Rough path theory / Tensor signatures / Stock trend forecasting | 12341 | 9946 | No |
| 2255 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-1945 | Rough path theory / Tensor signatures / Stock trend forecasting | 12349 | 9961 | No |
| 2308 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-2425 | Rough path theory / Tensor signatures / Stock trend forecasting | 12357 | 9976 | No |
| 2361 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-2905 | Rough path theory / Tensor signatures / Stock trend forecasting | 12365 | 9991 | No |
| 2414 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-3385 | Rough path theory / Tensor signatures / Stock trend forecasting | 12373 | 10006 | No |
| 2467 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-3865 | Rough path theory / Tensor signatures / Stock trend forecasting | 12381 | 10021 | No |
| 3961 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-55 | Neural SDEs / Adversarial robustness / Stock options hedging | 12834 | 10176 | No |
| 4047 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-535 | Neural SDEs / Adversarial robustness / Stock options hedging | 12844 | 10186 | No |
| 4133 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-1015 | Neural SDEs / Adversarial robustness / Stock options hedging | 12854 | 10196 | No |
| 4219 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-1495 | Neural SDEs / Adversarial robustness / Stock options hedging | 12864 | 10206 | No |
| 4305 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-1975 | Neural SDEs / Adversarial robustness / Stock options hedging | 12874 | 10216 | No |
| 4384 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-409 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12677 | 9913 | No |
| 4469 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-889 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12681 | 9928 | No |
| 4554 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-1369 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12685 | 9943 | No |
| 4639 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-1849 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12689 | 9958 | No |
| 4724 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-2329 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12693 | 9973 | No |
| 4809 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-2809 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12697 | 9988 | No |
| 4894 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-3289 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12701 | 10003 | No |
| 4979 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-3769 | Geometric deep learning / Riemannian metrics / Stock risk parity | 12705 | 10018 | No |
| 6473 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-217 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13220 | 13016 | No |
| 6518 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-697 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13232 | 13019 | No |
| 6563 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-1177 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13244 | 13022 | No |
| 6608 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-1657 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13256 | 13025 | No |
| 6653 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-2137 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13268 | 13028 | No |
| 6698 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-2617 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13280 | 13031 | No |
| 6743 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-3097 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13292 | 13034 | No |
| 6788 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-3577 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 13304 | 13037 | No |
| 9170 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-247 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 13936 | 13650 | No |
| 9209 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-343 | Topological data analysis / Betti persistence / Stock pairs | 10576 | 9840 | No |
| 9245 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-439 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 12658 | 9843 | No |
| 9357 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-727 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 13939 | 13654 | No |
| 9396 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-823 | Topological data analysis / Betti persistence / Stock pairs | 10584 | 9857 | No |
| 9432 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-919 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 12663 | 9860 | No |
| 9544 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-1207 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 13942 | 13658 | No |
| 9583 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-1303 | Topological data analysis / Betti persistence / Stock pairs | 10592 | 9874 | No |
| 9619 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-1399 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 12668 | 9877 | No |
| 9731 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-1687 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 13945 | 13662 | No |
| 9770 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-1783 | Topological data analysis / Betti persistence / Stock pairs | 10600 | 9891 | No |
| 9806 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-1879 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 12673 | 9894 | No |
| 9899 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-121 | Graph attention / Sector contagion / Stock baskets | 9766 | 6071 | No |
| 9977 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-313 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 7846 | 6078 | No |
| 10090 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-601 | Graph attention / Sector contagion / Stock baskets | 9772 | 6088 | No |
| 10168 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-793 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 7860 | 6095 | No |
| 10281 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-1081 | Graph attention / Sector contagion / Stock baskets | 9778 | 6105 | No |
| 10359 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-1273 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 7874 | 6112 | No |
| 10472 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-1561 | Graph attention / Sector contagion / Stock baskets | 9784 | 6122 | No |
| 10550 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-1753 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 7888 | 6129 | No |
| 10663 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-2041 | Graph attention / Sector contagion / Stock baskets | 9790 | 6139 | No |
| 10741 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-2233 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 7902 | 6146 | No |
| 10854 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-2521 | Graph attention / Sector contagion / Stock baskets | 9796 | 6156 | No |
| 10932 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-2713 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 7916 | 6163 | No |
| 11045 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-3001 | Graph attention / Sector contagion / Stock baskets | 9802 | 6173 | No |
| 11123 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-3193 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 7930 | 6180 | No |
| 11236 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-3481 | Graph attention / Sector contagion / Stock baskets | 9808 | 6190 | No |
| 11314 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-3673 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 7944 | 6197 | No |
| 11427 | Non-Linear Scholarly Quantum Circuit Optimizer Mod-3961 | Graph attention / Sector contagion / Stock baskets | 9814 | 6207 | No |
| 13902 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-151 | Delay differential equations / Controlled ODEs / Stock execution | 11099 | 6008 | No |
| 13920 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-631 | Delay differential equations / Controlled ODEs / Stock execution | 11103 | 6023 | No |
| 13938 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-1111 | Delay differential equations / Controlled ODEs / Stock execution | 11107 | 6038 | No |
| 13956 | Non-Linear Scholarly Quantum Circuit Optimizer Sys-1591 | Delay differential equations / Controlled ODEs / Stock execution | 11111 | 6053 | No |
