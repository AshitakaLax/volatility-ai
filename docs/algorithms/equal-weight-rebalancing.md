---
name: equal-weight-rebalancing
title: Equal-Weight Rebalancing
description: >-
  Hold assets in equal weights and rebalance periodically; because estimation error ruins most
  optimisers, 1/N is the benchmark more sophisticated allocators must beat. Reach for it as the
  null in every multi-asset allocator test, not as a strategy for one instrument. Rebalancing
  into a falling asset averages down, and with leveraged ETFs equal weights mean very unequal
  risk. Needs daily closes of the universe.
kind: algorithm
id: RK117
rank: 117
family: Portfolio construction / naive
roles: [allocator]
inputs: [multi_asset_closes]
timeframe: monthly
asset_classes: [index_etfs, sector_etfs, bond_etfs, commodity_etfs, stock_universe, leveraged_etfs]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:equal_weight]
code: [research.strategies.allocators:equal_weight, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.excluded:rebalanced_mix]
related: [RK129, RK56, RK60, RK61, X5]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Equal-Weight Rebalancing

**Ledger ID RK117** · rank 117 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Hold assets in equal weights and rebalance periodically. Because estimation error ruins most optimisers,
1/N is the benchmark more sophisticated rules must beat: DeMiguel, Garlappi & Uppal (2009) found none of 14
models consistently beat it out of sample. Periodic rebalancing also harvests some mean reversion between
assets. It needs daily closes of the universe, present for the core ETFs. It is built as the
`equal_weight` allocator (the portfolio book's and `algo_eval`'s allocator baseline) and as
`excluded.rebalanced_mix` (X5's stock/bond mix). Verdict: reference only, as the benchmark; there is
nothing to equal-weight in a single-ETF book, and RSP is the index-level form of the idea.

## The rule

```
weights w_i = 1/N for every asset in the universe
rebalance monthly (or when a weight drifts beyond a band)
```

Here: `allocators.equal_weight`.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Inverse volatility | 1/σ weights | RK129 |
| Equal risk contribution | equal risk shares | RK61 |
| Equal-weight index fund | RSP | the project's RSP books |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | rebalancing (required) | sessions before the rebalance | present for core ETFs | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`); the null every other allocator is compared with.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Allocator baseline | `python -m tools.portfolio_book --allocator equal_weight`; `algo_eval` allocator mode baseline | allowed; backtest only (roadmap §1) | built |
| Stock/bond mix | `excluded.rebalanced_mix` (X5) | allowed | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any universe | as a benchmark | published (DeMiguel et al. 2009) | in scope; with leveraged ETFs, unequal risk |

## Evidence

### For

* **DeMiguel, Garlappi & Uppal (2009)**, *RFS* 22(5): across 14 models and seven datasets none consistently
  beat 1/N on Sharpe, certainty-equivalent return or turnover; sample mean-variance needs about 3,000
  months of data to beat 1/N for 25 assets. (Abstract.)

### Against, and what it means here

* Rebalancing into a falling asset averages down; equal weight is unequal risk with leveraged ETFs.

### What this repository has measured

Nothing as a strategy.

## Evaluation

Not applicable: it is the allocator screen's baseline.

## Influence ranking

Unrated (baseline).

## Failure modes

1. **Unequal risk** across very different volatilities.

## Related and equivalent algorithms

* [Inverse Volatility](inverse-volatility-allocation.md) (RK129), [HRP](hierarchical-risk-parity-hrp.md)
  (RK56), [Global Minimum Variance](global-minimum-variance-portfolio.md) (RK60),
  [Risk Parity](risk-parity-equal-risk-contribution.md) (RK61): what it benchmarks.
* X5 (stock/bond mix).

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* DeMiguel, V., Garlappi, L., Uppal, R. (2009). "Optimal Versus Naive Diversification." *Review of
  Financial Studies* 22(5), 1915–1953. Abstract.
