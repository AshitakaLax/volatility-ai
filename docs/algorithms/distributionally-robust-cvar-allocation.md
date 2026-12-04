---
name: distributionally-robust-cvar-allocation
title: Distributionally Robust CVaR Allocation
description: >-
  Minimise the worst-case CVaR over every distribution within a Wasserstein distance ε of the
  empirical scenarios, a hedge against the sample missing the next crisis (Mohajerin Esfahani
  & Kuhn). Reach for it as a robustness variant of CVaR allocation (RK53) across ETFs in a
  backtest book. The radius ε is the whole design: zero is ordinary CVaR, large ε drives the
  book to the least risky asset. Needs daily closes of the universe.
kind: algorithm
id: RK88
rank: 88
family: Portfolio construction / robust optimisation
roles: [allocator]
inputs: [multi_asset_closes]
timeframe: monthly
asset_classes: [index_etfs, sector_etfs, bond_etfs, commodity_etfs, stock_universe]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:dro_cvar]
code: [research.strategies.allocator_library:dro_cvar, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.allocation:cvar_weights]
related: [RK53, RK225, RK95, RK296]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Distributionally Robust CVaR Allocation

**Ledger ID RK88** · rank 88 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

CVaR optimisation (RK53) trusts the historical scenarios. The distributionally robust version minimises
the *worst-case* CVaR over every distribution within a Wasserstein distance ε of the empirical one.
Mohajerin Esfahani & Kuhn (2018) showed these problems reduce to tractable convex (often linear)
programmes with finite-sample guarantees. It needs daily closes of the universe, present for the core
ETFs. It is built as the `dro_cvar` allocator (`min_cvar` with `radius=0.002`, backtest only),
unmeasured. Verdict: reference only, a robustness variant of RK53; the caveat is that choosing ε from a
decade of data with a handful of crashes is itself an estimation problem.

## The rule

### As published (Mohajerin Esfahani & Kuhn 2018)

```
minimise over w:  sup over Q with W(Q, P_hat) <= epsilon of  CVaR_alpha,Q(-w . r)
P_hat = empirical distribution of the scenarios; W = 1-Wasserstein distance
long-only, fully invested; epsilon chosen by cross-validation or a target confidence
```

Here: `allocator_library.dro_cvar(closes, lookback=504, alpha=0.95, radius=0.002)`.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Ordinary CVaR | ε = 0 | RK53 |
| Wasserstein mean-variance | robust mean-variance | RK225 |
| Copula scenarios | simulated scenarios | RK296 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | scenarios (required) | sessions before the rebalance | present for core ETFs | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`); more conservative than CVaR as ε grows.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF allocator | `python -m tools.portfolio_book --allocator dro_cvar --param radius=0.002` | allowed; backtest only (roadmap §1) | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any multi-asset universe | as an optimiser | published (method) | in scope |

## Evidence

### For

* **Mohajerin Esfahani & Kuhn (2018)**, *Mathematical Programming* 171: tractable convex reformulations
  with finite-sample guarantees, illustrated on mean-risk portfolios. (Abstract; open access.)

### Against, and what it means here

* Results depend on scenario coverage and the ball's radius; robust weights can be very conservative.
* ε selection with few crashes is unreliable.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; run beside RK53 in `allocator` mode on the core spread with ε ∈ {0, 0.002, 0.01} fixed
in advance, against equal weight.

## Influence ranking

Unrated.

## Failure modes

1. **Over-conservatism** at large ε.
2. **ε overfitting.**

## Related and equivalent algorithms

* [CVaR Optimization](cvar-expected-shortfall-optimization.md) (RK53): the special case ε = 0.
* [Wasserstein DRO Mean-Variance](wasserstein-distributionally-robust-mean-variance-allocation.md)
  (RK225), [Tail-Risk Parity](asymmetric-tail-risk-parity-allocation.md) (RK95),
  [Vine-Copula Allocation](dynamic-copula-vine-regularized-factor-allocation.md) (RK296).

## Open questions

* Does any ε beat plain CVaR out of sample on the core spread?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Mohajerin Esfahani, P., Kuhn, D. (2018). "Data-Driven Distributionally Robust Optimization Using the
  Wasserstein Metric." *Mathematical Programming* 171, 115–166. <https://arxiv.org/abs/1505.05116>.
  Abstract.
* The CSV's own references: skfolio, Riskfolio-Lib.
