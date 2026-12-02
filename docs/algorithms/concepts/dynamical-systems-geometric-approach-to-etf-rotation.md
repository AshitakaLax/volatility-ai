---
name: dynamical-systems-geometric-approach-to-etf-rotation
title: Dynamical-systems/geometric approach to ETF rotation
description: >-
  Rank a defined ETF universe by momentum, trend or risk and rotate on a fixed schedule,
  with a defensive asset and a cost model. The dynamical-systems version models the
  market as a Hamiltonian or delay-differential system and acts on its fitted state.
kind: concept
rank: 1227
family: ETF rotation
roles: [allocator]
inputs: [stock_universe, ohlcv_daily, order_book_l2]
timeframe: daily
asset_classes: [index_etfs, individual_stocks, stock_universe, options]
project_fit: not_useful
implemented: partial
strategy_ids: []
code: []
related: [X3, X2, RK3, RK17, C-E2, A5]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Dynamical-systems/geometric approach to ETF rotation

**Concept page** · shared by **62** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #1,227) ·
researched 2026-10-30

| | |
|---|---|
| Task | ETF rotation |
| Method | Dynamical-systems / geometric (e.g. Hamiltonian) models |
| Fit with this project | ⛔ not useful · out of scope or without evidence |
| Useful for volatility-ai | **Not useful.** No published evidence of imposed dynamical-systems models improving ETF rotation over relative strength with an absolute filter (X3, RK3). |
| Implemented in volatility-ai | `tools/rotation.py` runs relative strength (X3), defensive rotation (X2), dual momentum (RK3) and HRP weights (A5); Faber's moving-average filter is built (`tactical_allocation`, C-E2, RK17). |
| Evidence | Unable to find more details (no study of this method on this task) |
| Related ledger entries | X3, X2, RK3, RK17, C-E2, A5 |

## What this page covers

The CSV rates every member *Low confidence — reconstructed from the
algorithm title; executable rules and source support are not
established.* The member names (for example "Hamiltonian Scholarly ETF
Rotation Model Sys-185") combine a method word, "Scholarly", a task and
a serial number, and the rows' references are software libraries or
papers the CSV's own review calls unrelated. There is no specific
algorithm behind each name to research, so this page researches what the
members share: the task, done with the method.

## In one paragraph

Rank a defined ETF universe by momentum, trend or risk and rotate on a
fixed schedule, with a defensive asset and a cost model. The
dynamical-systems version models the market as a Hamiltonian or
delay-differential system and acts on its fitted state. I found no study
of this method on this task.

## The CSV's description

Proposed dynamical-systems/geometric approach to ETF rotation: Rank a
defined ETF universe using a specified momentum, trend, or risk signal
and rotate exposure on a fixed schedule, with a defined defensive
allocation and trading-cost model. This is a concept-level
interpretation of the title, not a complete trading specification: the
exact model inputs/target, calibration, entry/exit or rebalance rules,
and position sizing are not fully defined here.

## Evidence

* **Faber (2007), "A Quantitative Approach to Tactical Asset
  Allocation":** a 10-month moving-average filter across asset classes
  gave comparable returns with much lower volatility and drawdown (see
  RK17). (Summaries.)
* **Antonacci (2012, published 2017), "Risk Premia Harvesting Through
  Dual Momentum":** relative strength picks the asset, absolute momentum
  against T-bills decides whether to hold it (see RK3). (Paper summary.)

## Against, and failure modes

* Rotation results depend heavily on the universe and the rebalance day;
  many published variants are fitted on the same few decades.
* Momentum-based rotation lags turning points and whipsaws in sideways
  markets.
* The physics is imposed, not estimated from evidence; no trading study
  found.

## Fit with volatility-ai

Built as X3 (relative-strength rotation), X2 (defensive rotation), RK3
(dual momentum) and C-E2 (Faber TAA), none yet measured. A rotation
sleeve sits beside the TQQQ grid.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Faber, M. T. (2007). "A Quantitative Approach to Tactical Asset
  Allocation." *Journal of Wealth Management*. Summaries; see RK17.
* Antonacci, G. (2017). "Risk Premia Harvesting Through Dual Momentum."
  See RK3.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 1227 | Hamiltonian Scholarly ETF Rotation Model Sys-185 | Rough path theory / Tensor signatures / Stock trend forecasting | 8335 | 7646 | No |
| 1244 | Hamiltonian Scholarly ETF Rotation Model Sys-665 | Rough path theory / Tensor signatures / Stock trend forecasting | 8375 | 7668 | No |
| 1261 | Hamiltonian Scholarly ETF Rotation Model Sys-1145 | Rough path theory / Tensor signatures / Stock trend forecasting | 8415 | 7690 | No |
| 1278 | Hamiltonian Scholarly ETF Rotation Model Sys-1625 | Rough path theory / Tensor signatures / Stock trend forecasting | 8455 | 7712 | No |
| 3227 | Hamiltonian Scholarly ETF Rotation Model Sys-377 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 6611 | 6613 | No |
| 3249 | Hamiltonian Scholarly ETF Rotation Model Sys-857 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 6650 | 6649 | No |
| 3271 | Hamiltonian Scholarly ETF Rotation Model Sys-1337 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 6689 | 6685 | No |
| 3293 | Hamiltonian Scholarly ETF Rotation Model Sys-1817 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 6728 | 6721 | No |
| 3968 | Hamiltonian Scholarly ETF Rotation Model Sys-89 | Geometric deep learning / Riemannian metrics / Stock risk parity | 6587 | 8473 | No |
| 4054 | Hamiltonian Scholarly ETF Rotation Model Sys-569 | Geometric deep learning / Riemannian metrics / Stock risk parity | 6626 | 8508 | No |
| 4140 | Hamiltonian Scholarly ETF Rotation Model Sys-1049 | Geometric deep learning / Riemannian metrics / Stock risk parity | 6665 | 8543 | No |
| 4226 | Hamiltonian Scholarly ETF Rotation Model Sys-1529 | Geometric deep learning / Riemannian metrics / Stock risk parity | 6704 | 8578 | No |
| 4350 | Hamiltonian Scholarly ETF Rotation Model Mod-215 | Neural SDEs / Adversarial robustness / Stock options hedging | 10411 | 8629 | No |
| 4435 | Hamiltonian Scholarly ETF Rotation Model Mod-695 | Neural SDEs / Adversarial robustness / Stock options hedging | 10419 | 8666 | No |
| 4520 | Hamiltonian Scholarly ETF Rotation Model Mod-1175 | Neural SDEs / Adversarial robustness / Stock options hedging | 10427 | 8703 | No |
| 4605 | Hamiltonian Scholarly ETF Rotation Model Mod-1655 | Neural SDEs / Adversarial robustness / Stock options hedging | 10435 | 8740 | No |
| 4690 | Hamiltonian Scholarly ETF Rotation Model Mod-2135 | Neural SDEs / Adversarial robustness / Stock options hedging | 10443 | 8777 | No |
| 4775 | Hamiltonian Scholarly ETF Rotation Model Mod-2615 | Neural SDEs / Adversarial robustness / Stock options hedging | 10451 | 8814 | No |
| 4860 | Hamiltonian Scholarly ETF Rotation Model Mod-3095 | Neural SDEs / Adversarial robustness / Stock options hedging | 10459 | 8851 | No |
| 4945 | Hamiltonian Scholarly ETF Rotation Model Mod-3575 | Neural SDEs / Adversarial robustness / Stock options hedging | 10467 | 8888 | No |
| 7538 | Hamiltonian Scholarly ETF Rotation Model Sys-281 | Graph attention / Sector contagion / Stock baskets | 12281 | 13166 | No |
| 7569 | Hamiltonian Scholarly ETF Rotation Model Sys-761 | Graph attention / Sector contagion / Stock baskets | 12291 | 13180 | No |
| 7600 | Hamiltonian Scholarly ETF Rotation Model Sys-1241 | Graph attention / Sector contagion / Stock baskets | 12301 | 13194 | No |
| 7631 | Hamiltonian Scholarly ETF Rotation Model Sys-1721 | Graph attention / Sector contagion / Stock baskets | 12311 | 13208 | No |
| 7658 | Hamiltonian Scholarly ETF Rotation Model Mod-119 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 6753 | 8622 | No |
| 7690 | Hamiltonian Scholarly ETF Rotation Model Mod-599 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 6795 | 8659 | No |
| 7722 | Hamiltonian Scholarly ETF Rotation Model Mod-1079 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 6837 | 8696 | No |
| 7754 | Hamiltonian Scholarly ETF Rotation Model Mod-1559 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 6879 | 8733 | No |
| 7786 | Hamiltonian Scholarly ETF Rotation Model Mod-2039 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 6921 | 8770 | No |
| 7818 | Hamiltonian Scholarly ETF Rotation Model Mod-2519 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 6963 | 8807 | No |
| 7850 | Hamiltonian Scholarly ETF Rotation Model Mod-2999 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 7005 | 8844 | No |
| 7882 | Hamiltonian Scholarly ETF Rotation Model Mod-3479 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 7047 | 8881 | No |
| 7914 | Hamiltonian Scholarly ETF Rotation Model Mod-3959 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 7089 | 8918 | No |
| 9259 | Hamiltonian Scholarly ETF Rotation Model Sys-473 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 13784 | 12819 | No |
| 9446 | Hamiltonian Scholarly ETF Rotation Model Sys-953 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 13792 | 12831 | No |
| 9633 | Hamiltonian Scholarly ETF Rotation Model Sys-1433 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 13800 | 12843 | No |
| 9820 | Hamiltonian Scholarly ETF Rotation Model Sys-1913 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 13808 | 12855 | No |
| 9859 | Hamiltonian Scholarly ETF Rotation Model Mod-23 | Topological data analysis / Betti persistence / Stock pairs | 11447 | 12019 | No |
| 9975 | Hamiltonian Scholarly ETF Rotation Model Mod-311 | Delay differential equations / Controlled ODEs / Stock execution | 13223 | 13224 | No |
| 10014 | Hamiltonian Scholarly ETF Rotation Model Mod-407 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 10914 | 10882 | No |
| 10050 | Hamiltonian Scholarly ETF Rotation Model Mod-503 | Topological data analysis / Betti persistence / Stock pairs | 11474 | 12042 | No |
| 10166 | Hamiltonian Scholarly ETF Rotation Model Mod-791 | Delay differential equations / Controlled ODEs / Stock execution | 13235 | 13238 | No |
| 10205 | Hamiltonian Scholarly ETF Rotation Model Mod-887 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 10922 | 10901 | No |
| 10241 | Hamiltonian Scholarly ETF Rotation Model Mod-983 | Topological data analysis / Betti persistence / Stock pairs | 11501 | 12065 | No |
| 10357 | Hamiltonian Scholarly ETF Rotation Model Mod-1271 | Delay differential equations / Controlled ODEs / Stock execution | 13247 | 13252 | No |
| 10396 | Hamiltonian Scholarly ETF Rotation Model Mod-1367 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 10930 | 10920 | No |
| 10432 | Hamiltonian Scholarly ETF Rotation Model Mod-1463 | Topological data analysis / Betti persistence / Stock pairs | 11528 | 12088 | No |
| 10548 | Hamiltonian Scholarly ETF Rotation Model Mod-1751 | Delay differential equations / Controlled ODEs / Stock execution | 13259 | 13266 | No |
| 10587 | Hamiltonian Scholarly ETF Rotation Model Mod-1847 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 10938 | 10939 | No |
| 10623 | Hamiltonian Scholarly ETF Rotation Model Mod-1943 | Topological data analysis / Betti persistence / Stock pairs | 11555 | 12111 | No |
| 10739 | Hamiltonian Scholarly ETF Rotation Model Mod-2231 | Delay differential equations / Controlled ODEs / Stock execution | 13271 | 13280 | No |
| 10778 | Hamiltonian Scholarly ETF Rotation Model Mod-2327 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 10946 | 10958 | No |
| 10814 | Hamiltonian Scholarly ETF Rotation Model Mod-2423 | Topological data analysis / Betti persistence / Stock pairs | 11582 | 12134 | No |
| 10930 | Hamiltonian Scholarly ETF Rotation Model Mod-2711 | Delay differential equations / Controlled ODEs / Stock execution | 13283 | 13294 | No |
| 10969 | Hamiltonian Scholarly ETF Rotation Model Mod-2807 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 10954 | 10977 | No |
| 11005 | Hamiltonian Scholarly ETF Rotation Model Mod-2903 | Topological data analysis / Betti persistence / Stock pairs | 11609 | 12157 | No |
| 11121 | Hamiltonian Scholarly ETF Rotation Model Mod-3191 | Delay differential equations / Controlled ODEs / Stock execution | 13295 | 13308 | No |
| 11160 | Hamiltonian Scholarly ETF Rotation Model Mod-3287 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 10962 | 10996 | No |
| 11196 | Hamiltonian Scholarly ETF Rotation Model Mod-3383 | Topological data analysis / Betti persistence / Stock pairs | 11636 | 12180 | No |
| 11312 | Hamiltonian Scholarly ETF Rotation Model Mod-3671 | Delay differential equations / Controlled ODEs / Stock execution | 13307 | 13322 | No |
| 11351 | Hamiltonian Scholarly ETF Rotation Model Mod-3767 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 10970 | 11015 | No |
| 11387 | Hamiltonian Scholarly ETF Rotation Model Mod-3863 | Topological data analysis / Betti persistence / Stock pairs | 11663 | 12203 | No |
