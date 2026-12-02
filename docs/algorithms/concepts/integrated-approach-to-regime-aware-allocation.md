---
name: integrated-approach-to-regime-aware-allocation
title: Integrated approach to regime-aware allocation
description: >-
  Infer the market's state from prices, volatility or macro data and vary exposure by
  regime. The integrated version chains several models or data sources into one
  pipeline; the title does not say which.
kind: concept
rank: 1770
family: Regime-aware allocation
roles: [regime_filter, allocator]
inputs: [ohlcv_daily, macro_releases, multi_asset_closes]
timeframe: daily
asset_classes: [index_etfs, individual_stocks, bond_etfs, commodity_etfs]
project_fit: reference_only
implemented: "no"
strategy_ids: []
code: []
related: [V17, N5, N6, C-R3, RK102, RK104]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Integrated approach to regime-aware allocation

**Concept page** · shared by **139** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #1,770) ·
researched 2026-10-30

| | |
|---|---|
| Task | Regime-aware allocation |
| Method | Integrated (combined) models |
| Fit with this project | ⏳ reference only · background, nothing to build now |
| Useful for volatility-ai | **Reference only.** An integrated model could feed a regime input, but no study shows it beating a simple volatility regime; background beside V17/N5. |
| Implemented in volatility-ai | The NATR regime exit (V17, causal N5) runs through the Ultimate family's `lots_to_liquidate` and `allow_signal_exit`; HMM and Gaussian-mixture regimes are research code (C-R3). |
| Evidence | Unable to find more details (no study of this method on this task) |
| Related ledger entries | V17, N5, N6, C-R3, RK102, RK104 |

## What this page covers

The CSV rates every member *Low confidence — reconstructed from the
algorithm title; executable rules and source support are not
established.* The member names (for example "Holistic Scholarly Regime
Switching Allocator Ref-440") combine a method word, "Scholarly", a task
and a serial number, and the rows' references are software libraries or
papers the CSV's own review calls unrelated. There is no specific
algorithm behind each name to research, so this page researches what the
members share: the task, done with the method.

## In one paragraph

Infer the market's state from prices, volatility or macro data and vary
exposure by regime. The integrated version chains several models or data
sources into one pipeline; the title does not say which. I found no
study of this method on this task.

## The CSV's description

Proposed integrated approach to regime-aware allocation: Infer changing
market states from available price, volatility, or macroeconomic signals
and vary portfolio exposure by estimated regime; regime labels and
transition rules require specification. This is a concept-level
interpretation of the title, not a complete trading specification: the
exact model inputs/target, calibration, entry/exit or rebalance rules,
and position sizing are not fully defined here.

## Evidence

* **Nystrup, Hansson, Madsen & Lindström (2016), *Journal of Portfolio
  Management* 42(1), 103–109:** regime-based allocation can beat static
  weights; later work reports reduced drawdowns. (Abstract.)
* **Kritzman, Page & Turkington (2012), *Financial Analysts Journal*
  68(3):** Markov-switching regimes forecast out of sample and used to
  tilt a stock/bond/cash mix beat static allocation (see RK102).
  (Abstract.)
* **This repository (V17):** NATR(10) below its 100-day median,
  liquidating on the flip, gave 38.64% CAGR at 26.68% maximum drawdown
  against TQQQ's 39.15% at 81.68%, measured with a one-day lookahead;
  the causal version (N5) is the open measurement.

## Against, and failure modes

* Regime labels are clear only after the fact; a causal signal lags, and
  whipsaws cost.
* An unspecified combination cannot be tested as stated; each part would
  need its own evidence.

## Fit with volatility-ai

The project's central line of work (V17, N5, N6, C-R3). A new regime
model earns a place only by beating the NATR regime on causal signals
(N5).

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Nystrup, P., et al. (2016). *Journal of Portfolio Management* 42(1),
  103–109. Abstract.
* Kritzman, M., Page, S., Turkington, D. (2012). "Regime Shifts:
  Implications for Dynamic Strategies." *Financial Analysts Journal*
  68(3). Abstract.
* This repository: `plan.md`, ledger V17, N5.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 1770 | Holistic Scholarly Regime Switching Allocator Ref-440 | Fractional order / Multi-scale ETF momentum | 5846 | 2169 | No |
| 1825 | Holistic Scholarly Regime Switching Allocator Ref-920 | Fractional order / Multi-scale ETF momentum | 5871 | 2194 | No |
| 1867 | Holistic Scholarly Regime Switching Allocator Sys-280 | Fractional order / Multi-scale ETF momentum | 4721 | 496 | No |
| 1916 | Holistic Scholarly Regime Switching Allocator Sys-760 | Fractional order / Multi-scale ETF momentum | 4752 | 515 | No |
| 1965 | Holistic Scholarly Regime Switching Allocator Sys-1240 | Fractional order / Multi-scale ETF momentum | 4783 | 534 | No |
| 2014 | Holistic Scholarly Regime Switching Allocator Sys-1720 | Fractional order / Multi-scale ETF momentum | 4814 | 553 | No |
| 2044 | Holistic Scholarly Regime Switching Allocator Mod-40 | Fractional order / Multi-scale ETF momentum | 4833 | 565 | No |
| 2097 | Holistic Scholarly Regime Switching Allocator Mod-520 | Fractional order / Multi-scale ETF momentum | 4860 | 584 | No |
| 2150 | Holistic Scholarly Regime Switching Allocator Mod-1000 | Fractional order / Multi-scale ETF momentum | 4887 | 603 | No |
| 2203 | Holistic Scholarly Regime Switching Allocator Mod-1480 | Fractional order / Multi-scale ETF momentum | 4914 | 622 | No |
| 2256 | Holistic Scholarly Regime Switching Allocator Mod-1960 | Fractional order / Multi-scale ETF momentum | 4941 | 641 | No |
| 2309 | Holistic Scholarly Regime Switching Allocator Mod-2440 | Fractional order / Multi-scale ETF momentum | 4968 | 660 | No |
| 2362 | Holistic Scholarly Regime Switching Allocator Mod-2920 | Fractional order / Multi-scale ETF momentum | 4995 | 679 | No |
| 2415 | Holistic Scholarly Regime Switching Allocator Mod-3400 | Fractional order / Multi-scale ETF momentum | 5022 | 698 | No |
| 2468 | Holistic Scholarly Regime Switching Allocator Mod-3880 | Fractional order / Multi-scale ETF momentum | 5049 | 717 | No |
| 2510 | Holistic Scholarly Regime Switching Allocator Eng-280 | Fractional order / Multi-scale ETF momentum | 5072 | 731 | No |
| 2565 | Holistic Scholarly Regime Switching Allocator Eng-760 | Fractional order / Multi-scale ETF momentum | 5097 | 750 | No |
| 2620 | Holistic Scholarly Regime Switching Allocator Eng-1240 | Fractional order / Multi-scale ETF momentum | 5122 | 769 | No |
| 2675 | Holistic Scholarly Regime Switching Allocator Eng-1720 | Fractional order / Multi-scale ETF momentum | 5147 | 788 | No |
| 2730 | Holistic Scholarly Regime Switching Allocator Eng-2200 | Fractional order / Multi-scale ETF momentum | 5172 | 807 | No |
| 2785 | Holistic Scholarly Regime Switching Allocator Eng-2680 | Fractional order / Multi-scale ETF momentum | 5197 | 826 | No |
| 2840 | Holistic Scholarly Regime Switching Allocator Eng-3160 | Fractional order / Multi-scale ETF momentum | 5222 | 845 | No |
| 2895 | Holistic Scholarly Regime Switching Allocator Eng-3640 | Fractional order / Multi-scale ETF momentum | 5247 | 864 | No |
| 2950 | Holistic Scholarly Regime Switching Allocator Eng-4120 | Fractional order / Multi-scale ETF momentum | 5272 | 883 | No |
| 3005 | Holistic Scholarly Regime Switching Allocator Eng-4600 | Fractional order / Multi-scale ETF momentum | 5297 | 902 | No |
| 3060 | Holistic Scholarly Regime Switching Allocator Eng-5080 | Fractional order / Multi-scale ETF momentum | 5322 | 921 | No |
| 3115 | Holistic Scholarly Regime Switching Allocator Eng-5560 | Fractional order / Multi-scale ETF momentum | 5347 | 940 | No |
| 8514 | Holistic Scholarly Regime Switching Allocator Alpha-96 | Koopman operator / Model predictive control / ETF rebalancing | 5808 | 2920 | No |
| 8554 | Holistic Scholarly Regime Switching Allocator Alpha-196 | Koopman operator / Model predictive control / ETF rebalancing | 5811 | 2941 | No |
| 8594 | Holistic Scholarly Regime Switching Allocator Alpha-296 | Koopman operator / Model predictive control / ETF rebalancing | 13606 | 13704 | No |
| 8634 | Holistic Scholarly Regime Switching Allocator Alpha-396 | Koopman operator / Model predictive control / ETF rebalancing | 5821 | 2988 | No |
| 8674 | Holistic Scholarly Regime Switching Allocator Alpha-496 | Koopman operator / Model predictive control / ETF rebalancing | 5824 | 3009 | No |
| 8699 | Holistic Scholarly Regime Switching Allocator Ref-56 | Koopman operator / Model predictive control / ETF rebalancing | 13611 | 13712 | No |
| 8736 | Holistic Scholarly Regime Switching Allocator Ref-152 | Persistence landscapes / Topological contours / Equity index | 4655 | 3047 | No |
| 8774 | Holistic Scholarly Regime Switching Allocator Ref-248 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 12525 | 11885 | No |
| 8811 | Holistic Scholarly Regime Switching Allocator Ref-344 | Operator theory / Koopman spectral expansion / ETF allocation | 9301 | 3096 | No |
| 8890 | Holistic Scholarly Regime Switching Allocator Ref-536 | Koopman operator / Model predictive control / ETF rebalancing | 13619 | 13723 | No |
| 8927 | Holistic Scholarly Regime Switching Allocator Ref-632 | Persistence landscapes / Topological contours / Equity index | 4682 | 3164 | No |
| 8965 | Holistic Scholarly Regime Switching Allocator Ref-728 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 12536 | 11908 | No |
| 9002 | Holistic Scholarly Regime Switching Allocator Ref-824 | Operator theory / Koopman spectral expansion / ETF allocation | 9317 | 3213 | No |
| 9107 | Holistic Scholarly Regime Switching Allocator Sys-88 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1124 | 3272 | No |
| 9144 | Holistic Scholarly Regime Switching Allocator Sys-184 | Operator theory / Koopman spectral expansion / ETF allocation | 10070 | 1089 | No |
| 9220 | Holistic Scholarly Regime Switching Allocator Sys-376 | Koopman operator / Model predictive control / ETF rebalancing | 5891 | 3330 | No |
| 9258 | Holistic Scholarly Regime Switching Allocator Sys-472 | Persistence landscapes / Topological contours / Equity index | 8360 | 11349 | No |
| 9294 | Holistic Scholarly Regime Switching Allocator Sys-568 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1154 | 3367 | No |
| 9331 | Holistic Scholarly Regime Switching Allocator Sys-664 | Operator theory / Koopman spectral expansion / ETF allocation | 10081 | 1113 | No |
| 9407 | Holistic Scholarly Regime Switching Allocator Sys-856 | Koopman operator / Model predictive control / ETF rebalancing | 5911 | 3425 | No |
| 9445 | Holistic Scholarly Regime Switching Allocator Sys-952 | Persistence landscapes / Topological contours / Equity index | 8400 | 11359 | No |
| 9481 | Holistic Scholarly Regime Switching Allocator Sys-1048 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1184 | 3462 | No |
| 9518 | Holistic Scholarly Regime Switching Allocator Sys-1144 | Operator theory / Koopman spectral expansion / ETF allocation | 10092 | 1137 | No |
| 9594 | Holistic Scholarly Regime Switching Allocator Sys-1336 | Koopman operator / Model predictive control / ETF rebalancing | 5931 | 3520 | No |
| 9632 | Holistic Scholarly Regime Switching Allocator Sys-1432 | Persistence landscapes / Topological contours / Equity index | 8440 | 11369 | No |
| 9668 | Holistic Scholarly Regime Switching Allocator Sys-1528 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1214 | 3557 | No |
| 9705 | Holistic Scholarly Regime Switching Allocator Sys-1624 | Operator theory / Koopman spectral expansion / ETF allocation | 10103 | 1161 | No |
| 9781 | Holistic Scholarly Regime Switching Allocator Sys-1816 | Koopman operator / Model predictive control / ETF rebalancing | 5951 | 3615 | No |
| 9819 | Holistic Scholarly Regime Switching Allocator Sys-1912 | Persistence landscapes / Topological contours / Equity index | 8480 | 11379 | No |
| 9904 | Holistic Scholarly Regime Switching Allocator Mod-136 | Koopman operator / Model predictive control / ETF rebalancing | 5967 | 3676 | No |
| 9946 | Holistic Scholarly Regime Switching Allocator Mod-232 | Persistence landscapes / Topological contours / Equity index | 8505 | 11387 | No |
| 9984 | Holistic Scholarly Regime Switching Allocator Mod-328 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1262 | 3718 | No |
| 10022 | Holistic Scholarly Regime Switching Allocator Mod-424 | Operator theory / Koopman spectral expansion / ETF allocation | 10123 | 1200 | No |
| 10095 | Holistic Scholarly Regime Switching Allocator Mod-616 | Koopman operator / Model predictive control / ETF rebalancing | 5991 | 3771 | No |
| 10137 | Holistic Scholarly Regime Switching Allocator Mod-712 | Persistence landscapes / Topological contours / Equity index | 8543 | 11401 | No |
| 10175 | Holistic Scholarly Regime Switching Allocator Mod-808 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1293 | 3813 | No |
| 10213 | Holistic Scholarly Regime Switching Allocator Mod-904 | Operator theory / Koopman spectral expansion / ETF allocation | 10135 | 1224 | No |
| 10286 | Holistic Scholarly Regime Switching Allocator Mod-1096 | Koopman operator / Model predictive control / ETF rebalancing | 6015 | 3866 | No |
| 10328 | Holistic Scholarly Regime Switching Allocator Mod-1192 | Persistence landscapes / Topological contours / Equity index | 8581 | 11415 | No |
| 10366 | Holistic Scholarly Regime Switching Allocator Mod-1288 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1324 | 3908 | No |
| 10404 | Holistic Scholarly Regime Switching Allocator Mod-1384 | Operator theory / Koopman spectral expansion / ETF allocation | 10147 | 1248 | No |
| 10477 | Holistic Scholarly Regime Switching Allocator Mod-1576 | Koopman operator / Model predictive control / ETF rebalancing | 6039 | 3961 | No |
| 10519 | Holistic Scholarly Regime Switching Allocator Mod-1672 | Persistence landscapes / Topological contours / Equity index | 8619 | 11429 | No |
| 10557 | Holistic Scholarly Regime Switching Allocator Mod-1768 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1355 | 4003 | No |
| 10595 | Holistic Scholarly Regime Switching Allocator Mod-1864 | Operator theory / Koopman spectral expansion / ETF allocation | 10159 | 1272 | No |
| 10668 | Holistic Scholarly Regime Switching Allocator Mod-2056 | Koopman operator / Model predictive control / ETF rebalancing | 6063 | 4056 | No |
| 10710 | Holistic Scholarly Regime Switching Allocator Mod-2152 | Persistence landscapes / Topological contours / Equity index | 8657 | 11443 | No |
| 10748 | Holistic Scholarly Regime Switching Allocator Mod-2248 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1386 | 4098 | No |
| 10786 | Holistic Scholarly Regime Switching Allocator Mod-2344 | Operator theory / Koopman spectral expansion / ETF allocation | 10171 | 1296 | No |
| 10859 | Holistic Scholarly Regime Switching Allocator Mod-2536 | Koopman operator / Model predictive control / ETF rebalancing | 6087 | 4151 | No |
| 10901 | Holistic Scholarly Regime Switching Allocator Mod-2632 | Persistence landscapes / Topological contours / Equity index | 8695 | 11457 | No |
| 10939 | Holistic Scholarly Regime Switching Allocator Mod-2728 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1417 | 4193 | No |
| 10977 | Holistic Scholarly Regime Switching Allocator Mod-2824 | Operator theory / Koopman spectral expansion / ETF allocation | 10183 | 1320 | No |
| 11050 | Holistic Scholarly Regime Switching Allocator Mod-3016 | Koopman operator / Model predictive control / ETF rebalancing | 6111 | 4246 | No |
| 11092 | Holistic Scholarly Regime Switching Allocator Mod-3112 | Persistence landscapes / Topological contours / Equity index | 8733 | 11471 | No |
| 11130 | Holistic Scholarly Regime Switching Allocator Mod-3208 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1448 | 4288 | No |
| 11168 | Holistic Scholarly Regime Switching Allocator Mod-3304 | Operator theory / Koopman spectral expansion / ETF allocation | 10195 | 1344 | No |
| 11241 | Holistic Scholarly Regime Switching Allocator Mod-3496 | Koopman operator / Model predictive control / ETF rebalancing | 6135 | 4341 | No |
| 11283 | Holistic Scholarly Regime Switching Allocator Mod-3592 | Persistence landscapes / Topological contours / Equity index | 8771 | 11485 | No |
| 11321 | Holistic Scholarly Regime Switching Allocator Mod-3688 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1479 | 4383 | No |
| 11359 | Holistic Scholarly Regime Switching Allocator Mod-3784 | Operator theory / Koopman spectral expansion / ETF allocation | 10207 | 1368 | No |
| 11432 | Holistic Scholarly Regime Switching Allocator Mod-3976 | Koopman operator / Model predictive control / ETF rebalancing | 6159 | 4436 | No |
| 11479 | Holistic Scholarly Regime Switching Allocator Eng-88 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1505 | 4461 | No |
| 11518 | Holistic Scholarly Regime Switching Allocator Eng-184 | Operator theory / Koopman spectral expansion / ETF allocation | 10215 | 1391 | No |
| 11591 | Holistic Scholarly Regime Switching Allocator Eng-376 | Koopman operator / Model predictive control / ETF rebalancing | 6176 | 4516 | No |
| 11629 | Holistic Scholarly Regime Switching Allocator Eng-472 | Persistence landscapes / Topological contours / Equity index | 8839 | 11510 | No |
| 11670 | Holistic Scholarly Regime Switching Allocator Eng-568 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1535 | 4554 | No |
| 11709 | Holistic Scholarly Regime Switching Allocator Eng-664 | Operator theory / Koopman spectral expansion / ETF allocation | 10228 | 1417 | No |
| 11782 | Holistic Scholarly Regime Switching Allocator Eng-856 | Koopman operator / Model predictive control / ETF rebalancing | 6198 | 4609 | No |
| 11820 | Holistic Scholarly Regime Switching Allocator Eng-952 | Persistence landscapes / Topological contours / Equity index | 8875 | 11524 | No |
| 11861 | Holistic Scholarly Regime Switching Allocator Eng-1048 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1565 | 4647 | No |
| 11900 | Holistic Scholarly Regime Switching Allocator Eng-1144 | Operator theory / Koopman spectral expansion / ETF allocation | 10241 | 1443 | No |
| 11973 | Holistic Scholarly Regime Switching Allocator Eng-1336 | Koopman operator / Model predictive control / ETF rebalancing | 6220 | 4702 | No |
| 12011 | Holistic Scholarly Regime Switching Allocator Eng-1432 | Persistence landscapes / Topological contours / Equity index | 8911 | 11538 | No |
| 12052 | Holistic Scholarly Regime Switching Allocator Eng-1528 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1595 | 4740 | No |
| 12091 | Holistic Scholarly Regime Switching Allocator Eng-1624 | Operator theory / Koopman spectral expansion / ETF allocation | 10254 | 1469 | No |
| 12164 | Holistic Scholarly Regime Switching Allocator Eng-1816 | Koopman operator / Model predictive control / ETF rebalancing | 6242 | 4795 | No |
| 12202 | Holistic Scholarly Regime Switching Allocator Eng-1912 | Persistence landscapes / Topological contours / Equity index | 8947 | 11552 | No |
| 12243 | Holistic Scholarly Regime Switching Allocator Eng-2008 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1625 | 4833 | No |
| 12282 | Holistic Scholarly Regime Switching Allocator Eng-2104 | Operator theory / Koopman spectral expansion / ETF allocation | 10267 | 1495 | No |
| 12355 | Holistic Scholarly Regime Switching Allocator Eng-2296 | Koopman operator / Model predictive control / ETF rebalancing | 6264 | 4888 | No |
| 12393 | Holistic Scholarly Regime Switching Allocator Eng-2392 | Persistence landscapes / Topological contours / Equity index | 8983 | 11566 | No |
| 12434 | Holistic Scholarly Regime Switching Allocator Eng-2488 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1655 | 4926 | No |
| 12473 | Holistic Scholarly Regime Switching Allocator Eng-2584 | Operator theory / Koopman spectral expansion / ETF allocation | 10280 | 1521 | No |
| 12546 | Holistic Scholarly Regime Switching Allocator Eng-2776 | Koopman operator / Model predictive control / ETF rebalancing | 6286 | 4981 | No |
| 12584 | Holistic Scholarly Regime Switching Allocator Eng-2872 | Persistence landscapes / Topological contours / Equity index | 9019 | 11580 | No |
| 12625 | Holistic Scholarly Regime Switching Allocator Eng-2968 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1685 | 5019 | No |
| 12664 | Holistic Scholarly Regime Switching Allocator Eng-3064 | Operator theory / Koopman spectral expansion / ETF allocation | 10293 | 1547 | No |
| 12737 | Holistic Scholarly Regime Switching Allocator Eng-3256 | Koopman operator / Model predictive control / ETF rebalancing | 6308 | 5074 | No |
| 12775 | Holistic Scholarly Regime Switching Allocator Eng-3352 | Persistence landscapes / Topological contours / Equity index | 9055 | 11594 | No |
| 12816 | Holistic Scholarly Regime Switching Allocator Eng-3448 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1715 | 5112 | No |
| 12855 | Holistic Scholarly Regime Switching Allocator Eng-3544 | Operator theory / Koopman spectral expansion / ETF allocation | 10306 | 1573 | No |
| 12928 | Holistic Scholarly Regime Switching Allocator Eng-3736 | Koopman operator / Model predictive control / ETF rebalancing | 6330 | 5167 | No |
| 12966 | Holistic Scholarly Regime Switching Allocator Eng-3832 | Persistence landscapes / Topological contours / Equity index | 9091 | 11608 | No |
| 13007 | Holistic Scholarly Regime Switching Allocator Eng-3928 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1745 | 5205 | No |
| 13046 | Holistic Scholarly Regime Switching Allocator Eng-4024 | Operator theory / Koopman spectral expansion / ETF allocation | 10319 | 1599 | No |
| 13119 | Holistic Scholarly Regime Switching Allocator Eng-4216 | Koopman operator / Model predictive control / ETF rebalancing | 6352 | 5260 | No |
| 13157 | Holistic Scholarly Regime Switching Allocator Eng-4312 | Persistence landscapes / Topological contours / Equity index | 9127 | 11622 | No |
| 13198 | Holistic Scholarly Regime Switching Allocator Eng-4408 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1775 | 5298 | No |
| 13237 | Holistic Scholarly Regime Switching Allocator Eng-4504 | Operator theory / Koopman spectral expansion / ETF allocation | 10332 | 1625 | No |
| 13310 | Holistic Scholarly Regime Switching Allocator Eng-4696 | Koopman operator / Model predictive control / ETF rebalancing | 6374 | 5353 | No |
| 13348 | Holistic Scholarly Regime Switching Allocator Eng-4792 | Persistence landscapes / Topological contours / Equity index | 9163 | 11636 | No |
| 13389 | Holistic Scholarly Regime Switching Allocator Eng-4888 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1805 | 5391 | No |
| 13428 | Holistic Scholarly Regime Switching Allocator Eng-4984 | Operator theory / Koopman spectral expansion / ETF allocation | 10345 | 1651 | No |
| 13501 | Holistic Scholarly Regime Switching Allocator Eng-5176 | Koopman operator / Model predictive control / ETF rebalancing | 6396 | 5446 | No |
| 13539 | Holistic Scholarly Regime Switching Allocator Eng-5272 | Persistence landscapes / Topological contours / Equity index | 9199 | 11650 | No |
| 13580 | Holistic Scholarly Regime Switching Allocator Eng-5368 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1835 | 5484 | No |
| 13619 | Holistic Scholarly Regime Switching Allocator Eng-5464 | Operator theory / Koopman spectral expansion / ETF allocation | 10358 | 1677 | No |
| 13692 | Holistic Scholarly Regime Switching Allocator Eng-5656 | Koopman operator / Model predictive control / ETF rebalancing | 6418 | 5539 | No |
| 13730 | Holistic Scholarly Regime Switching Allocator Eng-5752 | Persistence landscapes / Topological contours / Equity index | 9235 | 11664 | No |
| 13771 | Holistic Scholarly Regime Switching Allocator Eng-5848 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1865 | 5577 | No |
| 13810 | Holistic Scholarly Regime Switching Allocator Eng-5944 | Operator theory / Koopman spectral expansion / ETF allocation | 10371 | 1703 | No |
