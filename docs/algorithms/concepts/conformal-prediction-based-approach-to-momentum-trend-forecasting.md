---
name: conformal-prediction-based-approach-to-momentum-trend-forecasting
title: Conformal-prediction-based approach to momentum/trend forecasting
description: >-
  Concept page for ranked-list rows that wrap a trend forecast in conformal prediction
  intervals and trade only when the interval excludes zero, or size by its width; adaptive
  conformal inference keeps coverage under distribution shift. It quantifies a forecast's
  uncertainty, it does not create the forecast. Reach for it as a sizing wrapper around a trend
  or ML forecast; research code (`adaptive_conformal_positions`) and the `rk295_conformal` sizer
  exist. Needs daily closes and a forecaster.
kind: concept
rank: 442
family: Momentum / trend forecasting
roles: [sizer, signal, forecaster]
inputs: [ohlcv_daily, trained_model]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, bond_etfs, commodity_etfs, individual_stocks]
project_fit: candidate
implemented: research
strategy_ids: [rk295_conformal]
code: [research.catalog.concepts:adaptive_conformal_positions, research.strategies.position_sizing:conformal_long_size]
related: [RK295, RK127, RK132, RK99, V13, RK1]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Conformal-prediction-based approach to momentum/trend forecasting

**Concept page** · shared by **62** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(25 of them in ranks 426–700; best-ranked member #442) ·
researched 2026-10-29 · revised 2026-12-03

## At a glance

The member rows carry no executable rule, so this page researches the task with the method: wrap a trend
forecast in conformal prediction intervals, which have distribution-free coverage, and trade only when the
interval excludes zero or size by its width. For time series, adaptive conformal inference keeps coverage
under distribution shift and was robust on stock-volatility forecasting (Gibbs & Candès 2021, 2024). It needs
daily closes and a forecaster. `concepts.adaptive_conformal_positions` is research code; the conformal lot
sizer `rk295_conformal` (RK295) is built, unmeasured. Verdict: candidate as a sizing wrapper; the caveat is
that it only bounds the forecast's uncertainty, and the forecasts here show no direction skill.

## What this page covers

The CSV rates every member *low confidence, reconstructed from the title*; this page researches what the
members share: trend forecasting wrapped in conformal intervals.

## The task and its methods

```text
forecast f_t of the next return (any trend model); residuals on a trailing calibration window
adaptive conformal: alpha_(t+1) = alpha_t + gamma (alpha - err_t); interval [f_t - q_t, f_t + q_t]
position: long only if the lower bound > 0; size by 1 / interval width (capped)
```

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | forecast and residuals (required) | calibration strictly before t | present | — |
| A forecaster | `trained_model` | f_t | walk-forward | present (`research/ml/`) | — |

## How it influences the outcome

* **Channel:** size (`sizer`) or exposure timing (`signal`) from an interval `forecaster`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Conformal lot sizer | `strategy_id: rk295_conformal` | allowed | built, unmeasured |
| Adaptive conformal trend positions | `concepts.adaptive_conformal_positions` | allowed | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any forecast target | coverage under shift | published (Gibbs & Candès 2024) | in scope |

## Evidence

### For

* **Gibbs & Candès (2021, NeurIPS; 2024, *JMLR* 25)**: adaptive conformal inference retunes interval width
  online; robust to real shifts in stock-volatility and COVID-19 forecasting. (Abstracts.)
* The trend effect itself (MOP 2012; Hurst et al. 2017; RK1).

### Against, and what it means here

* **Daniel & Moskowitz (2016)**: momentum crashes. (Abstract.)
* An interval around a weak forecast is just volatility sizing.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; see RK295.

## Influence ranking

Unrated.

## Failure modes

1. **Zero-skill inner forecast.**

## Related and equivalent algorithms

* [Conformal Wrapper](../conformal-prediction-uncertainty-wrapper-cp-mapie.md) (RK295),
  [Conformal Alpha Stacking](../conformal-prediction-risk-bounded-alpha-stacking.md) (RK127),
  [Conformal Allocation](../conformal-risk-bounded-dynamic-portfolio-allocation.md) (RK132),
  [Conformally Constrained Risk Parity](../conformally-constrained-risk-parity-portfolio.md) (RK99).

## Open questions

* See RK295.

## References

Full texts could not be opened from the research environment; each item says what was checked. Not
re-searched in the 2026-12-03 revision.

* Gibbs, I., Candès, E. (2024). "Conformal Inference for Online Prediction with Arbitrary Distribution
  Shifts." *JMLR* 25. <https://arxiv.org/abs/2208.08401>. Abstract.
* Moskowitz, T. J., Ooi, Y. H., Pedersen, L. H. (2012). "Time series momentum." *JFE* 104(2). Standard
  reference.
* Daniel, K., Moskowitz, T. J. (2016). "Momentum crashes." *JFE* 122(2), 221–247. Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 442 | Conformal Scholarly Stock Momentum Predictor Sys-82 | Robust optimization / Distributionally robust CVaR / Index tracking | 8327 | 10557 | No |
| 447 | Conformal Scholarly Stock Momentum Predictor Sys-562 | Robust optimization / Distributionally robust CVaR / Index tracking | 8367 | 10561 | No |
| 452 | Conformal Scholarly Stock Momentum Predictor Sys-1042 | Robust optimization / Distributionally robust CVaR / Index tracking | 8407 | 10565 | No |
| 457 | Conformal Scholarly Stock Momentum Predictor Sys-1522 | Robust optimization / Distributionally robust CVaR / Index tracking | 8447 | 10569 | No |
| 464 | Conformal Scholarly Stock Momentum Predictor Mod-142 | Robust optimization / Distributionally robust CVaR / Index tracking | 8499 | 10574 | No |
| 470 | Conformal Scholarly Stock Momentum Predictor Mod-622 | Robust optimization / Distributionally robust CVaR / Index tracking | 8537 | 10578 | No |
| 476 | Conformal Scholarly Stock Momentum Predictor Mod-1102 | Robust optimization / Distributionally robust CVaR / Index tracking | 8575 | 10582 | No |
| 482 | Conformal Scholarly Stock Momentum Predictor Mod-1582 | Robust optimization / Distributionally robust CVaR / Index tracking | 8613 | 10586 | No |
| 488 | Conformal Scholarly Stock Momentum Predictor Mod-2062 | Robust optimization / Distributionally robust CVaR / Index tracking | 8651 | 10590 | No |
| 494 | Conformal Scholarly Stock Momentum Predictor Mod-2542 | Robust optimization / Distributionally robust CVaR / Index tracking | 8689 | 10594 | No |
| 500 | Conformal Scholarly Stock Momentum Predictor Mod-3022 | Robust optimization / Distributionally robust CVaR / Index tracking | 8727 | 10598 | No |
| 506 | Conformal Scholarly Stock Momentum Predictor Mod-3502 | Robust optimization / Distributionally robust CVaR / Index tracking | 8765 | 10602 | No |
| 512 | Conformal Scholarly Stock Momentum Predictor Mod-3982 | Robust optimization / Distributionally robust CVaR / Index tracking | 8803 | 10606 | No |
| 612 | Conformal Scholarly Stock Momentum Predictor Sys-274 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2218 | 495 | No |
| 614 | Conformal Scholarly Stock Momentum Predictor Sys-754 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2265 | 514 | No |
| 616 | Conformal Scholarly Stock Momentum Predictor Sys-1234 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2312 | 533 | No |
| 618 | Conformal Scholarly Stock Momentum Predictor Sys-1714 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2359 | 552 | No |
| 621 | Conformal Scholarly Stock Momentum Predictor Mod-334 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2416 | 576 | No |
| 623 | Conformal Scholarly Stock Momentum Predictor Mod-814 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2455 | 595 | No |
| 625 | Conformal Scholarly Stock Momentum Predictor Mod-1294 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2494 | 614 | No |
| 627 | Conformal Scholarly Stock Momentum Predictor Mod-1774 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2533 | 633 | No |
| 629 | Conformal Scholarly Stock Momentum Predictor Mod-2254 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2572 | 652 | No |
| 631 | Conformal Scholarly Stock Momentum Predictor Mod-2734 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2611 | 671 | No |
| 633 | Conformal Scholarly Stock Momentum Predictor Mod-3214 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2650 | 690 | No |
| 635 | Conformal Scholarly Stock Momentum Predictor Mod-3694 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 2689 | 709 | No |
| 1226 | Conformal Scholarly Stock Momentum Predictor Sys-178 | Attention networks / Transformer encoders / Stock alpha generation | 3251 | 492 | No |
| 1243 | Conformal Scholarly Stock Momentum Predictor Sys-658 | Attention networks / Transformer encoders / Stock alpha generation | 3275 | 511 | No |
| 1260 | Conformal Scholarly Stock Momentum Predictor Sys-1138 | Attention networks / Transformer encoders / Stock alpha generation | 3299 | 530 | No |
| 1277 | Conformal Scholarly Stock Momentum Predictor Sys-1618 | Attention networks / Transformer encoders / Stock alpha generation | 3323 | 549 | No |
| 1297 | Conformal Scholarly Stock Momentum Predictor Mod-238 | Attention networks / Transformer encoders / Stock alpha generation | 3352 | 573 | No |
| 1310 | Conformal Scholarly Stock Momentum Predictor Mod-718 | Attention networks / Transformer encoders / Stock alpha generation | 3372 | 592 | No |
| 1323 | Conformal Scholarly Stock Momentum Predictor Mod-1198 | Attention networks / Transformer encoders / Stock alpha generation | 3392 | 611 | No |
| 1336 | Conformal Scholarly Stock Momentum Predictor Mod-1678 | Attention networks / Transformer encoders / Stock alpha generation | 3412 | 630 | No |
| 1349 | Conformal Scholarly Stock Momentum Predictor Mod-2158 | Attention networks / Transformer encoders / Stock alpha generation | 3432 | 649 | No |
| 1362 | Conformal Scholarly Stock Momentum Predictor Mod-2638 | Attention networks / Transformer encoders / Stock alpha generation | 3452 | 668 | No |
| 1375 | Conformal Scholarly Stock Momentum Predictor Mod-3118 | Attention networks / Transformer encoders / Stock alpha generation | 3472 | 687 | No |
| 1388 | Conformal Scholarly Stock Momentum Predictor Mod-3598 | Attention networks / Transformer encoders / Stock alpha generation | 3492 | 706 | No |
| 1876 | Conformal Scholarly Stock Momentum Predictor Sys-370 | Neural operators / Deep operator networks / ETF rotation | 3261 | 499 | No |
| 1884 | Conformal Scholarly Stock Momentum Predictor Sys-466 | Quantum machine learning / Variational circuits / Index prediction | 11362 | 1711 | No |
| 1925 | Conformal Scholarly Stock Momentum Predictor Sys-850 | Neural operators / Deep operator networks / ETF rotation | 3285 | 518 | No |
| 1933 | Conformal Scholarly Stock Momentum Predictor Sys-946 | Quantum machine learning / Variational circuits / Index prediction | 11388 | 1715 | No |
| 1974 | Conformal Scholarly Stock Momentum Predictor Sys-1330 | Neural operators / Deep operator networks / ETF rotation | 3309 | 537 | No |
| 1982 | Conformal Scholarly Stock Momentum Predictor Sys-1426 | Quantum machine learning / Variational circuits / Index prediction | 11414 | 1719 | No |
| 2023 | Conformal Scholarly Stock Momentum Predictor Sys-1810 | Neural operators / Deep operator networks / ETF rotation | 3333 | 556 | No |
| 2031 | Conformal Scholarly Stock Momentum Predictor Sys-1906 | Quantum machine learning / Variational circuits / Index prediction | 11440 | 1723 | No |
| 2046 | Conformal Scholarly Stock Momentum Predictor Mod-46 | Quantum machine learning / Variational circuits / Index prediction | 11449 | 1724 | No |
| 2086 | Conformal Scholarly Stock Momentum Predictor Mod-430 | Neural operators / Deep operator networks / ETF rotation | 3360 | 580 | No |
| 2099 | Conformal Scholarly Stock Momentum Predictor Mod-526 | Quantum machine learning / Variational circuits / Index prediction | 11476 | 1728 | No |
| 2139 | Conformal Scholarly Stock Momentum Predictor Mod-910 | Neural operators / Deep operator networks / ETF rotation | 3380 | 599 | No |
| 2152 | Conformal Scholarly Stock Momentum Predictor Mod-1006 | Quantum machine learning / Variational circuits / Index prediction | 11503 | 1732 | No |
| 2192 | Conformal Scholarly Stock Momentum Predictor Mod-1390 | Neural operators / Deep operator networks / ETF rotation | 3400 | 618 | No |
| 2205 | Conformal Scholarly Stock Momentum Predictor Mod-1486 | Quantum machine learning / Variational circuits / Index prediction | 11530 | 1736 | No |
| 2245 | Conformal Scholarly Stock Momentum Predictor Mod-1870 | Neural operators / Deep operator networks / ETF rotation | 3420 | 637 | No |
| 2258 | Conformal Scholarly Stock Momentum Predictor Mod-1966 | Quantum machine learning / Variational circuits / Index prediction | 11557 | 1740 | No |
| 2298 | Conformal Scholarly Stock Momentum Predictor Mod-2350 | Neural operators / Deep operator networks / ETF rotation | 3440 | 656 | No |
| 2311 | Conformal Scholarly Stock Momentum Predictor Mod-2446 | Quantum machine learning / Variational circuits / Index prediction | 11584 | 1744 | No |
| 2351 | Conformal Scholarly Stock Momentum Predictor Mod-2830 | Neural operators / Deep operator networks / ETF rotation | 3460 | 675 | No |
| 2364 | Conformal Scholarly Stock Momentum Predictor Mod-2926 | Quantum machine learning / Variational circuits / Index prediction | 11611 | 1748 | No |
| 2404 | Conformal Scholarly Stock Momentum Predictor Mod-3310 | Neural operators / Deep operator networks / ETF rotation | 3480 | 694 | No |
| 2417 | Conformal Scholarly Stock Momentum Predictor Mod-3406 | Quantum machine learning / Variational circuits / Index prediction | 11638 | 1752 | No |
| 2457 | Conformal Scholarly Stock Momentum Predictor Mod-3790 | Neural operators / Deep operator networks / ETF rotation | 3500 | 713 | No |
| 2470 | Conformal Scholarly Stock Momentum Predictor Mod-3886 | Quantum machine learning / Variational circuits / Index prediction | 11665 | 1756 | No |
