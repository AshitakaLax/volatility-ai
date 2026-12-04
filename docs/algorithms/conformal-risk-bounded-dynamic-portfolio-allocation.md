---
name: conformal-risk-bounded-dynamic-portfolio-allocation
title: Conformal Risk-Bounded Dynamic Portfolio Allocation
description: >-
  Wrap a return forecaster in split (or adaptive) conformal intervals and scale exposure so the
  bound on losses holds with a stated probability. Reach for it as a lot-size or total-exposure
  cap on the grid (the V13 conformal sizing line) or as a multi-ETF allocator
  (`book:conformal_allocation`). Portfolio uses appear only in preprints without trading
  evidence, and coverage breaks under distribution shift unless the intervals adapt. Needs
  daily bars.
kind: algorithm
id: RK132
rank: 132
family: Portfolio construction / conformal risk
roles: [allocator, sizer, risk_overlay]
inputs: [multi_asset_closes, trained_model]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, sector_etfs, bond_etfs]
project_fit: worth_testing
implemented: "yes"
strategy_ids: [book:conformal_allocation]
code: [research.strategies.allocators:conformal_allocation, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.strategies.position_sizing:conformal_long_size]
related: [V13, RK127, RK99, RK295]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Conformal Risk-Bounded Dynamic Portfolio Allocation

**Ledger ID RK132** · rank 132 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Wrap a return-forecasting model in split conformal intervals and scale leverage so the bound on losses holds
with a stated probability. Conformal methods give finite-sample coverage under exchangeability; portfolio
uses appear in recent preprints (conformal robust optimisation) without trading evidence. It needs daily
bars and a fitted forecaster. It is built as the `conformal_allocation` allocator (backtest only),
unmeasured, and its single-asset form is the V13 conformal lot sizing (`conformal_long_size`;
`concepts.adaptive_conformal_positions` for adaptive conformal inference). It is listed as an open sizing
lead in `docs/research/README.md`. Verdict: worth testing walk-forward, adaptive version first; the caveat
is that market data are not exchangeable.

## The rule

```
forecaster f fitted walk-forward; calibration residuals on a trailing window
lower bound L_t = f_t - q_{1-alpha}(|residuals|)     (adaptive: alpha updated online by coverage error)
exposure_t = clamp(L_t / scale, 0, cap)              # cash when the lower bound is negative
multi-asset form: weights proportional to each asset's positive lower bound
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Adaptive conformal inference | α tracks realised coverage | Gibbs & Candès 2021 |
| Conformal + ERC | tail bound on risk parity | RK99 |
| Conformal + stacking | bound on an ensemble | RK127 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | features, calibration (required) | calibration strictly before the decision | present for core ETFs | — |
| Fitted forecaster | `trained_model` | f | walk-forward | built in the allocator | — |

## How it influences the outcome

* **Channel:** weights (`allocator`) or size (`sizer`), acting as a `risk_overlay` that cuts exposure when
  the interval widens.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Multi-ETF allocator | `python -m tools.portfolio_book --allocator conformal_allocation` | allowed; backtest only (roadmap §1) | built, unmeasured |
| Grid lot / exposure cap | `position_sizing.conformal_long_size` (V13) | allowed | research |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| ETF universes, `leveraged_etfs` | unknown | mechanism | in scope |

## Evidence

### For

* **Conformal robust optimisation** (OpenReview): calibrated prediction sets give finite-sample robustness
  guarantees; a two-asset example. (Abstract.)
* **Gibbs & Candès (2021)**: adaptive conformal inference under distribution shift. (Standard reference.)

### Against, and what it means here

* Market data are not exchangeable; adaptive intervals are needed.
* No trading evidence found.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; pre-register `allocator` mode on the core spread against equal weight, and an `exposure`
form on TQQQ for the single-asset sizer.

## Influence ranking

Unrated.

## Failure modes

1. **Coverage failure** in regime shifts.
2. **Zero-skill forecaster:** bounds reduce to volatility scaling.

## Related and equivalent algorithms

* [Conformal Alpha Stacking](conformal-prediction-risk-bounded-alpha-stacking.md) (RK127),
  [Conformally Constrained Risk Parity](conformally-constrained-risk-parity-portfolio.md) (RK99),
  [Conformal Wrapper (MAPIE)](conformal-prediction-uncertainty-wrapper-cp-mapie.md) (RK295).
* V13 (ML reachability sizing).

## Open questions

* Does adaptive conformal sizing beat plain volatility targeting on TQQQ?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Conformal robust optimisation with a portfolio example. OpenReview. Abstract.
* Gibbs, I., Candès, E. (2021). "Adaptive Conformal Inference Under Distribution Shift." NeurIPS. Standard
  reference.
