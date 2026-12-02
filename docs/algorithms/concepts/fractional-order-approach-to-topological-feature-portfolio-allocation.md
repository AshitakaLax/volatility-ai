---
name: fractional-order-approach-to-topological-feature-portfolio-allocation
title: Fractional-order approach to topological-feature portfolio allocation
description: >-
  Derive persistent-homology or Betti-number features from asset relationships and test
  whether they improve allocation beyond simpler baselines. The fractional-order version
  models long memory with fractional differencing or fractional-order dynamics.
kind: concept
rank: 4006
family: Topological-feature portfolio allocation
roles: [allocator]
inputs: [trained_model, stock_universe, ohlcv_daily, order_book_l2]
timeframe: daily
asset_classes: [individual_stocks, stock_universe, index_etfs]
project_fit: not_useful
implemented: "no"
strategy_ids: []
code: []
related: [RK262, RK265, RK269]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Fractional-order approach to topological-feature portfolio allocation

**Concept page** · shared by **63** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #4,006) ·
researched 2026-10-30

| | |
|---|---|
| Task | Topological-feature portfolio allocation |
| Method | Fractional-order models (long memory, fractional calculus) |
| Fit with this project | ⛔ not useful · out of scope or without evidence |
| Useful for volatility-ai | **Not useful.** The task is defined by topological features, which have no out-of-sample evidence (RK262); the method word does not change that. |
| Implemented in volatility-ai | Persistence diagrams and landscapes are research code (`topology`). |
| Evidence | Unable to find more details (no study of this method on this task) |
| Related ledger entries | RK262, RK265, RK269 |

## What this page covers

The CSV rates every member *Low confidence — reconstructed from the
algorithm title; executable rules and source support are not
established.* The member names (for example "Fractional Scholarly
Topological Betti Allocator Sys-302") combine a method word,
"Scholarly", a task and a serial number, and the rows' references are
software libraries or papers the CSV's own review calls unrelated. There
is no specific algorithm behind each name to research, so this page
researches what the members share: the task, done with the method.

## In one paragraph

Derive persistent-homology or Betti-number features from asset
relationships and test whether they improve allocation beyond simpler
baselines. The fractional-order version models long memory with
fractional differencing or fractional-order dynamics. I found no study
of this method on this task.

## The CSV's description

Proposed fractional-order approach to topological-feature portfolio
allocation: Derive persistent-homology or Betti-number features from
market/asset relationships and test whether they improve allocation or
risk control beyond simpler baselines. This is a concept-level
interpretation of the title, not a complete trading specification: the
exact model inputs/target, calibration, entry/exit or rebalance rules,
and position sizing are not fully defined here.

## Evidence

* **Gidea & Katz (2018), "Topological data analysis of financial time
  series: Landscapes of crashes," *Physica A* 491, 820–834:**
  persistence landscapes of index returns rose before the 2000 and 2008
  crashes, shown in sample (see RK262). (Abstract.)

## Against, and failure modes

* The best-known topological crash signal is in sample, and the ledger's
  TDA entries found no out-of-sample evidence.
* Long memory in returns is weak once short-range dependence is allowed
  for (Lo 1991); in volatility, the simpler HAR model reproduces it
  (Corsi 2009).

## Fit with volatility-ai

The ledger's topological entries are ⛔ for want of evidence (RK262,
RK265, RK269), and the book has one asset to allocate.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Gidea, M., Katz, Y. (2018). *Physica A* 491, 820–834. Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 4006 | Fractional Scholarly Topological Betti Allocator Sys-302 | Robust optimization / Distributionally robust CVaR / Index tracking | 4722 | 3316 | No |
| 4092 | Fractional Scholarly Topological Betti Allocator Sys-782 | Robust optimization / Distributionally robust CVaR / Index tracking | 4753 | 3411 | No |
| 4178 | Fractional Scholarly Topological Betti Allocator Sys-1262 | Robust optimization / Distributionally robust CVaR / Index tracking | 4784 | 3506 | No |
| 4264 | Fractional Scholarly Topological Betti Allocator Sys-1742 | Robust optimization / Distributionally robust CVaR / Index tracking | 4815 | 3601 | No |
| 4356 | Fractional Scholarly Topological Betti Allocator Mod-242 | Robust optimization / Distributionally robust CVaR / Index tracking | 4844 | 3699 | No |
| 4441 | Fractional Scholarly Topological Betti Allocator Mod-722 | Robust optimization / Distributionally robust CVaR / Index tracking | 4871 | 3794 | No |
| 4526 | Fractional Scholarly Topological Betti Allocator Mod-1202 | Robust optimization / Distributionally robust CVaR / Index tracking | 4898 | 3889 | No |
| 4611 | Fractional Scholarly Topological Betti Allocator Mod-1682 | Robust optimization / Distributionally robust CVaR / Index tracking | 4925 | 3984 | No |
| 4696 | Fractional Scholarly Topological Betti Allocator Mod-2162 | Robust optimization / Distributionally robust CVaR / Index tracking | 4952 | 4079 | No |
| 4781 | Fractional Scholarly Topological Betti Allocator Mod-2642 | Robust optimization / Distributionally robust CVaR / Index tracking | 4979 | 4174 | No |
| 4866 | Fractional Scholarly Topological Betti Allocator Mod-3122 | Robust optimization / Distributionally robust CVaR / Index tracking | 5006 | 4269 | No |
| 4951 | Fractional Scholarly Topological Betti Allocator Mod-3602 | Robust optimization / Distributionally robust CVaR / Index tracking | 5033 | 4364 | No |
| 6284 | Fractional Scholarly Topological Betti Allocator Sys-14 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5399 | 8468 | No |
| 6325 | Fractional Scholarly Topological Betti Allocator Sys-494 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5407 | 8503 | No |
| 6366 | Fractional Scholarly Topological Betti Allocator Sys-974 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5415 | 8538 | No |
| 6407 | Fractional Scholarly Topological Betti Allocator Sys-1454 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5423 | 8573 | No |
| 6448 | Fractional Scholarly Topological Betti Allocator Sys-1934 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5431 | 8608 | No |
| 6495 | Fractional Scholarly Topological Betti Allocator Mod-434 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5440 | 8645 | No |
| 6540 | Fractional Scholarly Topological Betti Allocator Mod-914 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5448 | 8682 | No |
| 6585 | Fractional Scholarly Topological Betti Allocator Mod-1394 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5456 | 8719 | No |
| 6630 | Fractional Scholarly Topological Betti Allocator Mod-1874 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5464 | 8756 | No |
| 6675 | Fractional Scholarly Topological Betti Allocator Mod-2354 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5472 | 8793 | No |
| 6720 | Fractional Scholarly Topological Betti Allocator Mod-2834 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5480 | 8830 | No |
| 6765 | Fractional Scholarly Topological Betti Allocator Mod-3314 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5488 | 8867 | No |
| 6810 | Fractional Scholarly Topological Betti Allocator Mod-3794 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5496 | 8904 | No |
| 9116 | Fractional Scholarly Topological Betti Allocator Sys-110 | Neural operators / Deep operator networks / ETF rotation | 9327 | 7641 | No |
| 9152 | Fractional Scholarly Topological Betti Allocator Sys-206 | Quantum machine learning / Variational circuits / Index prediction | 13996 | 14001 | No |
| 9229 | Fractional Scholarly Topological Betti Allocator Sys-398 | Attention networks / Transformer encoders / Stock alpha generation | 12840 | 11941 | No |
| 9303 | Fractional Scholarly Topological Betti Allocator Sys-590 | Neural operators / Deep operator networks / ETF rotation | 9343 | 7663 | No |
| 9339 | Fractional Scholarly Topological Betti Allocator Sys-686 | Quantum machine learning / Variational circuits / Index prediction | 14005 | 14009 | No |
| 9416 | Fractional Scholarly Topological Betti Allocator Sys-878 | Attention networks / Transformer encoders / Stock alpha generation | 12850 | 11964 | No |
| 9490 | Fractional Scholarly Topological Betti Allocator Sys-1070 | Neural operators / Deep operator networks / ETF rotation | 9359 | 7685 | No |
| 9526 | Fractional Scholarly Topological Betti Allocator Sys-1166 | Quantum machine learning / Variational circuits / Index prediction | 14014 | 14017 | No |
| 9603 | Fractional Scholarly Topological Betti Allocator Sys-1358 | Attention networks / Transformer encoders / Stock alpha generation | 12860 | 11987 | No |
| 9677 | Fractional Scholarly Topological Betti Allocator Sys-1550 | Neural operators / Deep operator networks / ETF rotation | 9375 | 7707 | No |
| 9713 | Fractional Scholarly Topological Betti Allocator Sys-1646 | Quantum machine learning / Variational circuits / Index prediction | 14023 | 14025 | No |
| 9790 | Fractional Scholarly Topological Betti Allocator Sys-1838 | Attention networks / Transformer encoders / Stock alpha generation | 12870 | 12010 | No |
| 9871 | Fractional Scholarly Topological Betti Allocator Mod-50 | Neural operators / Deep operator networks / ETF rotation | 9390 | 7730 | No |
| 9907 | Fractional Scholarly Topological Betti Allocator Mod-146 | Quantum machine learning / Variational circuits / Index prediction | 14032 | 14033 | No |
| 9989 | Fractional Scholarly Topological Betti Allocator Mod-338 | Attention networks / Transformer encoders / Stock alpha generation | 12883 | 12034 | No |
| 10062 | Fractional Scholarly Topological Betti Allocator Mod-530 | Neural operators / Deep operator networks / ETF rotation | 9407 | 7760 | No |
| 10098 | Fractional Scholarly Topological Betti Allocator Mod-626 | Quantum machine learning / Variational circuits / Index prediction | 14040 | 14041 | No |
| 10180 | Fractional Scholarly Topological Betti Allocator Mod-818 | Attention networks / Transformer encoders / Stock alpha generation | 12895 | 12057 | No |
| 10253 | Fractional Scholarly Topological Betti Allocator Mod-1010 | Neural operators / Deep operator networks / ETF rotation | 9424 | 7790 | No |
| 10289 | Fractional Scholarly Topological Betti Allocator Mod-1106 | Quantum machine learning / Variational circuits / Index prediction | 14048 | 14049 | No |
| 10371 | Fractional Scholarly Topological Betti Allocator Mod-1298 | Attention networks / Transformer encoders / Stock alpha generation | 12907 | 12080 | No |
| 10444 | Fractional Scholarly Topological Betti Allocator Mod-1490 | Neural operators / Deep operator networks / ETF rotation | 9441 | 7820 | No |
| 10480 | Fractional Scholarly Topological Betti Allocator Mod-1586 | Quantum machine learning / Variational circuits / Index prediction | 14056 | 14057 | No |
| 10562 | Fractional Scholarly Topological Betti Allocator Mod-1778 | Attention networks / Transformer encoders / Stock alpha generation | 12919 | 12103 | No |
| 10635 | Fractional Scholarly Topological Betti Allocator Mod-1970 | Neural operators / Deep operator networks / ETF rotation | 9458 | 7850 | No |
| 10671 | Fractional Scholarly Topological Betti Allocator Mod-2066 | Quantum machine learning / Variational circuits / Index prediction | 14064 | 14065 | No |
| 10753 | Fractional Scholarly Topological Betti Allocator Mod-2258 | Attention networks / Transformer encoders / Stock alpha generation | 12931 | 12126 | No |
| 10826 | Fractional Scholarly Topological Betti Allocator Mod-2450 | Neural operators / Deep operator networks / ETF rotation | 9475 | 7880 | No |
| 10862 | Fractional Scholarly Topological Betti Allocator Mod-2546 | Quantum machine learning / Variational circuits / Index prediction | 14072 | 14073 | No |
| 10944 | Fractional Scholarly Topological Betti Allocator Mod-2738 | Attention networks / Transformer encoders / Stock alpha generation | 12943 | 12149 | No |
| 11017 | Fractional Scholarly Topological Betti Allocator Mod-2930 | Neural operators / Deep operator networks / ETF rotation | 9492 | 7910 | No |
| 11053 | Fractional Scholarly Topological Betti Allocator Mod-3026 | Quantum machine learning / Variational circuits / Index prediction | 14080 | 14081 | No |
| 11135 | Fractional Scholarly Topological Betti Allocator Mod-3218 | Attention networks / Transformer encoders / Stock alpha generation | 12955 | 12172 | No |
| 11208 | Fractional Scholarly Topological Betti Allocator Mod-3410 | Neural operators / Deep operator networks / ETF rotation | 9509 | 7940 | No |
| 11244 | Fractional Scholarly Topological Betti Allocator Mod-3506 | Quantum machine learning / Variational circuits / Index prediction | 14088 | 14089 | No |
| 11326 | Fractional Scholarly Topological Betti Allocator Mod-3698 | Attention networks / Transformer encoders / Stock alpha generation | 12967 | 12195 | No |
| 11399 | Fractional Scholarly Topological Betti Allocator Mod-3890 | Neural operators / Deep operator networks / ETF rotation | 9526 | 7970 | No |
| 11435 | Fractional Scholarly Topological Betti Allocator Mod-3986 | Quantum machine learning / Variational circuits / Index prediction | 14096 | 14097 | No |
