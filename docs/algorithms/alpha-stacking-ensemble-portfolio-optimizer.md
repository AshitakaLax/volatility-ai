---
name: alpha-stacking-ensemble-portfolio-optimizer
title: Alpha Stacking / Ensemble Portfolio Optimizer
description: >-
  Combine several alpha forecasts or strategy return streams with validation-based weights or a
  stacking model, then allocate on the combined forecast. Forecast combination is one of the
  most robust results in forecasting, but this project has one signal family (price drops and
  volatility regimes) to combine. Reach for it later, with equal weights, to combine regime
  indicators; fitted stacking weights over-fit. Needs daily closes and the forecasts to stack.
kind: algorithm
id: RK144
rank: 144
family: Machine learning / ensemble
roles: [allocator, forecaster]
inputs: [multi_asset_closes, trained_model]
timeframe: monthly
asset_classes: [index_etfs, sector_etfs, stock_universe, bond_etfs]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:alpha_stacking]
code: [research.strategies.allocators:alpha_stacking, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.forecasting:stack_forecasts]
related: [RK127, RK63, RK317, C-RJ4]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Alpha Stacking / Ensemble Portfolio Optimizer

**Ledger ID RK144** · rank 144 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Combine several alpha forecasts or strategy return streams with validation-based weights or a stacking
model. Combination is among the most robust results in forecasting: Rapach, Strauss & Zhou's (2010)
combined equity-premium forecasts beat the historical mean out of sample when single predictors did not.
It needs daily closes and the forecasts to combine. It is built as the `alpha_stacking` allocator (stacked
simple forecasters over the universe, backtest only), unmeasured; `forecasting.stack_forecasts` (C-RJ4) is
research code. Verdict: reference only; the project has essentially one signal family, and its learned
forecasts show no direction skill, so there is little to stack yet.

## The rule

```
base forecasts f_1..f_K per asset, each fitted walk-forward
combination: equal weights (robust default) or a stacking meta-model fitted on a separate validation window
allocate: long-only weights proportional to the positive combined forecast (or top-k)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Equal-weight combination | no fitted weights | Rapach et al. 2010 |
| Conformal bounds | interval-limited sizes | RK127 |
| Black-Litterman | combined forecast as views | RK63 |
| Meta-labelling | a model filters a primary signal | RK317 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | base features and returns (required) | walk-forward windows | present for core ETFs | — |
| Base forecasters | `trained_model` | the stack | fitted on past data | built in the allocator | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) from a combined `forecaster`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF allocator | `python -m tools.portfolio_book --allocator alpha_stacking` | allowed; backtest only (roadmap §1) | built, unmeasured |
| Equal-weight vote of regime indicators | NATR, HMM, VIX term structure combined | allowed | not built (Ultimate-RSP's vote is a two-indicator version) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `stock_universe` | combination helps | published (Rapach et al. 2010, equity premium) | in scope |

## Evidence

### For

* **Rapach, Strauss & Zhou (2010)**, *RFS* 23(2): combination forecasts give consistent out-of-sample
  gains. (Abstract.)

### Against, and what it means here

* Stacking weights fitted on the same validation window as the base models over-fit; equal weights are
  hard to beat.
* *For this project:* one signal family; forecasts without direction skill (TFT, Chronos-2).

### What this repository has measured

Nothing on this allocator. Ultimate-RSP's PLUS_DM / ADOSC vote is an equal-weight combination of two
indicators (11.2% CAGR, 11.9% max DD on RSP).

## Evaluation

Not evaluated; `allocator` mode on the core spread against equal weight would mostly test its base
forecasters.

## Influence ranking

Unrated.

## Failure modes

1. **Over-fitted stacking weights.**
2. **Correlated base models** adding nothing.

## Related and equivalent algorithms

* [Conformal Alpha Stacking](conformal-prediction-risk-bounded-alpha-stacking.md) (RK127),
  [Black-Litterman](black-litterman-allocation.md) (RK63), [Meta-Labeling](meta-labeling-primary-signals.md)
  (RK317).

## Open questions

* Would an equal-weight vote of NATR, HMM and VIX term structure beat NATR alone on TQQQ?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Rapach, D. E., Strauss, J. K., Zhou, G. (2010). "Out-of-Sample Equity Premium Prediction." *Review of
  Financial Studies* 23(2), 821–862. Abstract.
