---
name: conformal-prediction-uncertainty-wrapper-cp-mapie
title: Conformal Prediction Uncertainty Wrapper (CP-MAPIE)
description: >-
  Wrap any forecasting model in split conformal prediction: calibrate its errors on held-out
  data and turn each prediction into an interval with finite-sample coverage under
  exchangeability, then trade or size up only when the interval's lower bound clears costs.
  Built as a grid sizer (`rk295_conformal`); the natural pairing is the V13 reachability model.
  Markets are not exchangeable, so adaptive versions are the practical form, and an interval is
  only as good as the model inside it. Needs daily bars and a fitted model.
kind: algorithm
id: RK295
rank: 295
family: Machine learning / uncertainty
roles: [sizer, forecaster]
inputs: [ohlcv_daily, trained_model]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [rk295_conformal]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:ConformalSizer, research.strategies.position_sizing:split_conformal_interval, research.strategies.position_sizing:conformal_long_size]
related: [V13, RK127, RK132, RK99]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Conformal Prediction Uncertainty Wrapper (CP-MAPIE)

**Ledger ID RK295** · rank 295 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Wrap any forecasting model in conformal prediction: calibrate the model's errors on held-out data and turn
each new prediction into an interval with guaranteed coverage, provided past and future errors are
exchangeable (Vovk, Gammerman & Shafer 2005). Used as a filter, it skips or shrinks trades whose interval
includes a loss. It needs daily bars and a fitted model. It is built as the grid sizer `rk295_conformal`
(`ConformalSizer` over `split_conformal_interval`, `conformal_long_size`), unmeasured. Verdict: candidate;
wrapping the V13 reachability model would size lots down when the model is unsure, but it inherits that
model's weakness (AUC 0.52–0.63), and markets need the adaptive form.

## The rule

```text
calibration residuals e_i = |y_i - f(x_i)|; q = the ceil((n+1)(1-alpha))/n quantile of e
interval for a new x: [f(x) - q, f(x) + q]; trade (or size up) only if the lower bound clears the cost or target
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Adaptive conformal inference | α updated online | Gibbs & Candès 2021 |
| Conformal stacking | bounds on an ensemble | RK127 |
| Conformal allocation | multi-asset | RK132, RK99 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily bars | `ohlcv_daily` | features and residuals (required) | calibration strictly before the decision | present | — |
| A fitted model | `trained_model` | f(x) | walk-forward | present (`research/ml/`) | `cli.py train` |

## How it influences the outcome

* **Channel:** size (`sizer`) from an interval `forecaster`.
* **With the grid:** smaller lots when uncertain; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid lot sizer | `strategy_id: rk295_conformal` | allowed | built, unmeasured |
| Around the V13 model | conformal interval on reachability | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any forecasting target | coverage under exchangeability | published (Vovk et al. 2005) | in scope |

## Evidence

### For

* **Vovk, Gammerman & Shafer (2005)**: finite-sample coverage under exchangeability. (Standard reference.)
* **Kato (2024)**, arXiv 2410.16333: maximising conformal lower bounds did best on US and Japanese stocks.
  (Abstract.)

### Against, and what it means here

* Coverage only under exchangeability, approximately with adaptive extensions.
* Only as useful as the inner model, which is weak here.

### What this repository has measured

Nothing on this sizer.

## Evaluation

Not evaluated; screen `exposure` mode with the clamped lower-bound size against its null.

## Influence ranking

Unrated.

## Failure modes

1. **Coverage failure** under drift.
2. **Weak inner model.**

## Related and equivalent algorithms

* [Conformal Alpha Stacking](conformal-prediction-risk-bounded-alpha-stacking.md) (RK127),
  [Conformal Allocation](conformal-risk-bounded-dynamic-portfolio-allocation.md) (RK132),
  [Conformally Constrained Risk Parity](conformally-constrained-risk-parity-portfolio.md) (RK99).
* V13.

## Open questions

* Does a conformal interval on V13 improve on V13 alone?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Vovk, V., Gammerman, A., Shafer, G. (2005). *Algorithmic Learning in a Random World*. Springer.
* Kato, M. (2024). "Conformal Predictive Portfolio Selection." arXiv 2410.16333. Abstract.
* This repository: `research/strategies/position_sizing.py`.
