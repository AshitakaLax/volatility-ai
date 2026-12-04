---
name: robust-approach-to-momentum-trend-forecasting
title: Robust approach to momentum/trend forecasting
description: >-
  Concept page for ranked-list rows that estimate momentum with robust statistics (Theil-Sen
  slopes, medians, Huber losses) so single outliers do not flip the signal. Built as a
  long-or-cash exposure book (`catalog_exposure:robust_momentum`: long while the trailing
  Theil-Sen slope is positive), unmeasured. Sensible, but no study compares robust and plain
  momentum out of sample; direction regimes measured poorly on the TQQQ grid. Needs daily
  closes.
kind: concept
rank: 591
family: Momentum / trend forecasting
roles: [signal, regime_filter, forecaster]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, bond_etfs, commodity_etfs, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [catalog_exposure:robust_momentum]
code: [research.catalog.concepts:robust_momentum]
related: [RK1, RK2, RK7]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Robust approach to momentum/trend forecasting

**Concept page** · shared by **7** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(5 of them in ranks 426–700; best-ranked member #591) ·
researched 2026-10-29 · revised 2026-12-03

## At a glance

The member rows carry no executable rule, so this page researches the task with the method: estimate momentum
with robust statistics (medians, Huber losses, rank-based returns) so single outliers do not flip the signal.
No study comparing robust and plain momentum estimators out of sample was found. It needs daily closes. It is
built as `catalog_exposure:robust_momentum` (Theil-Sen slope, or the median return, of the trailing 126
sessions; long while positive), unmeasured. Verdict: candidate, a TSMOM variant; the caveat is L1.

## What this page covers

The CSV rates every member *low confidence, reconstructed from the title*; this page researches what the
members share: robust trend estimation.

## The task and its methods

```text
slope = median over pairs (i < j) of (log p_j - log p_i) / (j - i) on the trailing window (Theil-Sen)
or the median daily return; long while positive
```

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | the slope (required) | sessions before D | present | — |

## How it influences the outcome

* **Channel:** exposure timing (`signal`, `regime_filter`).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-or-cash exposure book | `catalog_exposure`, `catalog_signal: robust_momentum` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| trend-persistent markets | as TSMOM | mechanism | in scope |

## Evidence

### For

* The trend effect (MOP 2012; Hurst et al. 2017; RK1).

### Against, and what it means here

* No robust-versus-plain comparison found.
* **Daniel & Moskowitz (2016)**: momentum crashes. (Abstract.)

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; pre-register beside RK1 in `exposure` mode on the core spread.

## Influence ranking

Unrated.

## Failure modes

1. **Same lag** as plain momentum.

## Related and equivalent algorithms

* [Time-Series Momentum](../time-series-momentum-tsmom.md) (RK1), [Vol-Scaled Trend](../volatility-scaled-trend-following.md)
  (RK2), [Cross-Sectional Momentum](../cross-sectional-momentum.md) (RK7).

## Open questions

* Is a Theil-Sen slope less whipsaw-prone than a 126-session return on TQQQ?

## References

Full texts could not be opened from the research environment; each item says what was checked. Not
re-searched in the 2026-12-03 revision.

* Moskowitz, T. J., Ooi, Y. H., Pedersen, L. H. (2012). "Time series momentum." *JFE* 104(2). Standard
  reference.
* Hurst, B., Ooi, Y. H., Pedersen, L. H. (2017). "A Century of Evidence on Trend-Following Investing." *JPM*.
  Abstract.
* Daniel, K., Moskowitz, T. J. (2016). "Momentum crashes." *JFE* 122(2), 221–247. Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 591 | Robust Scholarly Stock Momentum Predictor Alpha-34 | Vine copulas / Regularized trees / Multi-factor stock allocation | 2081 | 440 | No |
| 594 | Robust Scholarly Stock Momentum Predictor Alpha-134 | Vine copulas / Regularized trees / Multi-factor stock allocation | 1014 | 2779 | No |
| 597 | Robust Scholarly Stock Momentum Predictor Alpha-234 | Vine copulas / Regularized trees / Multi-factor stock allocation | 1023 | 450 | No |
| 600 | Robust Scholarly Stock Momentum Predictor Alpha-334 | Vine copulas / Regularized trees / Multi-factor stock allocation | 2111 | 454 | No |
| 603 | Robust Scholarly Stock Momentum Predictor Alpha-434 | Vine copulas / Regularized trees / Multi-factor stock allocation | 1043 | 2789 | No |
| 1193 | Robust Scholarly Equities Momentum Predictor Ver-79 | Riemannian manifold / Metric optimization / Stock portfolio | 3829 | 433 | No |
| 1197 | Robust Scholarly Equities Momentum Predictor Ver-179 | Riemannian manifold / Metric optimization / Stock portfolio | 2075 | 2774 | No |
