---
name: fractional-order-approach-to-momentum-trend-forecasting
title: Fractional-order approach to momentum/trend forecasting
description: >-
  Concept page for ranked-list rows that model long memory with fractional differencing or
  Hurst exponents and forecast trend persistence. Built as a long-or-cash exposure book
  (`catalog_exposure:arfima`: long while an ARFIMA(0,d,0) one-step forecast with d by GPH is
  positive), unmeasured. Evidence for long memory in stock returns is weak once short-range
  dependence is allowed for; the Hurst estimator is better used as a diagnostic. Needs daily
  closes.
kind: concept
rank: 679
family: Momentum / trend forecasting
roles: [signal, forecaster]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, bond_etfs, commodity_etfs, individual_stocks]
project_fit: reference_only
implemented: "yes"
strategy_ids: [catalog_exposure:arfima]
code: [research.catalog.concepts:arfima_forecast, research.strategies.mean_reversion:hurst_exponent]
related: [RK103, RK297, RK300, C-MR4]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Fractional-order approach to momentum/trend forecasting

**Concept page** · shared by **78** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(2 of them in ranks 426–700; best-ranked member #679) ·
researched 2026-10-29 · revised 2026-12-03

## At a glance

The member rows carry no executable rule, so this page researches the task with the method: model long memory
with fractional differencing or Hurst exponents and forecast the persistence of trends. Evidence for long
memory in stock returns is weak once short-range dependence is accounted for (Lo 1991). It needs daily closes.
It is built as `catalog_exposure:arfima` (ARFIMA(0,d,0) one-step forecast over 100 sessions, d by the GPH
estimator, long while positive), unmeasured; the Hurst estimator (C-MR4) and fractional differentiation
(RK300) are research code. Verdict: reference only; a d estimate on 100 sessions is noisy, and the useful
role is diagnostic (RK103).

## What this page covers

The CSV rates every member *low confidence, reconstructed from the title*; this page researches what the
members share: fractional-order trend models.

## The task and its methods

```text
d by GPH log-periodogram regression on the trailing window; ARFIMA(0,d,0): (1 - L)^d r_t = e_t
one-step forecast r^_(t+1) = -sum_(k>=1) pi_k(d) r_(t+1-k); long while r^ > 0
```

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | d and the forecast (required) | trailing window | present | — |

## How it influences the outcome

* **Channel:** exposure timing (`signal`) from a long-memory `forecaster`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-or-cash exposure book | `catalog_exposure`, `catalog_signal: arfima` | allowed | built, unmeasured |
| Persistence diagnostic | `mean_reversion.hurst_exponent` (C-MR4) | n/a | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| stock and index returns | weak long memory | published (Lo 1991) | in scope |

## Evidence

### For

* The general trend effect (RK1); ARFIMA is the standard long-memory model.

### Against, and what it means here

* **Lo (1991)**, *Econometrica* 59(5): little long memory in stock returns once short-range dependence is
  allowed for (RK202, ledger only). (Not re-checked.)

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; expected negligible.

## Influence ranking

Unrated.

## Failure modes

1. **Noisy d** on short windows.

## Related and equivalent algorithms

* [Hurst Regime Gate](../hurst-exponent-trend-mean-reversion-regime-gate.md) (RK103),
  [Hurst-Adaptive Bands](../fractional-hurst-driven-adaptive-bandwidth-mean-reversion.md) (RK297),
  [Fractional Differentiation](../fractional-differentiation-feature-pipeline.md) (RK300).
* C-MR4; RK202 (ledger only).

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was checked. Not
re-searched in the 2026-12-03 revision.

* Lo, A. W. (1991). "Long-Term Memory in Stock Market Prices." *Econometrica* 59(5). Not re-checked.
* Moskowitz, T. J., Ooi, Y. H., Pedersen, L. H. (2012). "Time series momentum." *JFE* 104(2). Standard
  reference.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 679 | Fractional Scholarly Stock Momentum Predictor Ref-62 | Robust optimization / Distributionally robust CVaR / Index tracking | 4648 | 463 | No |
| 685 | Fractional Scholarly Stock Momentum Predictor Ref-542 | Robust optimization / Distributionally robust CVaR / Index tracking | 4675 | 474 | No |
| 770 | Fractional Scholarly Stock Momentum Predictor Eng-142 | Robust optimization / Distributionally robust CVaR / Index tracking | 8817 | 10608 | No |
| 776 | Fractional Scholarly Stock Momentum Predictor Eng-622 | Robust optimization / Distributionally robust CVaR / Index tracking | 8853 | 10612 | No |
| 782 | Fractional Scholarly Stock Momentum Predictor Eng-1102 | Robust optimization / Distributionally robust CVaR / Index tracking | 8889 | 10616 | No |
| 788 | Fractional Scholarly Stock Momentum Predictor Eng-1582 | Robust optimization / Distributionally robust CVaR / Index tracking | 8925 | 10620 | No |
| 794 | Fractional Scholarly Stock Momentum Predictor Eng-2062 | Robust optimization / Distributionally robust CVaR / Index tracking | 8961 | 10624 | No |
| 800 | Fractional Scholarly Stock Momentum Predictor Eng-2542 | Robust optimization / Distributionally robust CVaR / Index tracking | 8997 | 10628 | No |
| 806 | Fractional Scholarly Stock Momentum Predictor Eng-3022 | Robust optimization / Distributionally robust CVaR / Index tracking | 9033 | 10632 | No |
| 812 | Fractional Scholarly Stock Momentum Predictor Eng-3502 | Robust optimization / Distributionally robust CVaR / Index tracking | 9069 | 10636 | No |
| 818 | Fractional Scholarly Stock Momentum Predictor Eng-3982 | Robust optimization / Distributionally robust CVaR / Index tracking | 9105 | 10640 | No |
| 824 | Fractional Scholarly Stock Momentum Predictor Eng-4462 | Robust optimization / Distributionally robust CVaR / Index tracking | 9141 | 10644 | No |
| 830 | Fractional Scholarly Stock Momentum Predictor Eng-4942 | Robust optimization / Distributionally robust CVaR / Index tracking | 9177 | 10648 | No |
| 836 | Fractional Scholarly Stock Momentum Predictor Eng-5422 | Robust optimization / Distributionally robust CVaR / Index tracking | 9213 | 10652 | No |
| 842 | Fractional Scholarly Stock Momentum Predictor Eng-5902 | Robust optimization / Distributionally robust CVaR / Index tracking | 9249 | 10656 | No |
| 853 | Fractional Scholarly Stock Momentum Predictor Alpha-74 | Vine copulas / Regularized trees / Multi-factor stock allocation | 1008 | 2778 | No |
| 860 | Fractional Scholarly Stock Momentum Predictor Alpha-174 | Vine copulas / Regularized trees / Multi-factor stock allocation | 1017 | 447 | No |
| 867 | Fractional Scholarly Stock Momentum Predictor Alpha-274 | Vine copulas / Regularized trees / Multi-factor stock allocation | 2105 | 452 | No |
| 874 | Fractional Scholarly Stock Momentum Predictor Alpha-374 | Vine copulas / Regularized trees / Multi-factor stock allocation | 1037 | 2788 | No |
| 881 | Fractional Scholarly Stock Momentum Predictor Alpha-474 | Vine copulas / Regularized trees / Multi-factor stock allocation | 1046 | 461 | No |
| 888 | Fractional Scholarly Stock Momentum Predictor Ref-254 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1067 | 2795 | No |
| 898 | Fractional Scholarly Stock Momentum Predictor Ref-734 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1101 | 2799 | No |
| 1069 | Fractional Scholarly Stock Momentum Predictor Eng-334 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2738 | 733 | No |
| 1079 | Fractional Scholarly Stock Momentum Predictor Eng-814 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2776 | 752 | No |
| 1089 | Fractional Scholarly Stock Momentum Predictor Eng-1294 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2814 | 771 | No |
| 1099 | Fractional Scholarly Stock Momentum Predictor Eng-1774 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2852 | 790 | No |
| 1109 | Fractional Scholarly Stock Momentum Predictor Eng-2254 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2890 | 809 | No |
| 1119 | Fractional Scholarly Stock Momentum Predictor Eng-2734 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2928 | 828 | No |
| 1129 | Fractional Scholarly Stock Momentum Predictor Eng-3214 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2966 | 847 | No |
| 1139 | Fractional Scholarly Stock Momentum Predictor Eng-3694 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 3004 | 866 | No |
| 1149 | Fractional Scholarly Stock Momentum Predictor Eng-4174 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 3042 | 885 | No |
| 1159 | Fractional Scholarly Stock Momentum Predictor Eng-4654 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 3080 | 904 | No |
| 1169 | Fractional Scholarly Stock Momentum Predictor Eng-5134 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 3118 | 923 | No |
| 1179 | Fractional Scholarly Stock Momentum Predictor Eng-5614 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 3156 | 942 | No |
| 1744 | Fractional Scholarly Stock Momentum Predictor Ref-158 | Attention networks / Transformer encoders / Stock alpha generation | 11993 | 10738 | No |
| 1763 | Fractional Scholarly Stock Momentum Predictor Ref-350 | Neural operators / Deep operator networks / ETF rotation | 4664 | 2165 | No |
| 1771 | Fractional Scholarly Stock Momentum Predictor Ref-446 | Quantum machine learning / Variational circuits / Index prediction | 13921 | 13512 | No |
| 1799 | Fractional Scholarly Stock Momentum Predictor Ref-638 | Attention networks / Transformer encoders / Stock alpha generation | 11997 | 10757 | No |
| 1818 | Fractional Scholarly Stock Momentum Predictor Ref-830 | Neural operators / Deep operator networks / ETF rotation | 4691 | 2190 | No |
| 1826 | Fractional Scholarly Stock Momentum Predictor Ref-926 | Quantum machine learning / Variational circuits / Index prediction | 13929 | 13516 | No |
| 2485 | Fractional Scholarly Stock Momentum Predictor Eng-46 | Quantum machine learning / Variational circuits / Index prediction | 11675 | 1757 | No |
| 2505 | Fractional Scholarly Stock Momentum Predictor Eng-238 | Attention networks / Transformer encoders / Stock alpha generation | 3518 | 730 | No |
| 2528 | Fractional Scholarly Stock Momentum Predictor Eng-430 | Neural operators / Deep operator networks / ETF rotation | 3526 | 737 | No |
| 2540 | Fractional Scholarly Stock Momentum Predictor Eng-526 | Quantum machine learning / Variational circuits / Index prediction | 11700 | 1761 | No |
| 2560 | Fractional Scholarly Stock Momentum Predictor Eng-718 | Attention networks / Transformer encoders / Stock alpha generation | 3538 | 749 | No |
| 2583 | Fractional Scholarly Stock Momentum Predictor Eng-910 | Neural operators / Deep operator networks / ETF rotation | 3546 | 756 | No |
| 2595 | Fractional Scholarly Stock Momentum Predictor Eng-1006 | Quantum machine learning / Variational circuits / Index prediction | 11725 | 1765 | No |
| 2615 | Fractional Scholarly Stock Momentum Predictor Eng-1198 | Attention networks / Transformer encoders / Stock alpha generation | 3558 | 768 | No |
| 2638 | Fractional Scholarly Stock Momentum Predictor Eng-1390 | Neural operators / Deep operator networks / ETF rotation | 3566 | 775 | No |
| 2650 | Fractional Scholarly Stock Momentum Predictor Eng-1486 | Quantum machine learning / Variational circuits / Index prediction | 11750 | 1769 | No |
| 2670 | Fractional Scholarly Stock Momentum Predictor Eng-1678 | Attention networks / Transformer encoders / Stock alpha generation | 3578 | 787 | No |
| 2693 | Fractional Scholarly Stock Momentum Predictor Eng-1870 | Neural operators / Deep operator networks / ETF rotation | 3586 | 794 | No |
| 2705 | Fractional Scholarly Stock Momentum Predictor Eng-1966 | Quantum machine learning / Variational circuits / Index prediction | 11775 | 1773 | No |
| 2725 | Fractional Scholarly Stock Momentum Predictor Eng-2158 | Attention networks / Transformer encoders / Stock alpha generation | 3598 | 806 | No |
| 2748 | Fractional Scholarly Stock Momentum Predictor Eng-2350 | Neural operators / Deep operator networks / ETF rotation | 3606 | 813 | No |
| 2760 | Fractional Scholarly Stock Momentum Predictor Eng-2446 | Quantum machine learning / Variational circuits / Index prediction | 11800 | 1777 | No |
| 2780 | Fractional Scholarly Stock Momentum Predictor Eng-2638 | Attention networks / Transformer encoders / Stock alpha generation | 3618 | 825 | No |
| 2803 | Fractional Scholarly Stock Momentum Predictor Eng-2830 | Neural operators / Deep operator networks / ETF rotation | 3626 | 832 | No |
| 2815 | Fractional Scholarly Stock Momentum Predictor Eng-2926 | Quantum machine learning / Variational circuits / Index prediction | 11825 | 1781 | No |
| 2835 | Fractional Scholarly Stock Momentum Predictor Eng-3118 | Attention networks / Transformer encoders / Stock alpha generation | 3638 | 844 | No |
| 2858 | Fractional Scholarly Stock Momentum Predictor Eng-3310 | Neural operators / Deep operator networks / ETF rotation | 3646 | 851 | No |
| 2870 | Fractional Scholarly Stock Momentum Predictor Eng-3406 | Quantum machine learning / Variational circuits / Index prediction | 11850 | 1785 | No |
| 2890 | Fractional Scholarly Stock Momentum Predictor Eng-3598 | Attention networks / Transformer encoders / Stock alpha generation | 3658 | 863 | No |
| 2913 | Fractional Scholarly Stock Momentum Predictor Eng-3790 | Neural operators / Deep operator networks / ETF rotation | 3666 | 870 | No |
| 2925 | Fractional Scholarly Stock Momentum Predictor Eng-3886 | Quantum machine learning / Variational circuits / Index prediction | 11875 | 1789 | No |
| 2945 | Fractional Scholarly Stock Momentum Predictor Eng-4078 | Attention networks / Transformer encoders / Stock alpha generation | 3678 | 882 | No |
| 2968 | Fractional Scholarly Stock Momentum Predictor Eng-4270 | Neural operators / Deep operator networks / ETF rotation | 3686 | 889 | No |
| 2980 | Fractional Scholarly Stock Momentum Predictor Eng-4366 | Quantum machine learning / Variational circuits / Index prediction | 11900 | 1793 | No |
| 3000 | Fractional Scholarly Stock Momentum Predictor Eng-4558 | Attention networks / Transformer encoders / Stock alpha generation | 3698 | 901 | No |
| 3023 | Fractional Scholarly Stock Momentum Predictor Eng-4750 | Neural operators / Deep operator networks / ETF rotation | 3706 | 908 | No |
| 3035 | Fractional Scholarly Stock Momentum Predictor Eng-4846 | Quantum machine learning / Variational circuits / Index prediction | 11925 | 1797 | No |
| 3055 | Fractional Scholarly Stock Momentum Predictor Eng-5038 | Attention networks / Transformer encoders / Stock alpha generation | 3718 | 920 | No |
| 3078 | Fractional Scholarly Stock Momentum Predictor Eng-5230 | Neural operators / Deep operator networks / ETF rotation | 3726 | 927 | No |
| 3090 | Fractional Scholarly Stock Momentum Predictor Eng-5326 | Quantum machine learning / Variational circuits / Index prediction | 11950 | 1801 | No |
| 3110 | Fractional Scholarly Stock Momentum Predictor Eng-5518 | Attention networks / Transformer encoders / Stock alpha generation | 3738 | 939 | No |
| 3133 | Fractional Scholarly Stock Momentum Predictor Eng-5710 | Neural operators / Deep operator networks / ETF rotation | 3746 | 946 | No |
| 3145 | Fractional Scholarly Stock Momentum Predictor Eng-5806 | Quantum machine learning / Variational circuits / Index prediction | 11975 | 1805 | No |
| 3165 | Fractional Scholarly Stock Momentum Predictor Eng-5998 | Attention networks / Transformer encoders / Stock alpha generation | 3758 | 958 | No |
