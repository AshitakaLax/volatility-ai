---
name: bayesian-approach-to-momentum-trend-forecasting
title: Bayesian approach to momentum/trend forecasting
description: >-
  Concept page for ranked-list rows that estimate the trend with a Bayesian model (a prior on
  drift updated by returns) and trade the posterior. Built as a long-or-cash exposure book
  (`catalog_exposure:bayesian_drift`: long while P(drift > 0) from a discounted
  Normal-inverse-gamma posterior exceeds 0.6), unmeasured. No study shows an explicitly Bayesian
  trend forecast beating simple momentum; direction regimes measured poorly on the TQQQ grid.
  Needs daily closes.
kind: concept
rank: 590
family: Momentum / trend forecasting
roles: [signal, regime_filter, forecaster]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, bond_etfs, commodity_etfs, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [catalog_exposure:bayesian_drift]
code: [research.catalog.concepts:bayesian_drift]
related: [RK1, RK2, RK73, RK104]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Bayesian approach to momentum/trend forecasting

**Concept page** · shared by **5** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(5 of them in ranks 426–700; best-ranked member #590) ·
researched 2026-10-29 · revised 2026-12-03

## At a glance

The member rows carry no executable rule, so this page researches the task with the method: estimate the
trend with a Bayesian model (a prior on drift updated by returns, as a Kalman filter does for a
linear-Gaussian state) and trade the posterior. The Kalman filter is one of the trend filters Bruder et al.
(2011) review; no study was found showing an explicitly Bayesian trend forecast beating simple momentum. It
needs daily closes. It is built as `catalog_exposure:bayesian_drift` (long while P(drift > 0) from a
discounted Normal-inverse-gamma posterior exceeds 0.6; prior strength 20, discount 0.99), unmeasured. Verdict:
candidate; a smoothed TSMOM with a confidence threshold, with the same L1 caveat as every direction regime.

## What this page covers

The CSV rates every member *low confidence, reconstructed from the title*; this page researches what the
members share: Bayesian trend estimation.

## The task and its methods

```text
returns r_t ~ N(mu, sigma^2); Normal-inverse-gamma prior on (mu, sigma^2), discounted by delta each step
posterior P(mu > 0 | r_1..t); long while it exceeds a threshold
```

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | returns (required) | sessions before D | present | — |

## How it influences the outcome

* **Channel:** exposure timing (`signal`, `regime_filter`) from a posterior `forecaster`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-or-cash exposure book | `catalog_exposure`, `catalog_signal: bayesian_drift` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| trend-persistent markets | as TSMOM | mechanism (RK1's evidence) | in scope |

## Evidence

### For

* **Bruder, Dao, Richard & Roncalli (2011)**: Kalman filters among the reviewed trend estimators.
  (Abstract.)
* The trend effect (MOP 2012; Hurst et al. 2017).

### Against, and what it means here

* No study of Bayesian trend forecasts beating momentum.
* **Daniel & Moskowitz (2016)**: momentum crashes. (Abstract.)

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; pre-register `exposure` mode with the defaults on the core spread against RK1.

## Influence ranking

Unrated.

## Failure modes

1. **Slow posterior** at turns with a high discount factor.

## Related and equivalent algorithms

* [Time-Series Momentum](../time-series-momentum-tsmom.md) (RK1), [Kalman Hedge Pairs](../kalman-filter-dynamic-hedge-pairs.md)
  (RK73), [Bayesian Online Changepoint](../bayesian-online-changepoint-regime-gate.md) (RK104).

## Open questions

* Does the confidence threshold cut TSMOM's whipsaw?

## References

Full texts could not be opened from the research environment; each item says what was checked. Not
re-searched in the 2026-12-03 revision.

* Bruder, B., Dao, T.-L., Richard, J.-C., Roncalli, T. (2011). "Trend Filtering Methods for Momentum
  Strategies." Lyxor. SSRN 2289097. Abstract.
* Moskowitz, T. J., Ooi, Y. H., Pedersen, L. H. (2012). "Time series momentum." *JFE* 104(2). Standard
  reference.
* Daniel, K., Moskowitz, T. J. (2016). "Momentum crashes." *JFE* 122(2), 221–247. Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 590 | Bayesian Scholarly Stock Momentum Predictor Alpha-14 | Vine copulas / Regularized trees / Multi-factor stock allocation | 1001 | 2776 | No |
| 593 | Bayesian Scholarly Stock Momentum Predictor Alpha-114 | Vine copulas / Regularized trees / Multi-factor stock allocation | 1012 | 444 | No |
| 596 | Bayesian Scholarly Stock Momentum Predictor Alpha-214 | Vine copulas / Regularized trees / Multi-factor stock allocation | 2099 | 449 | No |
| 599 | Bayesian Scholarly Stock Momentum Predictor Alpha-314 | Vine copulas / Regularized trees / Multi-factor stock allocation | 1030 | 2786 | No |
| 602 | Bayesian Scholarly Stock Momentum Predictor Alpha-414 | Vine copulas / Regularized trees / Multi-factor stock allocation | 1041 | 458 | No |
