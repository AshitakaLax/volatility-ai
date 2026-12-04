---
name: black-litterman-allocation
title: Black–Litterman Allocation
description: >-
  Start from the returns implied by market-cap weights, blend in explicit views with stated
  confidences, and optimise (Black & Litterman). Reach for it only when there are calibrated
  return views to express across a few ETFs; without views it returns the market portfolio.
  This project's signals are on/off regimes, not return views, so it is low priority. Outputs
  depend on the prior, tau and Omega. Needs daily closes and market-cap weights or a prior.
kind: algorithm
id: RK63
rank: 63
family: Portfolio construction / Bayesian
roles: [allocator]
inputs: [multi_asset_closes]
timeframe: monthly
asset_classes: [index_etfs, sector_etfs, bond_etfs, commodity_etfs, stock_universe]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:black_litterman]
code: [research.strategies.allocator_library:black_litterman, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.allocation:black_litterman, research.catalog.allocation:black_litterman_weights]
related: [RK60, RK56, RK144]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Black–Litterman Allocation

**Ledger ID RK63** · rank 63 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Start from the expected returns implied by market-cap weights (the returns that would make the market
portfolio optimal), blend in the investor's own views with stated confidence, and optimise. Designed at
Goldman Sachs to stop mean-variance optimisers producing extreme weights from noisy forecasts, it is a
way to express views, not a source of them. It needs daily closes (present) and a prior; the built
allocator `black_litterman` uses an equal-weight prior and one absolute view per asset from its
trailing return (backtest only), unmeasured. Verdict: reference only; the project has no calibrated
return views, and its forecasts here see spread, not direction (TFT and Chronos-2 had no direction
skill).

## The rule

### As published (Black & Litterman 1992; He & Litterman 1999)

```
prior:      Pi = delta x Sigma x w_mkt                          # implied equilibrium returns
views:      P mu = Q + e,  e ~ N(0, Omega)                       # e.g. "QQQ beats RSP by 2% a year"
posterior:  mu_BL = [(tau Sigma)^-1 + P' Omega^-1 P]^-1 [(tau Sigma)^-1 Pi + P' Omega^-1 Q]
then mean-variance optimise with mu_BL (long-only, budget constraint)
```

Here: `allocator_library.black_litterman` (equal-weight prior; views from trailing returns) via
`allocation.black_litterman_weights`.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Views from a model | forecasts feed Q | e.g. alpha stacking (RK144) |
| Minimum variance | no views, no returns | RK60 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | Sigma, views (required) | sessions before the rebalance | present for core ETFs | — |
| Market-cap weights | — | the published prior | as of each date | not held (equal-weight prior used) | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`); its effect is only as good as the views.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF allocator | `python -m tools.portfolio_book --allocator black_litterman --universe ...` | allowed; backtest only (roadmap §1) | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any multi-asset universe | as an optimiser | published (method) | in scope |

## Evidence

### For

* **Black & Litterman (1992)**, *FAJ* 48(5). (Index records.)
* **He & Litterman (1999)**: starts from CAPM equilibrium and tilts only toward expressed views.
  (Summary.)

### Against, and what it means here

* Outputs depend on the prior, P, tau and Omega; confidence numbers are rarely calibrated (the CSV's
  caveat).
* An allocation framework, not a timing signal.
* *For this project:* forecasts here have no direction skill ([tft-composite.md](../research/tft-composite.md);
  [daily-harvest.md](../research/daily-harvest.md)).

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; with trailing-return views it is close to a smoothed momentum allocator, so a screen
would mostly measure that.

## Influence ranking

Unrated.

## Failure modes

1. **Garbage views in, tilted weights out.**
2. **Mis-set confidence** dominating the posterior.

## Related and equivalent algorithms

* [Global Minimum Variance](global-minimum-variance-portfolio.md) (RK60), [HRP](hierarchical-risk-parity-hrp.md)
  (RK56): view-free allocators.
* [Alpha-Stacking Ensemble Portfolio Optimizer](alpha-stacking-ensemble-portfolio-optimizer.md)
  (RK144): a possible view source.

## Open questions

* None until there are views worth expressing.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Black, F., Litterman, R. (1992). "Global Portfolio Optimization." *Financial Analysts Journal*
  48(5), 28–43. Index records.
* He, G., Litterman, R. (1999). "The Intuition Behind Black-Litterman Model Portfolios." Goldman Sachs;
  SSRN 334304. Summary.
* The CSV's own reference: PyPortfolioOpt's Black-Litterman documentation.
