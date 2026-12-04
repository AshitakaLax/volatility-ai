---
name: ornstein-uhlenbeck-spread-trading
title: Ornstein–Uhlenbeck Spread Trading
description: >-
  Model a spread as an Ornstein-Uhlenbeck process and set entry and exit bands from its
  fitted parameters: an s-score, or Bertram's closed-form bands that maximise expected return
  or Sharpe per unit time. Spreads are out of scope; reach for the OU machinery as a
  diagnostic (half-life, Hurst) of whether the grid's single-price mean-reversion bet holds.
  Thresholds are fragile when the parameters drift. Needs daily closes.
kind: algorithm
id: RK75
rank: 75
family: Mean reversion / statistical arbitrage
roles: [relative_value, forecaster, signal]
inputs: [multi_asset_closes, ohlcv_daily]
timeframe: daily
asset_classes: [individual_stocks, sector_etfs, commodity_etfs, futures, index_etfs, leveraged_etfs]
project_fit: reference_only
implemented: research
strategy_ids: []
code: [research.strategies.mean_reversion:s_score, research.strategies.mean_reversion:half_life]
related: [RK33, RK37, RK73, RK103, C-MR2, C-MR4]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Ornstein–Uhlenbeck Spread Trading

**Ledger ID RK75** · rank 75 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Model a spread as an Ornstein–Uhlenbeck process (pulled toward a long-run mean at speed κ, with noise σ).
Estimate the parameters, then set entry and exit bands from them: as a z-score of the equilibrium spread
(Avellaneda–Lee's s-score) or as the band that maximises expected return or Sharpe per unit time
(Bertram 2010). It is the engine inside most pairs strategies; on its own it sets thresholds, it is not a
source of return. It needs daily closes. Spreads are out of scope; `mean_reversion.s_score` (C-MR2) and
`half_life` (C-MR4) are research code. Verdict: reference only; the useful idea is diagnostic: the grid is
already a mean-reversion bet on one price, and half-life and Hurst test whether that bet holds.

## The rule

### As published (Bertram 2010; Avellaneda & Lee 2010)

```
dX = kappa (theta - X) dt + sigma dW; estimate by AR(1) regression on the spread
half-life = ln 2 / kappa; equilibrium std = sigma / sqrt(2 kappa)
enter at theta - a, exit at theta + m (Bertram: choose a, m to maximise expected return or Sharpe per unit time)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| s-score on residuals | OU on factor residuals | RK33 |
| Kalman hedge | drifting hedge ratio | RK73 |
| Hurst-adaptive bands | band width from the Hurst exponent | RK297 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Spread legs | `multi_asset_closes` | the spread (as published) | after the close | present for ETFs | — |
| One price | `ohlcv_daily` | the single-price diagnostic | trailing window | present | — |

## How it influences the outcome

* **Channel:** spread trading (`relative_value`); as a diagnostic, a `forecaster` of mean-reversion
  speed.
* **With the grid:** none built; the half-life could inform step and target sizes, but TQQQ is not an
  OU process.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Spread trade | `mean_reversion.s_score` | excluded: short leg | research code |
| Mean-reversion diagnostic for the grid | `mean_reversion.half_life`, C-MR4 Hurst / variance ratio | n/a | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `commodity_etfs`, `futures` | yes for spreads | published (Cummins & Bucca 2012, crude and products) | futures out of scope |
| `individual_stocks`, `sector_etfs` | yes for residuals | published (Avellaneda & Lee 2010) | short leg out |
| `index_etfs`, `leveraged_etfs` | as a diagnostic | mechanism | in scope |

## Evidence

### For

* **Bertram (2010)**, *Physica A* 389(11): closed-form trade length and return for an OU price; exact
  expected-return optimum; Sharpe-optimal bands. (Abstract.) Applied to crude oil and refined products
  2003–2010 by Cummins & Bucca (2012). (Summary.)
* **Avellaneda & Lee (2010)**: OU s-score thresholds on stock residuals (RK33). (Abstract.)

### Against, and what it means here

* Thresholds are as good as κ and σ; a spread that stops mean-reverting turns the bands into averaging
  down (the CSV's caveat). *For this project:* that is also the grid's failure mode.

### What this repository has measured

Nothing on spreads.

## Evaluation

Not evaluated: spreads are out of scope; the diagnostic use is not a timing rule.

## Influence ranking

Unrated.

## Failure modes

1. **Parameter drift** in κ, σ.
2. **Regime breaks** ending mean reversion.

## Related and equivalent algorithms

* [Residual Mean Reversion](market-neutral-residual-mean-reversion.md) (RK33),
  [Cointegration Pairs](cointegration-based-pairs-trading.md) (RK37),
  [Kalman Hedge Pairs](kalman-filter-dynamic-hedge-pairs.md) (RK73).
* [Hurst Exponent Regime Gate](hurst-exponent-trend-mean-reversion-regime-gate.md) (RK103): the
  diagnostic used as a gate.

## Open questions

* Does TQQQ's intraday half-life say anything stable about the grid's step?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Bertram, W. K. (2010). "Analytic solutions for optimal statistical arbitrage trading." *Physica A*
  389(11), 2234–2243. Abstract.
* Avellaneda, M., Lee, J.-H. (2010). *Quantitative Finance* 10(7), 761–782. Abstract.
* This repository: `research/strategies/mean_reversion.py`, ledger C-MR2, C-MR4.
