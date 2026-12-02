---
name: adversarially-robust-approach-to-etf-rotation
title: Adversarially robust approach to ETF rotation
description: >-
  Rank a defined ETF universe by momentum, trend or risk and rotate on a fixed schedule,
  with a defensive asset and a cost model. The adversarially robust version trains
  against worst-case perturbations of its inputs.
kind: concept
rank: 5071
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
# Adversarially robust approach to ETF rotation

**Concept page** · shared by **62** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #5,071) ·
researched 2026-10-30

| | |
|---|---|
| Task | ETF rotation |
| Method | Adversarial training |
| Fit with this project | ⛔ not useful · out of scope or without evidence |
| Useful for volatility-ai | **Not useful.** No published evidence of adversarial training improving ETF rotation over relative strength with an absolute filter (X3, RK3). |
| Implemented in volatility-ai | `tools/rotation.py` runs relative strength (X3), defensive rotation (X2), dual momentum (RK3) and HRP weights (A5); Faber's moving-average filter is built (`tactical_allocation`, C-E2, RK17). |
| Evidence | Unable to find more details (no study of this method on this task) |
| Related ledger entries | X3, X2, RK3, RK17, C-E2, A5 |

## What this page covers

The CSV rates every member *Low confidence — reconstructed from the
algorithm title; executable rules and source support are not
established.* The member names (for example "Adversarial Scholarly ETF
Rotation Model Eng-275") combine a method word, "Scholarly", a task and
a serial number, and the rows' references are software libraries or
papers the CSV's own review calls unrelated. There is no specific
algorithm behind each name to research, so this page researches what the
members share: the task, done with the method.

## In one paragraph

Rank a defined ETF universe by momentum, trend or risk and rotate on a
fixed schedule, with a defensive asset and a cost model. The
adversarially robust version trains against worst-case perturbations of
its inputs. I found no study of this method on this task.

## The CSV's description

Proposed adversarially robust approach to ETF rotation: Rank a defined
ETF universe using a specified momentum, trend, or risk signal and
rotate exposure on a fixed schedule, with a defined defensive allocation
and trading-cost model. This is a concept-level interpretation of the
title, not a complete trading specification: the exact model
inputs/target, calibration, entry/exit or rebalance rules, and position
sizing are not fully defined here.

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
* Adversarial robustness defends against manipulated inputs; market data
  are noisy, not adversarial.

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
| 5071 | Adversarial Scholarly ETF Rotation Model Eng-275 | Neural SDEs / Adversarial robustness / Stock options hedging | 10477 | 8939 | No |
| 5157 | Adversarial Scholarly ETF Rotation Model Eng-755 | Neural SDEs / Adversarial robustness / Stock options hedging | 10484 | 8974 | No |
| 5243 | Adversarial Scholarly ETF Rotation Model Eng-1235 | Neural SDEs / Adversarial robustness / Stock options hedging | 10491 | 9009 | No |
| 5329 | Adversarial Scholarly ETF Rotation Model Eng-1715 | Neural SDEs / Adversarial robustness / Stock options hedging | 10498 | 9044 | No |
| 5415 | Adversarial Scholarly ETF Rotation Model Eng-2195 | Neural SDEs / Adversarial robustness / Stock options hedging | 10505 | 9079 | No |
| 5501 | Adversarial Scholarly ETF Rotation Model Eng-2675 | Neural SDEs / Adversarial robustness / Stock options hedging | 10512 | 9114 | No |
| 5587 | Adversarial Scholarly ETF Rotation Model Eng-3155 | Neural SDEs / Adversarial robustness / Stock options hedging | 10519 | 9149 | No |
| 5673 | Adversarial Scholarly ETF Rotation Model Eng-3635 | Neural SDEs / Adversarial robustness / Stock options hedging | 10526 | 9184 | No |
| 5759 | Adversarial Scholarly ETF Rotation Model Eng-4115 | Neural SDEs / Adversarial robustness / Stock options hedging | 10533 | 9219 | No |
| 5845 | Adversarial Scholarly ETF Rotation Model Eng-4595 | Neural SDEs / Adversarial robustness / Stock options hedging | 10540 | 9254 | No |
| 5931 | Adversarial Scholarly ETF Rotation Model Eng-5075 | Neural SDEs / Adversarial robustness / Stock options hedging | 10547 | 9289 | No |
| 6017 | Adversarial Scholarly ETF Rotation Model Eng-5555 | Neural SDEs / Adversarial robustness / Stock options hedging | 10554 | 9324 | No |
| 7929 | Adversarial Scholarly ETF Rotation Model Eng-179 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 7108 | 8933 | No |
| 7963 | Adversarial Scholarly ETF Rotation Model Eng-659 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 7150 | 8968 | No |
| 7997 | Adversarial Scholarly ETF Rotation Model Eng-1139 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 7192 | 9003 | No |
| 8031 | Adversarial Scholarly ETF Rotation Model Eng-1619 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 7234 | 9038 | No |
| 8065 | Adversarial Scholarly ETF Rotation Model Eng-2099 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 7276 | 9073 | No |
| 8099 | Adversarial Scholarly ETF Rotation Model Eng-2579 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 7318 | 9108 | No |
| 8133 | Adversarial Scholarly ETF Rotation Model Eng-3059 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 7360 | 9143 | No |
| 8167 | Adversarial Scholarly ETF Rotation Model Eng-3539 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 7402 | 9178 | No |
| 8201 | Adversarial Scholarly ETF Rotation Model Eng-4019 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 7444 | 9213 | No |
| 8235 | Adversarial Scholarly ETF Rotation Model Eng-4499 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 7486 | 9248 | No |
| 8269 | Adversarial Scholarly ETF Rotation Model Eng-4979 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 7528 | 9283 | No |
| 8303 | Adversarial Scholarly ETF Rotation Model Eng-5459 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 7570 | 9318 | No |
| 8337 | Adversarial Scholarly ETF Rotation Model Eng-5939 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 7612 | 9353 | No |
| 11476 | Adversarial Scholarly ETF Rotation Model Eng-83 | Topological data analysis / Betti persistence / Stock pairs | 11677 | 12214 | No |
| 11589 | Adversarial Scholarly ETF Rotation Model Eng-371 | Delay differential equations / Controlled ODEs / Stock execution | 13324 | 13342 | No |
| 11627 | Adversarial Scholarly ETF Rotation Model Eng-467 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 10982 | 11043 | No |
| 11667 | Adversarial Scholarly ETF Rotation Model Eng-563 | Topological data analysis / Betti persistence / Stock pairs | 11702 | 12237 | No |
| 11780 | Adversarial Scholarly ETF Rotation Model Eng-851 | Delay differential equations / Controlled ODEs / Stock execution | 13336 | 13356 | No |
| 11818 | Adversarial Scholarly ETF Rotation Model Eng-947 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 10991 | 11062 | No |
| 11858 | Adversarial Scholarly ETF Rotation Model Eng-1043 | Topological data analysis / Betti persistence / Stock pairs | 11727 | 12260 | No |
| 11971 | Adversarial Scholarly ETF Rotation Model Eng-1331 | Delay differential equations / Controlled ODEs / Stock execution | 13348 | 13370 | No |
| 12009 | Adversarial Scholarly ETF Rotation Model Eng-1427 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 11000 | 11081 | No |
| 12049 | Adversarial Scholarly ETF Rotation Model Eng-1523 | Topological data analysis / Betti persistence / Stock pairs | 11752 | 12283 | No |
| 12162 | Adversarial Scholarly ETF Rotation Model Eng-1811 | Delay differential equations / Controlled ODEs / Stock execution | 13360 | 13384 | No |
| 12200 | Adversarial Scholarly ETF Rotation Model Eng-1907 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 11009 | 11100 | No |
| 12240 | Adversarial Scholarly ETF Rotation Model Eng-2003 | Topological data analysis / Betti persistence / Stock pairs | 11777 | 12306 | No |
| 12353 | Adversarial Scholarly ETF Rotation Model Eng-2291 | Delay differential equations / Controlled ODEs / Stock execution | 13372 | 13398 | No |
| 12391 | Adversarial Scholarly ETF Rotation Model Eng-2387 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 11018 | 11119 | No |
| 12431 | Adversarial Scholarly ETF Rotation Model Eng-2483 | Topological data analysis / Betti persistence / Stock pairs | 11802 | 12329 | No |
| 12544 | Adversarial Scholarly ETF Rotation Model Eng-2771 | Delay differential equations / Controlled ODEs / Stock execution | 13384 | 13412 | No |
| 12582 | Adversarial Scholarly ETF Rotation Model Eng-2867 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 11027 | 11138 | No |
| 12622 | Adversarial Scholarly ETF Rotation Model Eng-2963 | Topological data analysis / Betti persistence / Stock pairs | 11827 | 12352 | No |
| 12735 | Adversarial Scholarly ETF Rotation Model Eng-3251 | Delay differential equations / Controlled ODEs / Stock execution | 13396 | 13426 | No |
| 12773 | Adversarial Scholarly ETF Rotation Model Eng-3347 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 11036 | 11157 | No |
| 12813 | Adversarial Scholarly ETF Rotation Model Eng-3443 | Topological data analysis / Betti persistence / Stock pairs | 11852 | 12375 | No |
| 12926 | Adversarial Scholarly ETF Rotation Model Eng-3731 | Delay differential equations / Controlled ODEs / Stock execution | 13408 | 13440 | No |
| 12964 | Adversarial Scholarly ETF Rotation Model Eng-3827 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 11045 | 11176 | No |
| 13004 | Adversarial Scholarly ETF Rotation Model Eng-3923 | Topological data analysis / Betti persistence / Stock pairs | 11877 | 12398 | No |
| 13117 | Adversarial Scholarly ETF Rotation Model Eng-4211 | Delay differential equations / Controlled ODEs / Stock execution | 13420 | 13454 | No |
| 13155 | Adversarial Scholarly ETF Rotation Model Eng-4307 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 11054 | 11195 | No |
| 13195 | Adversarial Scholarly ETF Rotation Model Eng-4403 | Topological data analysis / Betti persistence / Stock pairs | 11902 | 12421 | No |
| 13308 | Adversarial Scholarly ETF Rotation Model Eng-4691 | Delay differential equations / Controlled ODEs / Stock execution | 13432 | 13468 | No |
| 13346 | Adversarial Scholarly ETF Rotation Model Eng-4787 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 11063 | 11214 | No |
| 13386 | Adversarial Scholarly ETF Rotation Model Eng-4883 | Topological data analysis / Betti persistence / Stock pairs | 11927 | 12444 | No |
| 13499 | Adversarial Scholarly ETF Rotation Model Eng-5171 | Delay differential equations / Controlled ODEs / Stock execution | 13444 | 13482 | No |
| 13537 | Adversarial Scholarly ETF Rotation Model Eng-5267 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 11072 | 11233 | No |
| 13577 | Adversarial Scholarly ETF Rotation Model Eng-5363 | Topological data analysis / Betti persistence / Stock pairs | 11952 | 12467 | No |
| 13690 | Adversarial Scholarly ETF Rotation Model Eng-5651 | Delay differential equations / Controlled ODEs / Stock execution | 13456 | 13496 | No |
| 13728 | Adversarial Scholarly ETF Rotation Model Eng-5747 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 11081 | 11252 | No |
| 13768 | Adversarial Scholarly ETF Rotation Model Eng-5843 | Topological data analysis / Betti persistence / Stock pairs | 11977 | 12490 | No |
