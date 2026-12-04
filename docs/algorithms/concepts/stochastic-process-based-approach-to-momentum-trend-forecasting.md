---
name: stochastic-process-based-approach-to-momentum-trend-forecasting
title: Stochastic-process-based approach to momentum/trend forecasting
description: >-
  Concept page for ranked-list rows that estimate the trend as the drift of a stochastic
  process, filtered from noise with a Kalman or l1 trend filter, and trade its sign. Reach for
  it as a long-or-cash trend overlay on one ETF: `catalog_exposure:kalman_trend` and
  `catalog_exposure:l1_trend` run the two filters, unmeasured. The underlying effect,
  time-series momentum, is well documented; direction regimes measured poorly on the TQQQ
  grid, and momentum crashes in rebounds. Needs daily closes.
kind: concept
rank: 430
family: Momentum / trend forecasting
roles: [signal, regime_filter, forecaster]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, bond_etfs, commodity_etfs, futures, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [catalog_exposure:kalman_trend, catalog_exposure:l1_trend]
code: [research.catalog.concepts:kalman_trend, research.catalog.concepts:l1_trend_filter, research.catalog.concepts:l1_trend_positions]
related: [RK1, RK2, RK73, RK62, X3]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Stochastic-process-based approach to momentum/trend forecasting

**Concept page** · shared by **72** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(28 of them in ranks 426–700; best-ranked member #430) ·
researched 2026-10-29 · revised 2026-12-03

## At a glance

The member rows (names like "… Scholarly Momentum Forecaster …") carry no executable rule, so this page
researches the task with the method: estimate the trend as the drift of a stochastic process, filtered out of
the noise with a Kalman or l1 trend filter, and trade its sign or strength. That is how much industry trend
following is formalised (Bruder, Dao, Richard & Roncalli 2011), and the underlying effect, time-series
momentum, is among the best documented in finance (RK1). It needs only daily closes. Two filters are built
and selectable as long-or-cash exposure books: `catalog_exposure:kalman_trend` (local linear trend on log
prices, long while the filtered slope is positive) and `catalog_exposure:l1_trend` (Kim et al.'s l1 filter on a
trailing window); both unmeasured. Verdict: candidate, as a smoother TSMOM; the caveat is that direction
regimes have cost more than they saved on the TQQQ grid (L1).

## What this page covers

The CSV rates every member *low confidence, reconstructed from the title*; the names combine a method word,
"Scholarly", a task and a serial number, and their references are unrelated libraries. There is no specific
algorithm behind each name, so this page researches what the members share. The CSV's description:
"Estimate directional or relative strength from historical prices, returns, or factor signals and translate
the forecast into rankings or portfolio exposure; the forecast horizon and position rules are not
specified."

## The task and its methods

```text
Kalman local linear trend: level_t = level_(t-1) + slope_(t-1) + e1; slope_t = slope_(t-1) + e2; y_t = level_t + noise
  -> long while the filtered slope > 0 (catalog_exposure:kalman_trend; q_level, q_slope, r)
l1 trend filter: min 1/2 ||y - x||^2 + lam ||D2 x||_1 over a trailing window -> long while the last slope > 0
  (catalog_exposure:l1_trend; window 120, lam 5)
```

Recursive filters are restarted on each trailing window in `catalog_exposure`, long enough to forget their seed.

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | the filters (required) | sessions before D | present | — |
| Stock universe | `stock_universe` | stock-predictor members | members as of each date | missing | ask the user |

## How it influences the outcome

* **Channel:** exposure timing (`signal`, `regime_filter`) from a trend `forecaster`.
* **With the grid:** as an exposure book, "off" sells through signal exits; as a regime on the grid, each
  flip would liquidate lots (L1, L7).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-or-cash exposure book | `catalog_exposure`, `catalog_signal: kalman_trend` or `l1_trend` | allowed | built, unmeasured |
| Trend regime for the grid | a `kalman` entry in `trend_regimes` | allowed | not built |
| Stock momentum predictor | — | needs a universe | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `futures`, `index_etfs`, `bond_etfs`, `commodity_etfs` | yes (TSMOM) | published (MOP 2012; Hurst et al. 2017) | futures out of scope |
| `leveraged_etfs` | poorly as a grid regime, by analogy | measured for direction regimes (L1) | in scope |
| `individual_stocks` | weak single-stock trends | mechanism | in scope |

## Evidence

### For

* **Moskowitz, Ooi & Pedersen (2012)**: TSMOM across 58 futures (RK1). (Standard reference.)
* **Hurst, Ooi & Pedersen (2017)**: positive in 8 of the 10 largest 60/40 drawdowns since 1880. (Abstract.)
* **Bruder, Dao, Richard & Roncalli (2011)**, Lyxor (SSRN 2289097): moving averages, Kalman and l1 filters
  calibrated by prediction error on the S&P 500; Dao's l1 filter (arXiv 1403.4069) extracts piecewise-linear
  trends. Practitioner research. (Abstracts.)

### Against, and what it means here

* **Daniel & Moskowitz (2016)**: momentum crashes in rebounds after selloffs, when a long-only grid is buying.
  (Abstract.)
* One leveraged ETF offers few independent episodes; direction regimes measured poorly here (L1).

### What this repository has measured

Nothing on these filters.

## Evaluation

Not evaluated; data present. Pre-register `exposure` mode with each filter's defaults on the core spread,
against RK1's 252-session TSMOM.

## Influence ranking

Unrated.

## Failure modes

1. **Lag** at turns; **whipsaw** with a fast filter.
2. **Momentum crashes** in rebounds.

## Related and equivalent algorithms

* [Time-Series Momentum](../time-series-momentum-tsmom.md) (RK1), [Vol-Scaled Trend](../volatility-scaled-trend-following.md)
  (RK2): the effect.
* [Kalman Hedge Pairs](../kalman-filter-dynamic-hedge-pairs.md) (RK73): the same filter on a spread.
* [Dual MA Crossover](../dual-moving-average-crossover.md) (RK62): the linear-filter family.

## Open questions

* Does a Kalman slope flip less than TSMOM for the same lag?

## References

Full texts could not be opened from the research environment; each item says what was checked. Not
re-searched in the 2026-12-03 revision.

* Moskowitz, T. J., Ooi, Y. H., Pedersen, L. H. (2012). "Time series momentum." *Journal of Financial
  Economics* 104(2). Standard reference.
* Hurst, B., Ooi, Y. H., Pedersen, L. H. (2017). "A Century of Evidence on Trend-Following Investing."
  *Journal of Portfolio Management*. Abstract.
* Daniel, K., Moskowitz, T. J. (2016). "Momentum crashes." *Journal of Financial Economics* 122(2), 221–247.
  Abstract.
* Bruder, B., Dao, T.-L., Richard, J.-C., Roncalli, T. (2011). "Trend Filtering Methods for Momentum
  Strategies." Lyxor. SSRN 2289097. Abstract.
* This repository: `research/catalog/concepts.py`, `research/strategies/catalog_exposure_sizing.py`.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 430 | Stochastic Scholarly Stock Momentum Predictor Ref-182 | Robust optimization / Distributionally robust CVaR / Index tracking | 4656 | 465 | No |
| 436 | Stochastic Scholarly Stock Momentum Predictor Ref-662 | Robust optimization / Distributionally robust CVaR / Index tracking | 4683 | 476 | No |
| 516 | Stochastic Scholarly Stock Momentum Predictor Eng-262 | Robust optimization / Distributionally robust CVaR / Index tracking | 8826 | 10609 | No |
| 522 | Stochastic Scholarly Stock Momentum Predictor Eng-742 | Robust optimization / Distributionally robust CVaR / Index tracking | 8862 | 10613 | No |
| 528 | Stochastic Scholarly Stock Momentum Predictor Eng-1222 | Robust optimization / Distributionally robust CVaR / Index tracking | 8898 | 10617 | No |
| 534 | Stochastic Scholarly Stock Momentum Predictor Eng-1702 | Robust optimization / Distributionally robust CVaR / Index tracking | 8934 | 10621 | No |
| 540 | Stochastic Scholarly Stock Momentum Predictor Eng-2182 | Robust optimization / Distributionally robust CVaR / Index tracking | 8970 | 10625 | No |
| 546 | Stochastic Scholarly Stock Momentum Predictor Eng-2662 | Robust optimization / Distributionally robust CVaR / Index tracking | 9006 | 10629 | No |
| 552 | Stochastic Scholarly Stock Momentum Predictor Eng-3142 | Robust optimization / Distributionally robust CVaR / Index tracking | 9042 | 10633 | No |
| 558 | Stochastic Scholarly Stock Momentum Predictor Eng-3622 | Robust optimization / Distributionally robust CVaR / Index tracking | 9078 | 10637 | No |
| 564 | Stochastic Scholarly Stock Momentum Predictor Eng-4102 | Robust optimization / Distributionally robust CVaR / Index tracking | 9114 | 10641 | No |
| 570 | Stochastic Scholarly Stock Momentum Predictor Eng-4582 | Robust optimization / Distributionally robust CVaR / Index tracking | 9150 | 10645 | No |
| 576 | Stochastic Scholarly Stock Momentum Predictor Eng-5062 | Robust optimization / Distributionally robust CVaR / Index tracking | 9186 | 10649 | No |
| 582 | Stochastic Scholarly Stock Momentum Predictor Eng-5542 | Robust optimization / Distributionally robust CVaR / Index tracking | 9222 | 10653 | No |
| 607 | Stochastic Scholarly Stock Momentum Predictor Ref-374 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1075 | 2796 | No |
| 610 | Stochastic Scholarly Stock Momentum Predictor Ref-854 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1109 | 2800 | No |
| 638 | Stochastic Scholarly Stock Momentum Predictor Eng-454 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2748 | 738 | No |
| 641 | Stochastic Scholarly Stock Momentum Predictor Eng-934 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2786 | 757 | No |
| 644 | Stochastic Scholarly Stock Momentum Predictor Eng-1414 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2824 | 776 | No |
| 647 | Stochastic Scholarly Stock Momentum Predictor Eng-1894 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2862 | 795 | No |
| 650 | Stochastic Scholarly Stock Momentum Predictor Eng-2374 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2900 | 814 | No |
| 653 | Stochastic Scholarly Stock Momentum Predictor Eng-2854 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2938 | 833 | No |
| 656 | Stochastic Scholarly Stock Momentum Predictor Eng-3334 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2976 | 852 | No |
| 659 | Stochastic Scholarly Stock Momentum Predictor Eng-3814 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 3014 | 871 | No |
| 662 | Stochastic Scholarly Stock Momentum Predictor Eng-4294 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 3052 | 890 | No |
| 665 | Stochastic Scholarly Stock Momentum Predictor Eng-4774 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 3090 | 909 | No |
| 668 | Stochastic Scholarly Stock Momentum Predictor Eng-5254 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 3128 | 928 | No |
| 671 | Stochastic Scholarly Stock Momentum Predictor Eng-5734 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 3166 | 947 | No |
| 1202 | Stochastic Scholarly Stock Momentum Predictor Ref-278 | Attention networks / Transformer encoders / Stock alpha generation | 11994 | 10743 | No |
| 1213 | Stochastic Scholarly Stock Momentum Predictor Ref-758 | Attention networks / Transformer encoders / Stock alpha generation | 11998 | 10762 | No |
| 1407 | Stochastic Scholarly Stock Momentum Predictor Eng-358 | Attention networks / Transformer encoders / Stock alpha generation | 3523 | 735 | No |
| 1418 | Stochastic Scholarly Stock Momentum Predictor Eng-838 | Attention networks / Transformer encoders / Stock alpha generation | 3543 | 754 | No |
| 1429 | Stochastic Scholarly Stock Momentum Predictor Eng-1318 | Attention networks / Transformer encoders / Stock alpha generation | 3563 | 773 | No |
| 1440 | Stochastic Scholarly Stock Momentum Predictor Eng-1798 | Attention networks / Transformer encoders / Stock alpha generation | 3583 | 792 | No |
| 1451 | Stochastic Scholarly Stock Momentum Predictor Eng-2278 | Attention networks / Transformer encoders / Stock alpha generation | 3603 | 811 | No |
| 1462 | Stochastic Scholarly Stock Momentum Predictor Eng-2758 | Attention networks / Transformer encoders / Stock alpha generation | 3623 | 830 | No |
| 1473 | Stochastic Scholarly Stock Momentum Predictor Eng-3238 | Attention networks / Transformer encoders / Stock alpha generation | 3643 | 849 | No |
| 1484 | Stochastic Scholarly Stock Momentum Predictor Eng-3718 | Attention networks / Transformer encoders / Stock alpha generation | 3663 | 868 | No |
| 1495 | Stochastic Scholarly Stock Momentum Predictor Eng-4198 | Attention networks / Transformer encoders / Stock alpha generation | 3683 | 887 | No |
| 1506 | Stochastic Scholarly Stock Momentum Predictor Eng-4678 | Attention networks / Transformer encoders / Stock alpha generation | 3703 | 906 | No |
| 1517 | Stochastic Scholarly Stock Momentum Predictor Eng-5158 | Attention networks / Transformer encoders / Stock alpha generation | 3723 | 925 | No |
| 1528 | Stochastic Scholarly Stock Momentum Predictor Eng-5638 | Attention networks / Transformer encoders / Stock alpha generation | 3743 | 944 | No |
| 1731 | Stochastic Scholarly Stock Momentum Predictor Ref-86 | Quantum machine learning / Variational circuits / Index prediction | 13915 | 13509 | No |
| 1775 | Stochastic Scholarly Stock Momentum Predictor Ref-470 | Neural operators / Deep operator networks / ETF rotation | 4671 | 2171 | No |
| 1786 | Stochastic Scholarly Stock Momentum Predictor Ref-566 | Quantum machine learning / Variational circuits / Index prediction | 13923 | 13513 | No |
| 1830 | Stochastic Scholarly Stock Momentum Predictor Ref-950 | Neural operators / Deep operator networks / ETF rotation | 4698 | 2196 | No |
| 2487 | Stochastic Scholarly Stock Momentum Predictor Eng-70 | Neural operators / Deep operator networks / ETF rotation | 3511 | 723 | No |
| 2498 | Stochastic Scholarly Stock Momentum Predictor Eng-166 | Quantum machine learning / Variational circuits / Index prediction | 11682 | 1758 | No |
| 2542 | Stochastic Scholarly Stock Momentum Predictor Eng-550 | Neural operators / Deep operator networks / ETF rotation | 3531 | 742 | No |
| 2553 | Stochastic Scholarly Stock Momentum Predictor Eng-646 | Quantum machine learning / Variational circuits / Index prediction | 11707 | 1762 | No |
| 2597 | Stochastic Scholarly Stock Momentum Predictor Eng-1030 | Neural operators / Deep operator networks / ETF rotation | 3551 | 761 | No |
| 2608 | Stochastic Scholarly Stock Momentum Predictor Eng-1126 | Quantum machine learning / Variational circuits / Index prediction | 11732 | 1766 | No |
| 2652 | Stochastic Scholarly Stock Momentum Predictor Eng-1510 | Neural operators / Deep operator networks / ETF rotation | 3571 | 780 | No |
| 2663 | Stochastic Scholarly Stock Momentum Predictor Eng-1606 | Quantum machine learning / Variational circuits / Index prediction | 11757 | 1770 | No |
| 2707 | Stochastic Scholarly Stock Momentum Predictor Eng-1990 | Neural operators / Deep operator networks / ETF rotation | 3591 | 799 | No |
| 2718 | Stochastic Scholarly Stock Momentum Predictor Eng-2086 | Quantum machine learning / Variational circuits / Index prediction | 11782 | 1774 | No |
| 2762 | Stochastic Scholarly Stock Momentum Predictor Eng-2470 | Neural operators / Deep operator networks / ETF rotation | 3611 | 818 | No |
| 2773 | Stochastic Scholarly Stock Momentum Predictor Eng-2566 | Quantum machine learning / Variational circuits / Index prediction | 11807 | 1778 | No |
| 2817 | Stochastic Scholarly Stock Momentum Predictor Eng-2950 | Neural operators / Deep operator networks / ETF rotation | 3631 | 837 | No |
| 2828 | Stochastic Scholarly Stock Momentum Predictor Eng-3046 | Quantum machine learning / Variational circuits / Index prediction | 11832 | 1782 | No |
| 2872 | Stochastic Scholarly Stock Momentum Predictor Eng-3430 | Neural operators / Deep operator networks / ETF rotation | 3651 | 856 | No |
| 2883 | Stochastic Scholarly Stock Momentum Predictor Eng-3526 | Quantum machine learning / Variational circuits / Index prediction | 11857 | 1786 | No |
| 2927 | Stochastic Scholarly Stock Momentum Predictor Eng-3910 | Neural operators / Deep operator networks / ETF rotation | 3671 | 875 | No |
| 2938 | Stochastic Scholarly Stock Momentum Predictor Eng-4006 | Quantum machine learning / Variational circuits / Index prediction | 11882 | 1790 | No |
| 2982 | Stochastic Scholarly Stock Momentum Predictor Eng-4390 | Neural operators / Deep operator networks / ETF rotation | 3691 | 894 | No |
| 2993 | Stochastic Scholarly Stock Momentum Predictor Eng-4486 | Quantum machine learning / Variational circuits / Index prediction | 11907 | 1794 | No |
| 3037 | Stochastic Scholarly Stock Momentum Predictor Eng-4870 | Neural operators / Deep operator networks / ETF rotation | 3711 | 913 | No |
| 3048 | Stochastic Scholarly Stock Momentum Predictor Eng-4966 | Quantum machine learning / Variational circuits / Index prediction | 11932 | 1798 | No |
| 3092 | Stochastic Scholarly Stock Momentum Predictor Eng-5350 | Neural operators / Deep operator networks / ETF rotation | 3731 | 932 | No |
| 3103 | Stochastic Scholarly Stock Momentum Predictor Eng-5446 | Quantum machine learning / Variational circuits / Index prediction | 11957 | 1802 | No |
| 3147 | Stochastic Scholarly Stock Momentum Predictor Eng-5830 | Neural operators / Deep operator networks / ETF rotation | 3751 | 951 | No |
| 3158 | Stochastic Scholarly Stock Momentum Predictor Eng-5926 | Quantum machine learning / Variational circuits / Index prediction | 11982 | 1806 | No |
