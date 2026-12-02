---
name: graph-based-approach-to-cross-sectional-stock-ranking
title: Graph-based approach to cross-sectional stock ranking
description: >-
  Score stocks against one another and form a portfolio from the ranks. The graph-based
  version represents assets as a network of correlation or causality links and acts on
  its structure.
kind: concept
rank: 3791
family: Cross-sectional stock ranking
roles: [allocator]
inputs: [stock_universe, macro_releases, multi_asset_closes, ohlcv_daily, rates_curve, dividends]
timeframe: daily
asset_classes: [individual_stocks, stock_universe, index_etfs, bond_etfs, commodity_etfs]
project_fit: not_useful
implemented: "no"
strategy_ids: []
code: []
related: [RK7, RK214, RK291, RK89]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Graph-based approach to cross-sectional stock ranking

**Concept page** · shared by **11** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #3,791) ·
researched 2026-10-30

| | |
|---|---|
| Task | Cross-sectional stock ranking |
| Method | Graph / network models |
| Fit with this project | ⛔ not useful · out of scope or without evidence |
| Useful for volatility-ai | **Not useful.** Stock ranking needs a stock universe and a multi-name book; the project trades one ETF and holds no stock data. |
| Implemented in volatility-ai | Cross-sectional rankers are research code (`cross_section`, RK214). |
| Evidence | Unable to find more details (no study of this method on this task) |
| Related ledger entries | RK7, RK214, RK291, RK89 |

## What this page covers

The CSV rates every member *Low confidence — reconstructed from the
algorithm title; executable rules and source support are not
established.* The member names (for example "Graph Scholarly
Cross-Sectional Stock Ranker Ref-115") combine a method word,
"Scholarly", a task and a serial number, and the rows' references are
software libraries or papers the CSV's own review calls unrelated. There
is no specific algorithm behind each name to research, so this page
researches what the members share: the task, done with the method.

## In one paragraph

Score stocks against one another and form a portfolio from the ranks.
The graph-based version represents assets as a network of correlation or
causality links and acts on its structure. I found no study of this
method on this task.

## The CSV's description

Proposed graph-based approach to cross-sectional stock ranking: Score
stocks relative to one another using model features, then use the ranks
to form a portfolio; the target variable, universe, rebalance frequency,
and long/short rules need definition. This is a concept-level
interpretation of the title, not a complete trading specification: the
exact model inputs/target, calibration, entry/exit or rebalance rules,
and position sizing are not fully defined here.

## Evidence

* **Gu, Kelly & Xiu (2020), "Empirical Asset Pricing via Machine
  Learning," *Review of Financial Studies* 33(5), 2223–2274:** trees and
  neural networks forecast stock returns best, mostly from momentum,
  liquidity and volatility signals; a neural long-short decile spread
  had an out-of-sample Sharpe of 1.35. (Abstract.)
* **McLean & Pontiff (2016), "Does Academic Research Destroy Stock
  Return Predictability?" *Journal of Finance* 71(1):** anomaly
  portfolio returns are 26% lower out of sample and 58% lower after
  publication. (Abstract.)

## Against, and failure modes

* Anomaly returns shrink after publication (McLean & Pontiff); the
  long-only top-k form keeps only part of the long-short spread.
* Networks estimated from correlations are noisy and change with the
  window.

## Fit with volatility-ai

Needs a stock universe, point-in-time data and a multi-name book; the
engine trades one ETF and the warehouse holds no stock universe. The
researched form is RK214 (long-only top-k), which stays a reference.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Gu, S., Kelly, B., Xiu, D. (2020). *Review of Financial Studies*
  33(5), 2223–2274. Abstract.
* McLean, R. D., Pontiff, J. (2016). *Journal of Finance* 71(1).
  Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 3791 | Graph Scholarly Cross-Sectional Stock Ranker Ref-115 | Neural SDEs / Adversarial robustness / Stock options hedging | 9738 | 5617 | No |
| 3877 | Graph Scholarly Cross-Sectional Stock Ranker Ref-595 | Neural SDEs / Adversarial robustness / Stock options hedging | 9744 | 5628 | No |
| 7451 | Graph Scholarly Cross-Sectional Stock Ranker Ref-19 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 8237 | 3015 | No |
| 7485 | Graph Scholarly Cross-Sectional Stock Ranker Ref-499 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 8278 | 3132 | No |
| 7519 | Graph Scholarly Cross-Sectional Stock Ranker Ref-979 | Riemannian manifold / Geodesic gradient descent / Stock portfolio optimization | 8319 | 3249 | No |
| 8757 | Graph Scholarly Cross-Sectional Stock Ranker Ref-211 | Delay differential equations / Controlled ODEs / Stock execution | 3872 | 1022 | No |
| 8795 | Graph Scholarly Cross-Sectional Stock Ranker Ref-307 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 12526 | 12542 | No |
| 8834 | Graph Scholarly Cross-Sectional Stock Ranker Ref-403 | Topological data analysis / Betti persistence / Stock pairs | 2154 | 3111 | No |
| 8948 | Graph Scholarly Cross-Sectional Stock Ranker Ref-691 | Delay differential equations / Controlled ODEs / Stock execution | 3899 | 1057 | No |
| 8986 | Graph Scholarly Cross-Sectional Stock Ranker Ref-787 | Reinforcement learning / Actor-critic PPO / ETF arbitrage | 12537 | 12555 | No |
| 9025 | Graph Scholarly Cross-Sectional Stock Ranker Ref-883 | Topological data analysis / Betti persistence / Stock pairs | 2186 | 3228 | No |
