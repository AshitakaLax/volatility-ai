---
name: bayesian-approach-to-regime-aware-allocation
title: Bayesian approach to regime-aware allocation
description: >-
  Infer the market's state from prices, volatility or macro data and vary exposure by
  regime. The Bayesian version puts priors on the parameters and acts on the posterior.
kind: concept
rank: 1729
family: Regime-aware allocation
roles: [regime_filter, allocator]
inputs: [ohlcv_daily, multi_asset_closes, macro_releases]
timeframe: daily
asset_classes: [index_etfs, individual_stocks, bond_etfs, commodity_etfs]
project_fit: worth_testing
implemented: "no"
strategy_ids: []
code: []
related: [V17, N5, N6, C-R3, RK102, RK104]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Bayesian approach to regime-aware allocation

**Concept page** · shared by **136** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #1,729) ·
researched 2026-10-30

| | |
|---|---|
| Task | Regime-aware allocation |
| Method | Bayesian estimation |
| Fit with this project | ⏳ worth testing · a concrete test is below |
| Useful for volatility-ai | **Worth testing.** Bayesian online changepoint detection (RK104) is a cheap, causal regime gate to test against the NATR regime. |
| Implemented in volatility-ai | The NATR regime exit (V17, causal N5) runs through the Ultimate family's `lots_to_liquidate` and `allow_signal_exit`; HMM and Gaussian-mixture regimes are research code (C-R3). |
| Evidence | Evidence found (for the task; see the page for the method) |
| Related ledger entries | V17, N5, N6, C-R3, RK102, RK104 |

## What this page covers

The CSV rates every member *Low confidence — reconstructed from the
algorithm title; executable rules and source support are not
established.* The member names (for example "Bayesian Scholarly Regime
Switching Allocator Ref-80") combine a method word, "Scholarly", a task
and a serial number, and the rows' references are software libraries or
papers the CSV's own review calls unrelated. There is no specific
algorithm behind each name to research, so this page researches what the
members share: the task, done with the method.

## In one paragraph

Infer the market's state from prices, volatility or macro data and vary
exposure by regime. The Bayesian version puts priors on the parameters
and acts on the posterior. The Bayesian form with the clearest use here
is online changepoint detection, which keeps a posterior over the time
since the last regime break.

## The CSV's description

Proposed Bayesian approach to regime-aware allocation: Infer changing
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
* **Adams & MacKay (2007, arXiv 0710.3742):** exact online Bayesian
  inference of the time since the last changepoint (see RK104).
  (Abstract.)

## Against, and failure modes

* Regime labels are clear only after the fact; a causal signal lags, and
  whipsaws cost.
* The prior decides a lot: a weak one returns the plain estimate, a
  strong one imposes the answer.

## Fit with volatility-ai

The project's central line of work (V17, N5, N6, C-R3). A new regime
model earns a place only by beating the NATR regime on causal signals
(N5).

## How to test it here

Run RK104's changepoint gate on daily QQQ returns as an alternative
regime trigger and compare it against N5.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Nystrup, P., et al. (2016). *Journal of Portfolio Management* 42(1),
  103–109. Abstract.
* Kritzman, M., Page, S., Turkington, D. (2012). "Regime Shifts:
  Implications for Dynamic Strategies." *Financial Analysts Journal*
  68(3). Abstract.
* This repository: `plan.md`, ledger V17, N5.
* Adams, R. P., MacKay, D. J. C. (2007). "Bayesian Online Changepoint
  Detection." arXiv 0710.3742. Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 1729 | Bayesian Scholarly Regime Switching Allocator Ref-80 | Fractional order / Multi-scale ETF momentum | 5827 | 2151 | No |
| 1784 | Bayesian Scholarly Regime Switching Allocator Ref-560 | Fractional order / Multi-scale ETF momentum | 5852 | 2176 | No |
| 1879 | Bayesian Scholarly Regime Switching Allocator Sys-400 | Fractional order / Multi-scale ETF momentum | 4729 | 501 | No |
| 1928 | Bayesian Scholarly Regime Switching Allocator Sys-880 | Fractional order / Multi-scale ETF momentum | 4760 | 520 | No |
| 1977 | Bayesian Scholarly Regime Switching Allocator Sys-1360 | Fractional order / Multi-scale ETF momentum | 4791 | 539 | No |
| 2026 | Bayesian Scholarly Regime Switching Allocator Sys-1840 | Fractional order / Multi-scale ETF momentum | 4822 | 558 | No |
| 2083 | Bayesian Scholarly Regime Switching Allocator Mod-400 | Fractional order / Multi-scale ETF momentum | 4854 | 579 | No |
| 2136 | Bayesian Scholarly Regime Switching Allocator Mod-880 | Fractional order / Multi-scale ETF momentum | 4881 | 598 | No |
| 2189 | Bayesian Scholarly Regime Switching Allocator Mod-1360 | Fractional order / Multi-scale ETF momentum | 4908 | 617 | No |
| 2242 | Bayesian Scholarly Regime Switching Allocator Mod-1840 | Fractional order / Multi-scale ETF momentum | 4935 | 636 | No |
| 2295 | Bayesian Scholarly Regime Switching Allocator Mod-2320 | Fractional order / Multi-scale ETF momentum | 4962 | 655 | No |
| 2348 | Bayesian Scholarly Regime Switching Allocator Mod-2800 | Fractional order / Multi-scale ETF momentum | 4989 | 674 | No |
| 2401 | Bayesian Scholarly Regime Switching Allocator Mod-3280 | Fractional order / Multi-scale ETF momentum | 5016 | 693 | No |
| 2454 | Bayesian Scholarly Regime Switching Allocator Mod-3760 | Fractional order / Multi-scale ETF momentum | 5043 | 712 | No |
| 2524 | Bayesian Scholarly Regime Switching Allocator Eng-400 | Fractional order / Multi-scale ETF momentum | 5078 | 736 | No |
| 2579 | Bayesian Scholarly Regime Switching Allocator Eng-880 | Fractional order / Multi-scale ETF momentum | 5103 | 755 | No |
| 2634 | Bayesian Scholarly Regime Switching Allocator Eng-1360 | Fractional order / Multi-scale ETF momentum | 5128 | 774 | No |
| 2689 | Bayesian Scholarly Regime Switching Allocator Eng-1840 | Fractional order / Multi-scale ETF momentum | 5153 | 793 | No |
| 2744 | Bayesian Scholarly Regime Switching Allocator Eng-2320 | Fractional order / Multi-scale ETF momentum | 5178 | 812 | No |
| 2799 | Bayesian Scholarly Regime Switching Allocator Eng-2800 | Fractional order / Multi-scale ETF momentum | 5203 | 831 | No |
| 2854 | Bayesian Scholarly Regime Switching Allocator Eng-3280 | Fractional order / Multi-scale ETF momentum | 5228 | 850 | No |
| 2909 | Bayesian Scholarly Regime Switching Allocator Eng-3760 | Fractional order / Multi-scale ETF momentum | 5253 | 869 | No |
| 2964 | Bayesian Scholarly Regime Switching Allocator Eng-4240 | Fractional order / Multi-scale ETF momentum | 5278 | 888 | No |
| 3019 | Bayesian Scholarly Regime Switching Allocator Eng-4720 | Fractional order / Multi-scale ETF momentum | 5303 | 907 | No |
| 3074 | Bayesian Scholarly Regime Switching Allocator Eng-5200 | Fractional order / Multi-scale ETF momentum | 5328 | 926 | No |
| 3129 | Bayesian Scholarly Regime Switching Allocator Eng-5680 | Fractional order / Multi-scale ETF momentum | 5353 | 945 | No |
| 8745 | Bayesian Scholarly Regime Switching Allocator Ref-176 | Koopman operator / Model predictive control / ETF rebalancing | 13614 | 13715 | No |
| 8784 | Bayesian Scholarly Regime Switching Allocator Ref-272 | Persistence landscapes / Topological contours / Equity index | 4661 | 3076 | No |
| 8821 | Bayesian Scholarly Regime Switching Allocator Ref-368 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 12528 | 11891 | No |
| 8859 | Bayesian Scholarly Regime Switching Allocator Ref-464 | Operator theory / Koopman spectral expansion / ETF allocation | 9306 | 8444 | No |
| 8936 | Bayesian Scholarly Regime Switching Allocator Ref-656 | Koopman operator / Model predictive control / ETF rebalancing | 13622 | 13726 | No |
| 8975 | Bayesian Scholarly Regime Switching Allocator Ref-752 | Persistence landscapes / Topological contours / Equity index | 4688 | 3193 | No |
| 9012 | Bayesian Scholarly Regime Switching Allocator Ref-848 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 12539 | 11914 | No |
| 9050 | Bayesian Scholarly Regime Switching Allocator Ref-944 | Operator theory / Koopman spectral expansion / ETF allocation | 9322 | 8464 | No |
| 9079 | Bayesian Scholarly Regime Switching Allocator Sys-16 | Koopman operator / Model predictive control / ETF rebalancing | 5877 | 3257 | No |
| 9117 | Bayesian Scholarly Regime Switching Allocator Sys-112 | Persistence landscapes / Topological contours / Equity index | 8328 | 12564 | No |
| 9154 | Bayesian Scholarly Regime Switching Allocator Sys-208 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1131 | 3296 | No |
| 9192 | Bayesian Scholarly Regime Switching Allocator Sys-304 | Operator theory / Koopman spectral expansion / ETF allocation | 10072 | 3317 | No |
| 9266 | Bayesian Scholarly Regime Switching Allocator Sys-496 | Koopman operator / Model predictive control / ETF rebalancing | 5897 | 3352 | No |
| 9304 | Bayesian Scholarly Regime Switching Allocator Sys-592 | Persistence landscapes / Topological contours / Equity index | 8368 | 12576 | No |
| 9341 | Bayesian Scholarly Regime Switching Allocator Sys-688 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1161 | 3391 | No |
| 9379 | Bayesian Scholarly Regime Switching Allocator Sys-784 | Operator theory / Koopman spectral expansion / ETF allocation | 10083 | 3412 | No |
| 9453 | Bayesian Scholarly Regime Switching Allocator Sys-976 | Koopman operator / Model predictive control / ETF rebalancing | 5917 | 3447 | No |
| 9491 | Bayesian Scholarly Regime Switching Allocator Sys-1072 | Persistence landscapes / Topological contours / Equity index | 8408 | 12588 | No |
| 9528 | Bayesian Scholarly Regime Switching Allocator Sys-1168 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1191 | 3486 | No |
| 9566 | Bayesian Scholarly Regime Switching Allocator Sys-1264 | Operator theory / Koopman spectral expansion / ETF allocation | 10094 | 3507 | No |
| 9640 | Bayesian Scholarly Regime Switching Allocator Sys-1456 | Koopman operator / Model predictive control / ETF rebalancing | 5937 | 3542 | No |
| 9678 | Bayesian Scholarly Regime Switching Allocator Sys-1552 | Persistence landscapes / Topological contours / Equity index | 8448 | 12600 | No |
| 9715 | Bayesian Scholarly Regime Switching Allocator Sys-1648 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1221 | 3581 | No |
| 9753 | Bayesian Scholarly Regime Switching Allocator Sys-1744 | Operator theory / Koopman spectral expansion / ETF allocation | 10105 | 3602 | No |
| 9827 | Bayesian Scholarly Regime Switching Allocator Sys-1936 | Koopman operator / Model predictive control / ETF rebalancing | 5957 | 3637 | No |
| 9858 | Bayesian Scholarly Regime Switching Allocator Mod-16 | Koopman operator / Model predictive control / ETF rebalancing | 5960 | 3655 | No |
| 9897 | Bayesian Scholarly Regime Switching Allocator Mod-112 | Persistence landscapes / Topological contours / Equity index | 8496 | 12612 | No |
| 9935 | Bayesian Scholarly Regime Switching Allocator Mod-208 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1255 | 3694 | No |
| 9972 | Bayesian Scholarly Regime Switching Allocator Mod-304 | Operator theory / Koopman spectral expansion / ETF allocation | 10120 | 3712 | No |
| 10049 | Bayesian Scholarly Regime Switching Allocator Mod-496 | Koopman operator / Model predictive control / ETF rebalancing | 5984 | 3750 | No |
| 10088 | Bayesian Scholarly Regime Switching Allocator Mod-592 | Persistence landscapes / Topological contours / Equity index | 8534 | 12620 | No |
| 10126 | Bayesian Scholarly Regime Switching Allocator Mod-688 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1286 | 3789 | No |
| 10163 | Bayesian Scholarly Regime Switching Allocator Mod-784 | Operator theory / Koopman spectral expansion / ETF allocation | 10132 | 3807 | No |
| 10240 | Bayesian Scholarly Regime Switching Allocator Mod-976 | Koopman operator / Model predictive control / ETF rebalancing | 6008 | 3845 | No |
| 10279 | Bayesian Scholarly Regime Switching Allocator Mod-1072 | Persistence landscapes / Topological contours / Equity index | 8572 | 12628 | No |
| 10317 | Bayesian Scholarly Regime Switching Allocator Mod-1168 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1317 | 3884 | No |
| 10354 | Bayesian Scholarly Regime Switching Allocator Mod-1264 | Operator theory / Koopman spectral expansion / ETF allocation | 10144 | 3902 | No |
| 10431 | Bayesian Scholarly Regime Switching Allocator Mod-1456 | Koopman operator / Model predictive control / ETF rebalancing | 6032 | 3940 | No |
| 10470 | Bayesian Scholarly Regime Switching Allocator Mod-1552 | Persistence landscapes / Topological contours / Equity index | 8610 | 12636 | No |
| 10508 | Bayesian Scholarly Regime Switching Allocator Mod-1648 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1348 | 3979 | No |
| 10545 | Bayesian Scholarly Regime Switching Allocator Mod-1744 | Operator theory / Koopman spectral expansion / ETF allocation | 10156 | 3997 | No |
| 10622 | Bayesian Scholarly Regime Switching Allocator Mod-1936 | Koopman operator / Model predictive control / ETF rebalancing | 6056 | 4035 | No |
| 10661 | Bayesian Scholarly Regime Switching Allocator Mod-2032 | Persistence landscapes / Topological contours / Equity index | 8648 | 12644 | No |
| 10699 | Bayesian Scholarly Regime Switching Allocator Mod-2128 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1379 | 4074 | No |
| 10736 | Bayesian Scholarly Regime Switching Allocator Mod-2224 | Operator theory / Koopman spectral expansion / ETF allocation | 10168 | 4092 | No |
| 10813 | Bayesian Scholarly Regime Switching Allocator Mod-2416 | Koopman operator / Model predictive control / ETF rebalancing | 6080 | 4130 | No |
| 10852 | Bayesian Scholarly Regime Switching Allocator Mod-2512 | Persistence landscapes / Topological contours / Equity index | 8686 | 12652 | No |
| 10890 | Bayesian Scholarly Regime Switching Allocator Mod-2608 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1410 | 4169 | No |
| 10927 | Bayesian Scholarly Regime Switching Allocator Mod-2704 | Operator theory / Koopman spectral expansion / ETF allocation | 10180 | 4187 | No |
| 11004 | Bayesian Scholarly Regime Switching Allocator Mod-2896 | Koopman operator / Model predictive control / ETF rebalancing | 6104 | 4225 | No |
| 11043 | Bayesian Scholarly Regime Switching Allocator Mod-2992 | Persistence landscapes / Topological contours / Equity index | 8724 | 12660 | No |
| 11081 | Bayesian Scholarly Regime Switching Allocator Mod-3088 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1441 | 4264 | No |
| 11118 | Bayesian Scholarly Regime Switching Allocator Mod-3184 | Operator theory / Koopman spectral expansion / ETF allocation | 10192 | 4282 | No |
| 11195 | Bayesian Scholarly Regime Switching Allocator Mod-3376 | Koopman operator / Model predictive control / ETF rebalancing | 6128 | 4320 | No |
| 11234 | Bayesian Scholarly Regime Switching Allocator Mod-3472 | Persistence landscapes / Topological contours / Equity index | 8762 | 12668 | No |
| 11272 | Bayesian Scholarly Regime Switching Allocator Mod-3568 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1472 | 4359 | No |
| 11309 | Bayesian Scholarly Regime Switching Allocator Mod-3664 | Operator theory / Koopman spectral expansion / ETF allocation | 10204 | 4377 | No |
| 11386 | Bayesian Scholarly Regime Switching Allocator Mod-3856 | Koopman operator / Model predictive control / ETF rebalancing | 6152 | 4415 | No |
| 11425 | Bayesian Scholarly Regime Switching Allocator Mod-3952 | Persistence landscapes / Topological contours / Equity index | 8800 | 12676 | No |
| 11449 | Bayesian Scholarly Regime Switching Allocator Eng-16 | Koopman operator / Model predictive control / ETF rebalancing | 6161 | 4445 | No |
| 11488 | Bayesian Scholarly Regime Switching Allocator Eng-112 | Persistence landscapes / Topological contours / Equity index | 8813 | 12681 | No |
| 11526 | Bayesian Scholarly Regime Switching Allocator Eng-208 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1512 | 4484 | No |
| 11563 | Bayesian Scholarly Regime Switching Allocator Eng-304 | Operator theory / Koopman spectral expansion / ETF allocation | 10219 | 4505 | No |
| 11640 | Bayesian Scholarly Regime Switching Allocator Eng-496 | Koopman operator / Model predictive control / ETF rebalancing | 6183 | 4538 | No |
| 11679 | Bayesian Scholarly Regime Switching Allocator Eng-592 | Persistence landscapes / Topological contours / Equity index | 8849 | 12689 | No |
| 11717 | Bayesian Scholarly Regime Switching Allocator Eng-688 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1542 | 4577 | No |
| 11754 | Bayesian Scholarly Regime Switching Allocator Eng-784 | Operator theory / Koopman spectral expansion / ETF allocation | 10232 | 4598 | No |
| 11831 | Bayesian Scholarly Regime Switching Allocator Eng-976 | Koopman operator / Model predictive control / ETF rebalancing | 6205 | 4631 | No |
| 11870 | Bayesian Scholarly Regime Switching Allocator Eng-1072 | Persistence landscapes / Topological contours / Equity index | 8885 | 12697 | No |
| 11908 | Bayesian Scholarly Regime Switching Allocator Eng-1168 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1572 | 4670 | No |
| 11945 | Bayesian Scholarly Regime Switching Allocator Eng-1264 | Operator theory / Koopman spectral expansion / ETF allocation | 10245 | 4691 | No |
| 12022 | Bayesian Scholarly Regime Switching Allocator Eng-1456 | Koopman operator / Model predictive control / ETF rebalancing | 6227 | 4724 | No |
| 12061 | Bayesian Scholarly Regime Switching Allocator Eng-1552 | Persistence landscapes / Topological contours / Equity index | 8921 | 12705 | No |
| 12099 | Bayesian Scholarly Regime Switching Allocator Eng-1648 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1602 | 4763 | No |
| 12136 | Bayesian Scholarly Regime Switching Allocator Eng-1744 | Operator theory / Koopman spectral expansion / ETF allocation | 10258 | 4784 | No |
| 12213 | Bayesian Scholarly Regime Switching Allocator Eng-1936 | Koopman operator / Model predictive control / ETF rebalancing | 6249 | 4817 | No |
| 12252 | Bayesian Scholarly Regime Switching Allocator Eng-2032 | Persistence landscapes / Topological contours / Equity index | 8957 | 12713 | No |
| 12290 | Bayesian Scholarly Regime Switching Allocator Eng-2128 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1632 | 4856 | No |
| 12327 | Bayesian Scholarly Regime Switching Allocator Eng-2224 | Operator theory / Koopman spectral expansion / ETF allocation | 10271 | 4877 | No |
| 12404 | Bayesian Scholarly Regime Switching Allocator Eng-2416 | Koopman operator / Model predictive control / ETF rebalancing | 6271 | 4910 | No |
| 12443 | Bayesian Scholarly Regime Switching Allocator Eng-2512 | Persistence landscapes / Topological contours / Equity index | 8993 | 12721 | No |
| 12481 | Bayesian Scholarly Regime Switching Allocator Eng-2608 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1662 | 4949 | No |
| 12518 | Bayesian Scholarly Regime Switching Allocator Eng-2704 | Operator theory / Koopman spectral expansion / ETF allocation | 10284 | 4970 | No |
| 12595 | Bayesian Scholarly Regime Switching Allocator Eng-2896 | Koopman operator / Model predictive control / ETF rebalancing | 6293 | 5003 | No |
| 12634 | Bayesian Scholarly Regime Switching Allocator Eng-2992 | Persistence landscapes / Topological contours / Equity index | 9029 | 12729 | No |
| 12672 | Bayesian Scholarly Regime Switching Allocator Eng-3088 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1692 | 5042 | No |
| 12709 | Bayesian Scholarly Regime Switching Allocator Eng-3184 | Operator theory / Koopman spectral expansion / ETF allocation | 10297 | 5063 | No |
| 12786 | Bayesian Scholarly Regime Switching Allocator Eng-3376 | Koopman operator / Model predictive control / ETF rebalancing | 6315 | 5096 | No |
| 12825 | Bayesian Scholarly Regime Switching Allocator Eng-3472 | Persistence landscapes / Topological contours / Equity index | 9065 | 12737 | No |
| 12863 | Bayesian Scholarly Regime Switching Allocator Eng-3568 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1722 | 5135 | No |
| 12900 | Bayesian Scholarly Regime Switching Allocator Eng-3664 | Operator theory / Koopman spectral expansion / ETF allocation | 10310 | 5156 | No |
| 12977 | Bayesian Scholarly Regime Switching Allocator Eng-3856 | Koopman operator / Model predictive control / ETF rebalancing | 6337 | 5189 | No |
| 13016 | Bayesian Scholarly Regime Switching Allocator Eng-3952 | Persistence landscapes / Topological contours / Equity index | 9101 | 12745 | No |
| 13054 | Bayesian Scholarly Regime Switching Allocator Eng-4048 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1752 | 5228 | No |
| 13091 | Bayesian Scholarly Regime Switching Allocator Eng-4144 | Operator theory / Koopman spectral expansion / ETF allocation | 10323 | 5249 | No |
| 13168 | Bayesian Scholarly Regime Switching Allocator Eng-4336 | Koopman operator / Model predictive control / ETF rebalancing | 6359 | 5282 | No |
| 13207 | Bayesian Scholarly Regime Switching Allocator Eng-4432 | Persistence landscapes / Topological contours / Equity index | 9137 | 12753 | No |
| 13245 | Bayesian Scholarly Regime Switching Allocator Eng-4528 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1782 | 5321 | No |
| 13282 | Bayesian Scholarly Regime Switching Allocator Eng-4624 | Operator theory / Koopman spectral expansion / ETF allocation | 10336 | 5342 | No |
| 13359 | Bayesian Scholarly Regime Switching Allocator Eng-4816 | Koopman operator / Model predictive control / ETF rebalancing | 6381 | 5375 | No |
| 13398 | Bayesian Scholarly Regime Switching Allocator Eng-4912 | Persistence landscapes / Topological contours / Equity index | 9173 | 12761 | No |
| 13436 | Bayesian Scholarly Regime Switching Allocator Eng-5008 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1812 | 5414 | No |
| 13473 | Bayesian Scholarly Regime Switching Allocator Eng-5104 | Operator theory / Koopman spectral expansion / ETF allocation | 10349 | 5435 | No |
| 13550 | Bayesian Scholarly Regime Switching Allocator Eng-5296 | Koopman operator / Model predictive control / ETF rebalancing | 6403 | 5468 | No |
| 13589 | Bayesian Scholarly Regime Switching Allocator Eng-5392 | Persistence landscapes / Topological contours / Equity index | 9209 | 12769 | No |
| 13627 | Bayesian Scholarly Regime Switching Allocator Eng-5488 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1842 | 5507 | No |
| 13664 | Bayesian Scholarly Regime Switching Allocator Eng-5584 | Operator theory / Koopman spectral expansion / ETF allocation | 10362 | 5528 | No |
| 13741 | Bayesian Scholarly Regime Switching Allocator Eng-5776 | Koopman operator / Model predictive control / ETF rebalancing | 6425 | 5561 | No |
| 13780 | Bayesian Scholarly Regime Switching Allocator Eng-5872 | Persistence landscapes / Topological contours / Equity index | 9245 | 12777 | No |
| 13818 | Bayesian Scholarly Regime Switching Allocator Eng-5968 | Point processes / Multivariate Hawkes / Stock liquidity jumps | 1872 | 5600 | No |
