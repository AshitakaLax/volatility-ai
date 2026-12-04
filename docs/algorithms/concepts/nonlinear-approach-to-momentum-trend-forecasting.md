---
name: nonlinear-approach-to-momentum-trend-forecasting
title: Nonlinear approach to momentum/trend forecasting
description: >-
  Concept page for ranked-list rows that forecast trends with nonlinear models or filters (kernel
  regression, neural networks) rather than moving averages. The trend-filter review finds modest
  gains over linear filters, and ML versions have not beaten simple momentum reliably. The
  catalog's kernel forecast is research code, left out of the exposure book because it trains
  on future-labelled data. Reference only; needs daily closes and a trained model.
kind: concept
rank: 674
family: Momentum / trend forecasting
roles: [signal, forecaster]
inputs: [ohlcv_daily, trained_model]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, bond_etfs, commodity_etfs, individual_stocks, stock_universe]
project_fit: reference_only
implemented: research
strategy_ids: []
code: [research.catalog.concepts:kernel_trend_forecast]
related: [RK1, RK290, RK291, RK292]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Nonlinear approach to momentum/trend forecasting

**Concept page** · shared by **4** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(2 of them in ranks 426–700; best-ranked member #674) ·
researched 2026-10-29 · revised 2026-12-03

## At a glance

The member rows carry no executable rule, so this page researches the task with the method: forecast trends
with nonlinear models or filters rather than moving averages. Bruder et al.'s (2011) review covers nonlinear
estimators alongside linear ones with modest gains, and machine-learning versions have not beaten simple
momentum reliably (Fischer & Krauss 2018: an LSTM's picks were largely short-term reversal; RK292, ledger
only). It needs daily closes and a trained model. `concepts.kernel_trend_forecast` is research code, left out
of `catalog_exposure` because it needs a training split with labels from the future. Verdict: reference only;
the repository's learned forecasters show no direction skill (TFT, Chronos-2).

## What this page covers

The CSV rates every member *low confidence, reconstructed from the title*; this page researches what the
members share: nonlinear trend forecasting.

## The task and its methods

```text
kernel regression (or a neural net) of the next h-day return on lagged returns, fitted on a training split
long while the forecast is positive
```

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | features and labels (required) | labels only inside training windows | present | — |
| A model | `trained_model` | the forecast | walk-forward | research code | — |

## How it influences the outcome

* **Channel:** a trend `forecaster` used as a `signal`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Kernel trend forecast | `concepts.kernel_trend_forecast` | allowed | research code (not causal as written for the exposure book) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any | modest gains at best | published (Bruder et al. 2011) | in scope |

## Evidence

### For

* **Bruder, Dao, Richard & Roncalli (2011)**: nonlinear estimators reviewed beside linear ones. (Abstract.)

### Against, and what it means here

* **Fischer & Krauss (2018)**: LSTM picks largely short-term reversal (RK292). (Ledger.)
* Forecasts here see spread, not direction ([tft-composite.md](../../research/tft-composite.md)).

### What this repository has measured

TFT and Chronos-2 forecasts: no direction skill (README lessons).

## Evaluation

Not evaluated; not a candidate.

## Influence ranking

Unrated.

## Failure modes

1. **Overfitting** nonlinear models.

## Related and equivalent algorithms

* [Time-Series Momentum](../time-series-momentum-tsmom.md) (RK1), [Random Forest](../random-forest-return-classification.md)
  (RK290), [Gradient-Boosted Trees](../gradient-boosted-trees-return-prediction.md) (RK291); RK292 (LSTM, ledger only).

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was checked. Not
re-searched in the 2026-12-03 revision.

* Bruder, B., Dao, T.-L., Richard, J.-C., Roncalli, T. (2011). "Trend Filtering Methods for Momentum
  Strategies." Lyxor. SSRN 2289097. Abstract.
* Fischer, T., Krauss, C. (2018). Via ledger RK292; not re-checked.
* Moskowitz, T. J., Ooi, Y. H., Pedersen, L. H. (2012). "Time series momentum." *JFE* 104(2). Standard
  reference.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 674 | Non-Linear Scholarly Trend-Following ETF System MK-35 | Neural SDEs / Robust statistics / Stock options hedging | 10374 | 8381 | No |
| 676 | Non-Linear Scholarly Trend-Following ETF System MK-95 | Neural SDEs / Robust statistics / Stock options hedging | 10375 | 8384 | No |
| 1612 | Non-Linear Scholarly Trend-Following ETF System Ver-10 | Neural operators / Continuous normalizing flows / ETF rotation | 7620 | 2854 | No |
| 1636 | Non-Linear Scholarly Trend-Following ETF System Ver-110 | Neural operators / Continuous normalizing flows / ETF rotation | 9266 | 7567 | No |
