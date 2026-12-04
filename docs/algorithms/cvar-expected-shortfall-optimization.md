---
name: cvar-expected-shortfall-optimization
title: CVaR / Expected-Shortfall Optimization
description: >-
  Choose long-only portfolio weights that minimise conditional value-at-risk (the average loss
  in the worst α% of scenarios) instead of variance, as a linear programme over historical
  scenarios (Rockafellar & Uryasev). Reach for it as a tail-aware allocator across ETFs or
  sleeves in a multi-asset backtest book. Tail estimates from a decade of data rest on a few
  crashes, so weights swing with the scenario set. Needs daily closes of the universe.
kind: algorithm
id: RK53
rank: 53
family: Portfolio construction / tail risk
roles: [allocator]
inputs: [multi_asset_closes]
timeframe: monthly
asset_classes: [index_etfs, sector_etfs, bond_etfs, commodity_etfs, leveraged_etfs, stock_universe]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:min_cvar]
code: [research.strategies.allocator_library:min_cvar, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.allocation:cvar_weights, research.catalog.allocation:portfolio_cvar]
related: [RK88, RK95, RK56, RK60, RK61, A5]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# CVaR / Expected-Shortfall Optimization

**Ledger ID RK53** · rank 53 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Choose portfolio weights to minimise (or cap) conditional value-at-risk, the average loss in the
worst α% of scenarios, instead of variance. Rockafellar & Uryasev (2000) showed it reduces to a
linear programme over historical or simulated scenarios, which is why every optimisation library
offers it. It needs daily closes of the universe, present for the core ETFs. It is built as the
long-only `min_cvar` allocator (504-session scenarios, α = 0.95, backtest only), unmeasured; RK88's
Wasserstein-robust version shares it. Verdict: candidate, as an allocator in a multi-asset book the
live engine cannot yet trade (roadmap §1); the caveat is that tail estimates rest on a handful of
crashes, so weights are unstable.

## The rule

### As published (Rockafellar & Uryasev 2000)

```
given scenarios r_s (s = 1..S, e.g. daily returns), weights w, level alpha (e.g. 95%):
minimise  VaR + 1/((1-alpha) S) x sum_s max(0, -w.r_s - VaR)       # Rockafellar-Uryasev
subject to sum w = 1, w >= 0 (long-only), optional return floor
```

Here: `allocator_library.min_cvar(closes, lookback=504, alpha=0.95, radius=0.0)` over the trailing
504 sessions of daily returns (`allocation.cvar_weights`).

### Variants

| Variant | What changes | Source |
|---|---|---|
| Distributionally robust CVaR | a Wasserstein ball around the scenarios | RK88 (`radius > 0`) |
| Tail-risk parity | equalise tail-risk contributions | RK95 |
| Vine-copula scenarios | simulated, not historical, scenarios | RK296 |
| Generative scenarios | diffusion / GAN scenarios | RK200, RK349, RK373 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes of the universe | `multi_asset_closes` | scenarios (required) | sessions before the rebalance | present for core ETFs | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`).
* **Return / drawdown:** tilts away from assets with fat recent left tails; on a universe with TQQQ
  it would hold little TQQQ.
* **With the grid:** none directly; it could weight sleeves of a multi-sleeve book.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF allocator | `python -m tools.portfolio_book --allocator min_cvar --universe SPY TLT GLD ...` | allowed; backtest only (roadmap §1) | built, unmeasured |
| Sleeve weights for a multi-sleeve book | CVaR over sleeve P&L scenarios | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any in-scope class with a cross-section | yes as an optimiser | published (Rockafellar & Uryasev 2000, method) | in scope |

## Evidence

### For

* **Rockafellar & Uryasev (2000)**, *Journal of Risk* 2: minimising CVaR yields low-VaR portfolios;
  the problem reduces to linear or nonsmooth programming over scenarios; widely implemented.
  (Abstract and records.)

### Against, and what it means here

* Data-hungry, unstable tail estimates; the sample's crises decide the weights (the CSV's caveat).
* *For this project:* with seven assets and ~10 years, the scenario set has two or three real crashes.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; data present. Pre-register `allocator` mode over the core spread, α = 0.95,
lookback 504 then 252, monthly rebalance, against equal weight.

## Influence ranking

Unrated.

## Failure modes

1. **Unstable weights** as crashes enter and leave the window.
2. **Concentration** in whatever was calm recently (bonds before 2022).

## Related and equivalent algorithms

* [Distributionally Robust CVaR](distributionally-robust-cvar-allocation.md) (RK88): variant.
* [Asymmetric Tail-Risk Parity](asymmetric-tail-risk-parity-allocation.md) (RK95): variant.
* [Global Minimum Variance](global-minimum-variance-portfolio.md) (RK60), [HRP](hierarchical-risk-parity-hrp.md)
  (RK56), [Risk Parity](risk-parity-equal-risk-contribution.md) (RK61): other risk-based allocators.

## Open questions

* Does CVaR weighting beat equal weight out of sample on the core spread?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Rockafellar, R. T., Uryasev, S. (2000). "Optimization of Conditional Value-at-Risk." *Journal of
  Risk* 2, 21–41. Abstract.
* The CSV's own reference: <https://github.com/PyPortfolio/PyPortfolioOpt>.
