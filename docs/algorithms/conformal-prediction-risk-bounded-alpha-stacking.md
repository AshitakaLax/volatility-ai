---
name: conformal-prediction-risk-bounded-alpha-stacking
title: Conformal Prediction Risk-Bounded Alpha Stacking
description: >-
  Combine several return forecasts and wrap the ensemble in split conformal intervals, so each
  position's size is bounded by a coverage guarantee rather than a point forecast. Reach for
  the conformal half as a lot sizer on the grid (`rk127_conformal_stack`); the stacking half
  waits for alpha sources the project does not have, since its forecasts so far show no
  direction skill. Coverage assumes exchangeability, which markets violate. Needs daily bars.
kind: algorithm
id: RK127
rank: 127
family: Machine learning / conformal sizing
roles: [sizer, forecaster]
inputs: [ohlcv_daily, trained_model]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [rk127_conformal_stack]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:ConformalSizer, research.strategies.position_sizing:conformal_long_size, research.catalog.forecasting:stack_forecasts]
related: [V13, RK295, RK132, RK99, RK144]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Conformal Prediction Risk-Bounded Alpha Stacking

**Ledger ID RK127** · rank 127 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Combine several machine-learning alpha forecasts and wrap the ensemble in split conformal intervals, so
position size is bounded by a coverage guarantee. Forecast combination has strong evidence (Rapach,
Strauss & Zhou 2010); conformal intervals have finite-sample coverage under exchangeability, which markets
violate; no portfolio study of the combination was found. It needs daily bars and fitted forecasters. It is
built as the grid sizer `rk127_conformal_stack` (`ConformalSizer` over `conformal_long_size`), unmeasured;
`forecasting.stack_forecasts` is research code. It is listed as an open sizing lead in
`docs/research/README.md`. Verdict: candidate for the conformal sizing half; the caveat is that this
project's forecasters (TFT, Chronos-2) show no direction skill, so there is little alpha to stack.

## The rule

### As described (CSV; Rapach et al. 2010 for the stacking)

```
forecasts f_1..f_K of next-period return, each fitted walk-forward
stack: f* = weighted combination (equal weights or a meta-model)
calibration window: residuals r = y - f*; q = conformal quantile at level 1 - alpha
lot size = base x clamp(lower bound (f* - q) / scale, 0, 1)     # no buy when the lower bound is below zero
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Single-model conformal sizing | no stacking | V13; RK295 |
| Conformal allocation | bounds on a multi-asset allocator | RK132, RK99 |
| Alpha stacking without bounds | ensemble only | RK144 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily bars | `ohlcv_daily` | features and labels (required) | calibration window strictly before the decision | present | — |
| Fitted forecasters | `trained_model` | the stack | walk-forward | present (`research/ml/`) | `cli.py train` |

## How it influences the outcome

* **Channel:** size (`sizer`) from a `forecaster`'s interval.
* **With the grid:** smaller or no lots when the interval's lower bound is low; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid lot sizer | `strategy_id: rk127_conformal_stack` | allowed | built, unmeasured |
| Conformal lot sizing (single model) | `position_sizing.conformal_long_size` (V13) | allowed | research |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `leveraged_etfs`, `individual_stocks` | unknown | mechanism | in scope |

## Evidence

### For

* **Rapach, Strauss & Zhou (2010)**, *RFS* 23(2): combining single-variable equity-premium forecasts gives
  significant out-of-sample gains over the historical mean. (Abstract.)

### Against, and what it means here

* Coverage needs exchangeability; regime shifts break it unless intervals adapt.
* *For this project:* forecasts see spread, not direction (TFT rank correlation −0.011 to +0.011;
  Chronos-2 none) ([tft-composite.md](../research/tft-composite.md); [daily-harvest.md](../research/daily-harvest.md)).

### What this repository has measured

Nothing on this sizer.

## Evaluation

Not evaluated; screen `exposure` mode with decision = the clamped lower-bound size, `--max-exposure 1`,
against its null.

## Influence ranking

Unrated.

## Failure modes

1. **No alpha to stack:** intervals around a zero-skill forecast are just volatility sizing.
2. **Coverage failure** under regime shifts.

## Related and equivalent algorithms

* [Conformal Wrapper (MAPIE)](conformal-prediction-uncertainty-wrapper-cp-mapie.md) (RK295),
  [Conformal Risk-Bounded Allocation](conformal-risk-bounded-dynamic-portfolio-allocation.md) (RK132),
  [Conformally Constrained Risk Parity](conformally-constrained-risk-parity-portfolio.md) (RK99).
* [Alpha-Stacking Ensemble](alpha-stacking-ensemble-portfolio-optimizer.md) (RK144).
* V13 (ML reachability sizing).

## Open questions

* Does a conformal bound on the TFT's quantiles size lots better than plain volatility scaling?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Rapach, D. E., Strauss, J. K., Zhou, G. (2010). "Out-of-Sample Equity Premium Prediction." *Review of
  Financial Studies* 23(2), 821–862. Abstract.
* The CSV's references are MAPIE and the awesome-conformal-prediction list.
