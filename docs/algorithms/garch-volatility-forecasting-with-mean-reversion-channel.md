---
name: garch-volatility-forecasting-with-mean-reversion-channel
title: GARCH Volatility Forecasting with Mean-Reversion Channel
description: >-
  Fit GARCH(1,1) (or GJR-GARCH) to returns and use its volatility forecast to widen or narrow
  mean-reversion bands, a grid's step, or lot size. Little consistently beats GARCH(1,1) as a
  forecaster. Reach for it as a drop-in volatility input to compare against realised
  volatility for the grid's step or sizing (`rk195_garch`); at the grid's horizon the
  difference is likely small. Needs daily returns.
kind: algorithm
id: RK195
rank: 195
family: Volatility forecasting
roles: [forecaster, sizer, entry_level]
inputs: [ohlcv_daily, realized_volatility]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, fx, commodity_etfs, bond_etfs]
project_fit: worth_testing
implemented: "yes"
strategy_ids: [rk195_garch]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:GarchSizer, research.catalog.econometrics:garch11_fit, research.catalog.econometrics:garch11_forecast]
related: [RK22, RK130, C-G3, S3]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# GARCH Volatility Forecasting with Mean-Reversion Channel

**Ledger ID RK195** · rank 195 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Fit GARCH(1,1) to returns and use its volatility forecast to widen or narrow mean-reversion bands. Hansen &
Lunde (2005) found little consistently beats GARCH(1,1) as a volatility forecaster (with leverage-effect
models better for stocks). It needs daily returns. It is built as the grid sizer `rk195_garch`
(`GarchSizer` over `econometrics.garch11_fit` / `garch11_forecast`), unmeasured; the grid's
volatility-scaled step (C-G3, `grid_spacing.VolatilityScaledStep`) and S4's sizing use realised volatility
today. It is listed as an open regime lead ("GARCH bands") in `docs/research/README.md`. Verdict: worth
testing as a drop-in forecaster; the caveat is that a one-day GARCH forecast and a recent realised range
differ little at the grid's horizon, and the leverage effect matters more for a falling 3× ETF.

## The rule

```
r_t = sigma_t z_t; sigma_t^2 = omega + alpha r_{t-1}^2 + beta sigma_{t-1}^2     # GARCH(1,1), fitted on a trailing window
GJR: + gamma r_{t-1}^2 1{r_{t-1} < 0}                                             # leverage effect
channel: mean +/- k x sigma_{t+1|t}; or lot size x sigma_target / sigma_{t+1|t}; or step x sigma_{t+1|t} / sigma_ref
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| GJR / EGARCH | asymmetric response | Hansen & Lunde 2005 |
| Realised-volatility estimators | Yang-Zhang etc. | S3 |
| GARCH-EVT | tail forecasts | RK130 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily returns | `ohlcv_daily` | the fit (required) | trailing window of completed sessions | present | — |
| Realized volatility | `realized_volatility` | the comparison baseline | trailing | present | — |

## How it influences the outcome

* **Channel:** a volatility `forecaster` feeding size (`sizer`) or the grid's step (`entry_level`).
* **With the grid:** wider steps or smaller lots when the forecast rises; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| GARCH lot sizer | `strategy_id: rk195_garch` | allowed | built, unmeasured |
| GARCH-scaled grid step | replace the realised σ in `VolatilityScaledStep` | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `fx`, `individual_stocks` | yes as a forecaster | published (Hansen & Lunde 2005) | fx out of scope |
| `index_etfs`, `leveraged_etfs`, `bond_etfs`, `commodity_etfs` | yes as a forecaster | mechanism (volatility clustering) | in scope |

## Evidence

### For

* **Hansen & Lunde (2005)**, *JAE* 20(7): across 330 ARCH-type models, nothing beat GARCH(1,1) for
  exchange rates; leverage-effect models beat it for IBM. (Abstract.)

### Against, and what it means here

* At the grid's horizon GARCH and realised volatility differ little.

### What this repository has measured

Nothing on GARCH; S4's realised-volatility sizing on TQQQ is RK22's measurement.

## Evaluation

Not evaluated; screen `exposure` mode with decision = min(2, σ_target / σ̂_GARCH) against the same with
realised σ̂ (RK22), on the core spread. The comparison is the point.

## Influence ranking

Unrated.

## Failure modes

1. **Fit instability** on short windows.
2. **No improvement** over realised volatility.

## Related and equivalent algorithms

* [Volatility Targeting](volatility-targeting-risk-scaling.md) (RK22): the realised-σ baseline.
* [EVT Tail-Risk](extreme-value-theory-evt-dynamic-tail-risk-hedge.md) (RK130).
* C-G3 (volatility-scaled step), S3 (estimators).

## Open questions

* Does GJR-GARCH size TQQQ lots better than Yang-Zhang?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Hansen, P. R., Lunde, A. (2005). "A forecast comparison of volatility models: does anything beat a
  GARCH(1,1)?" *Journal of Applied Econometrics* 20(7), 873–889. Abstract.
