---
name: wasserstein-distributionally-robust-mean-variance-allocation
title: Wasserstein Distributionally Robust Mean-Variance Allocation
description: >-
  Choose long-only weights that minimise variance under the worst return distribution within a
  Wasserstein ball around the empirical one; it reduces to empirical variance minimisation plus
  a norm penalty with a data-driven radius (Blanchet, Chen & Zhou). Reach for it as a
  shrinkage-like allocator beside HRP in a multi-ETF backtest book. The radius drives
  everything, and it behaves much like ordinary shrinkage. Needs daily closes.
kind: algorithm
id: RK225
rank: 225
family: Portfolio construction / robust optimisation
roles: [allocator]
inputs: [multi_asset_closes]
timeframe: monthly
asset_classes: [index_etfs, sector_etfs, bond_etfs, commodity_etfs, stock_universe]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:wdro_mean_variance]
code: [research.strategies.allocator_library:wdro_mean_variance, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.allocation:wdro_mean_variance]
related: [RK88, RK60, RK56]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Wasserstein Distributionally Robust Mean-Variance Allocation

**Ledger ID RK225** · rank 225 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Choose weights that minimise variance under the worst return distribution within a Wasserstein ball around
the empirical one. Blanchet, Chen & Zhou (2022) show this is empirical variance minimisation plus a
regularisation term, with the radius chosen from data; their S&P 500 back-tests compare it with Fama-French
and Black-Litterman benchmarks. It needs daily closes, present for the core ETFs. It is built as the
`wdro_mean_variance` allocator (252-session window, radius 0.01, backtest only), unmeasured. Verdict:
reference only, a sound allocator for a future multi-ETF book; the caveat is that it behaves much like
shrinkage, and the radius drives the result.

## The rule

### As published (Blanchet, Chen & Zhou 2022)

```text
min_w max_(Q: W(Q, P_hat) <= delta) Var_Q(w'R)  s.t. min_(Q) E_Q[w'R] >= alpha, 1'w = 1, w >= 0
equivalent: min_w sqrt(w' Sigma_hat w) + sqrt(delta) ||w||_2 (a regularised empirical problem)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| DRO CVaR | worst-case CVaR | RK88 |
| Minimum variance | δ = 0 | RK60 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | Σ̂ (required) | sessions before the rebalance | present for core ETFs | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`); more diversified than minimum variance as δ grows.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF allocator | `python -m tools.portfolio_book --allocator wdro_mean_variance` | allowed; backtest only (roadmap §1) | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any multi-asset universe | as an optimiser | published (S&P 500 back-tests) | in scope |

## Evidence

### For

* **Blanchet, Chen & Zhou (2022)**, *Management Science* 68(9): reduction to regularised empirical variance
  minimisation with a data-driven radius; S&P 500 back-tests. (Abstract.)
* **Mohajerin Esfahani & Kuhn (2018)**: the general framework (RK88).

### Against, and what it means here

* Radius-dependent; close to shrinkage.
* The CSV's reference, arXiv 1805.08765, was not identified.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; screen with RK60 and RK88 as one family in `allocator` mode against equal weight.

## Influence ranking

Unrated.

## Failure modes

1. **Radius choice** with few independent periods.

## Related and equivalent algorithms

* [DRO CVaR](distributionally-robust-cvar-allocation.md) (RK88), [Global Minimum Variance](global-minimum-variance-portfolio.md)
  (RK60), [HRP](hierarchical-risk-parity-hrp.md) (RK56).

## Open questions

* None beyond the allocator family's.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Blanchet, J., Chen, L., Zhou, X. Y. (2022). "Distributionally Robust Mean-Variance Portfolio Selection
  with Wasserstein Distances." *Management Science* 68(9), 6382–6410. Abstract.
