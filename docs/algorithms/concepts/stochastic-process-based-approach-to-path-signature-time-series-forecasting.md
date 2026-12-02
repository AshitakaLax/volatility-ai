---
name: stochastic-process-based-approach-to-path-signature-time-series-forecasting
title: Stochastic-process-based approach to path-signature time-series forecasting
description: >-
  Encode the ordered evolution of market data with path-signature features and forecast
  a target from them. The stochastic-process version models the quantity as a diffusion,
  jump or mean-reverting process and acts on the fitted parameters.
kind: concept
rank: 1761
family: Path-signature time-series forecasting
roles: [forecaster]
inputs: [ohlcv_daily, stock_universe]
timeframe: daily
asset_classes: [index_etfs, individual_stocks, stock_universe, bond_etfs, commodity_etfs]
project_fit: not_useful
implemented: "no"
strategy_ids: []
code: []
related: [RK328]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Stochastic-process-based approach to path-signature time-series forecasting

**Concept page** · shared by **73** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #1,761) ·
researched 2026-10-30

| | |
|---|---|
| Task | Path-signature time-series forecasting |
| Method | Stochastic-process model (diffusion, jumps, mean reversion) |
| Fit with this project | ⛔ not useful · out of scope or without evidence |
| Useful for volatility-ai | **Not useful.** Signature forecasting has no out-of-sample trading evidence; a better method word does not fix that. |
| Implemented in volatility-ai | Signatures are research code (`point_processes`, `cross_section`). |
| Evidence | Unable to find more details (no study of this method on this task) |
| Related ledger entries | RK328 |

## What this page covers

The CSV rates every member *Low confidence — reconstructed from the
algorithm title; executable rules and source support are not
established.* The member names (for example "Stochastic Scholarly Tensor
Signature Predictor Ref-342") combine a method word, "Scholarly", a task
and a serial number, and the rows' references are software libraries or
papers the CSV's own review calls unrelated. There is no specific
algorithm behind each name to research, so this page researches what the
members share: the task, done with the method.

## In one paragraph

Encode the ordered evolution of market data with path-signature features
and forecast a target from them. The stochastic-process version models
the quantity as a diffusion, jump or mean-reverting process and acts on
the fitted parameters. I found no study of this method on this task.

## The CSV's description

Proposed stochastic-process-based approach to path-signature time-series
forecasting: Encode the ordered evolution of multivariate market data
with path-signature features and use them to forecast a defined target;
the asset, horizon, and conversion of forecasts into trades remain
unspecified. This is a concept-level interpretation of the title, not a
complete trading specification: the exact model inputs/target,
calibration, entry/exit or rebalance rules, and position sizing are not
fully defined here.

## Evidence

* **Futter, Horvath & Wiese (2023):** positions linear in the signature
  have an explicit mean-variance solution (see RK328); a construction,
  not an out-of-sample trading result.

## Against, and failure modes

* Signature features grow fast with depth and dimension; no
  out-of-sample trading result found.
* A fitted process is only as good as its specification, and its
  parameters drift between regimes.

## Fit with volatility-ai

No trading evidence; the signature code exists only as a reference
(RK328).

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Futter, O., Horvath, B., Wiese, M. (2023). "Signature Trading." See
  RK328.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 1761 | Stochastic Scholarly Tensor Signature Predictor Ref-342 | Robust optimization / Distributionally robust CVaR / Index tracking | 1072 | 1032 | No |
| 1816 | Stochastic Scholarly Tensor Signature Predictor Ref-822 | Robust optimization / Distributionally robust CVaR / Index tracking | 1106 | 1067 | No |
| 2492 | Stochastic Scholarly Tensor Signature Predictor Eng-102 | Robust optimization / Distributionally robust CVaR / Index tracking | 1506 | 1386 | No |
| 2547 | Stochastic Scholarly Tensor Signature Predictor Eng-582 | Robust optimization / Distributionally robust CVaR / Index tracking | 1536 | 1412 | No |
| 2602 | Stochastic Scholarly Tensor Signature Predictor Eng-1062 | Robust optimization / Distributionally robust CVaR / Index tracking | 1566 | 1438 | No |
| 2657 | Stochastic Scholarly Tensor Signature Predictor Eng-1542 | Robust optimization / Distributionally robust CVaR / Index tracking | 1596 | 1464 | No |
| 2712 | Stochastic Scholarly Tensor Signature Predictor Eng-2022 | Robust optimization / Distributionally robust CVaR / Index tracking | 1626 | 1490 | No |
| 2767 | Stochastic Scholarly Tensor Signature Predictor Eng-2502 | Robust optimization / Distributionally robust CVaR / Index tracking | 1656 | 1516 | No |
| 2822 | Stochastic Scholarly Tensor Signature Predictor Eng-2982 | Robust optimization / Distributionally robust CVaR / Index tracking | 1686 | 1542 | No |
| 2877 | Stochastic Scholarly Tensor Signature Predictor Eng-3462 | Robust optimization / Distributionally robust CVaR / Index tracking | 1716 | 1568 | No |
| 2932 | Stochastic Scholarly Tensor Signature Predictor Eng-3942 | Robust optimization / Distributionally robust CVaR / Index tracking | 1746 | 1594 | No |
| 2987 | Stochastic Scholarly Tensor Signature Predictor Eng-4422 | Robust optimization / Distributionally robust CVaR / Index tracking | 1776 | 1620 | No |
| 3042 | Stochastic Scholarly Tensor Signature Predictor Eng-4902 | Robust optimization / Distributionally robust CVaR / Index tracking | 1806 | 1646 | No |
| 3097 | Stochastic Scholarly Tensor Signature Predictor Eng-5382 | Robust optimization / Distributionally robust CVaR / Index tracking | 1836 | 1672 | No |
| 3152 | Stochastic Scholarly Tensor Signature Predictor Eng-5862 | Robust optimization / Distributionally robust CVaR / Index tracking | 1866 | 1698 | No |
| 3178 | Stochastic Scholarly Tensor Signature Predictor Ref-54 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1053 | 3025 | No |
| 3194 | Stochastic Scholarly Tensor Signature Predictor Ref-534 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1087 | 3142 | No |
| 3462 | Stochastic Scholarly Tensor Signature Predictor Eng-294 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1518 | 4502 | No |
| 3478 | Stochastic Scholarly Tensor Signature Predictor Eng-774 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1548 | 4595 | No |
| 3494 | Stochastic Scholarly Tensor Signature Predictor Eng-1254 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1578 | 4688 | No |
| 3510 | Stochastic Scholarly Tensor Signature Predictor Eng-1734 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1608 | 4781 | No |
| 3526 | Stochastic Scholarly Tensor Signature Predictor Eng-2214 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1638 | 4874 | No |
| 3542 | Stochastic Scholarly Tensor Signature Predictor Eng-2694 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1668 | 4967 | No |
| 3558 | Stochastic Scholarly Tensor Signature Predictor Eng-3174 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1698 | 5060 | No |
| 3574 | Stochastic Scholarly Tensor Signature Predictor Eng-3654 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1728 | 5153 | No |
| 3590 | Stochastic Scholarly Tensor Signature Predictor Eng-4134 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1758 | 5246 | No |
| 3606 | Stochastic Scholarly Tensor Signature Predictor Eng-4614 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1788 | 5339 | No |
| 3622 | Stochastic Scholarly Tensor Signature Predictor Eng-5094 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1818 | 5432 | No |
| 3638 | Stochastic Scholarly Tensor Signature Predictor Eng-5574 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 1848 | 5525 | No |
| 7483 | Stochastic Scholarly Tensor Signature Predictor Ref-438 | Attention networks / Transformer encoders / Stock alpha generation | 3224 | 6553 | No |
| 7517 | Stochastic Scholarly Tensor Signature Predictor Ref-918 | Attention networks / Transformer encoders / Stock alpha generation | 3240 | 6579 | No |
| 7930 | Stochastic Scholarly Tensor Signature Predictor Eng-198 | Attention networks / Transformer encoders / Stock alpha generation | 3517 | 7033 | No |
| 7964 | Stochastic Scholarly Tensor Signature Predictor Eng-678 | Attention networks / Transformer encoders / Stock alpha generation | 3537 | 7065 | No |
| 7998 | Stochastic Scholarly Tensor Signature Predictor Eng-1158 | Attention networks / Transformer encoders / Stock alpha generation | 3557 | 7097 | No |
| 8032 | Stochastic Scholarly Tensor Signature Predictor Eng-1638 | Attention networks / Transformer encoders / Stock alpha generation | 3577 | 7129 | No |
| 8066 | Stochastic Scholarly Tensor Signature Predictor Eng-2118 | Attention networks / Transformer encoders / Stock alpha generation | 3597 | 7161 | No |
| 8100 | Stochastic Scholarly Tensor Signature Predictor Eng-2598 | Attention networks / Transformer encoders / Stock alpha generation | 3617 | 7193 | No |
| 8134 | Stochastic Scholarly Tensor Signature Predictor Eng-3078 | Attention networks / Transformer encoders / Stock alpha generation | 3637 | 7225 | No |
| 8168 | Stochastic Scholarly Tensor Signature Predictor Eng-3558 | Attention networks / Transformer encoders / Stock alpha generation | 3657 | 7257 | No |
| 8202 | Stochastic Scholarly Tensor Signature Predictor Eng-4038 | Attention networks / Transformer encoders / Stock alpha generation | 3677 | 7289 | No |
| 8236 | Stochastic Scholarly Tensor Signature Predictor Eng-4518 | Attention networks / Transformer encoders / Stock alpha generation | 3697 | 7321 | No |
| 8270 | Stochastic Scholarly Tensor Signature Predictor Eng-4998 | Attention networks / Transformer encoders / Stock alpha generation | 3717 | 7353 | No |
| 8304 | Stochastic Scholarly Tensor Signature Predictor Eng-5478 | Attention networks / Transformer encoders / Stock alpha generation | 3737 | 7385 | No |
| 8338 | Stochastic Scholarly Tensor Signature Predictor Eng-5958 | Attention networks / Transformer encoders / Stock alpha generation | 3757 | 7417 | No |
| 8734 | Stochastic Scholarly Tensor Signature Predictor Ref-150 | Neural operators / Deep operator networks / ETF rotation | 5831 | 2156 | No |
| 8772 | Stochastic Scholarly Tensor Signature Predictor Ref-246 | Quantum machine learning / Variational circuits / Index prediction | 11298 | 5971 | No |
| 8925 | Stochastic Scholarly Tensor Signature Predictor Ref-630 | Neural operators / Deep operator networks / ETF rotation | 5856 | 2181 | No |
| 8963 | Stochastic Scholarly Tensor Signature Predictor Ref-726 | Quantum machine learning / Variational circuits / Index prediction | 11323 | 5991 | No |
| 11444 | Stochastic Scholarly Tensor Signature Predictor Eng-6 | Quantum machine learning / Variational circuits / Index prediction | 11672 | 6210 | No |
| 11598 | Stochastic Scholarly Tensor Signature Predictor Eng-390 | Neural operators / Deep operator networks / ETF rotation | 6177 | 2489 | No |
| 11635 | Stochastic Scholarly Tensor Signature Predictor Eng-486 | Quantum machine learning / Variational circuits / Index prediction | 11697 | 6231 | No |
| 11789 | Stochastic Scholarly Tensor Signature Predictor Eng-870 | Neural operators / Deep operator networks / ETF rotation | 6199 | 2512 | No |
| 11826 | Stochastic Scholarly Tensor Signature Predictor Eng-966 | Quantum machine learning / Variational circuits / Index prediction | 11722 | 6252 | No |
| 11980 | Stochastic Scholarly Tensor Signature Predictor Eng-1350 | Neural operators / Deep operator networks / ETF rotation | 6221 | 2535 | No |
| 12017 | Stochastic Scholarly Tensor Signature Predictor Eng-1446 | Quantum machine learning / Variational circuits / Index prediction | 11747 | 6273 | No |
| 12171 | Stochastic Scholarly Tensor Signature Predictor Eng-1830 | Neural operators / Deep operator networks / ETF rotation | 6243 | 2558 | No |
| 12208 | Stochastic Scholarly Tensor Signature Predictor Eng-1926 | Quantum machine learning / Variational circuits / Index prediction | 11772 | 6294 | No |
| 12362 | Stochastic Scholarly Tensor Signature Predictor Eng-2310 | Neural operators / Deep operator networks / ETF rotation | 6265 | 2581 | No |
| 12399 | Stochastic Scholarly Tensor Signature Predictor Eng-2406 | Quantum machine learning / Variational circuits / Index prediction | 11797 | 6315 | No |
| 12553 | Stochastic Scholarly Tensor Signature Predictor Eng-2790 | Neural operators / Deep operator networks / ETF rotation | 6287 | 2604 | No |
| 12590 | Stochastic Scholarly Tensor Signature Predictor Eng-2886 | Quantum machine learning / Variational circuits / Index prediction | 11822 | 6336 | No |
| 12744 | Stochastic Scholarly Tensor Signature Predictor Eng-3270 | Neural operators / Deep operator networks / ETF rotation | 6309 | 2627 | No |
| 12781 | Stochastic Scholarly Tensor Signature Predictor Eng-3366 | Quantum machine learning / Variational circuits / Index prediction | 11847 | 6357 | No |
| 12935 | Stochastic Scholarly Tensor Signature Predictor Eng-3750 | Neural operators / Deep operator networks / ETF rotation | 6331 | 2650 | No |
| 12972 | Stochastic Scholarly Tensor Signature Predictor Eng-3846 | Quantum machine learning / Variational circuits / Index prediction | 11872 | 6378 | No |
| 13126 | Stochastic Scholarly Tensor Signature Predictor Eng-4230 | Neural operators / Deep operator networks / ETF rotation | 6353 | 2673 | No |
| 13163 | Stochastic Scholarly Tensor Signature Predictor Eng-4326 | Quantum machine learning / Variational circuits / Index prediction | 11897 | 6399 | No |
| 13317 | Stochastic Scholarly Tensor Signature Predictor Eng-4710 | Neural operators / Deep operator networks / ETF rotation | 6375 | 2696 | No |
| 13354 | Stochastic Scholarly Tensor Signature Predictor Eng-4806 | Quantum machine learning / Variational circuits / Index prediction | 11922 | 6420 | No |
| 13508 | Stochastic Scholarly Tensor Signature Predictor Eng-5190 | Neural operators / Deep operator networks / ETF rotation | 6397 | 2719 | No |
| 13545 | Stochastic Scholarly Tensor Signature Predictor Eng-5286 | Quantum machine learning / Variational circuits / Index prediction | 11947 | 6441 | No |
| 13699 | Stochastic Scholarly Tensor Signature Predictor Eng-5670 | Neural operators / Deep operator networks / ETF rotation | 6419 | 2742 | No |
| 13736 | Stochastic Scholarly Tensor Signature Predictor Eng-5766 | Quantum machine learning / Variational circuits / Index prediction | 11972 | 6462 | No |
