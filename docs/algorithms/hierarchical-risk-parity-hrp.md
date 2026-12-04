---
name: hierarchical-risk-parity-hrp
title: Hierarchical Risk Parity (HRP)
description: >-
  Cluster assets by correlation into a tree, then split capital down the tree in inverse
  proportion to each branch's variance (López de Prado). Reach for it as a long-only,
  return-free allocator across ETFs or grid sleeves that avoids mean-variance instability and
  stops a duplicated asset doubling its weight. Its edge rests on Monte Carlo experiments,
  correlations converge in crashes, and equal weight is the null to beat. Needs daily closes.
kind: algorithm
id: RK56
rank: 56
family: Portfolio construction / risk parity
roles: [allocator]
inputs: [multi_asset_closes]
timeframe: monthly
asset_classes: [index_etfs, sector_etfs, bond_etfs, commodity_etfs, leveraged_etfs, stock_universe]
project_fit: worth_testing
implemented: "yes"
strategy_ids: []
code: [research.strategies.hrp:hrp_weights, tools/rotation.py]
related: [A5, Q13, RK61, RK60, RK117, RK129, RK53]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Hierarchical Risk Parity (HRP)

**Ledger ID RK56** · rank 56 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Cluster assets by correlation into a tree, then split capital down the tree in inverse proportion to
each branch's variance. It needs no expected returns and no matrix inversion, so it avoids the
instability and concentration of mean-variance optimisers; López de Prado's (2016) Monte Carlo
experiments show lower out-of-sample variance than the critical-line optimiser, even on that
optimiser's own objective. It needs only daily closes. It is built (`research/strategies/hrp.py`,
tested to give inverse-variance weights for independent assets and to stop a duplicated asset
doubling its weight) and runs as `tools/rotation.py --mode hrp`, where each ETF holds a grid sleeve;
unmeasured. Verdict: worth testing; the caveat is DeMiguel et al. (2009): no optimiser consistently
beat 1/N out of sample, so equal weight is the null.

## The rule

### As published (López de Prado 2016)

```
1. distance d_ij = sqrt((1 - corr_ij) / 2); single-linkage hierarchical clustering
2. quasi-diagonalise: order assets by the dendrogram
3. recursive bisection: split the ordered list in two; allocate between halves in inverse
   proportion to each half's inverse-variance-portfolio variance; repeat within each half
```

Here: `hrp.hrp_weights(returns)`; `tools/rotation.py --mode hrp` sets sleeve weights from the
warm-up window.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Equal risk contribution | solve for equal marginal risk | RK61 |
| Inverse volatility | ignore correlations | RK129 |
| Linkage / distance choices | Ward, average linkage; other metrics | skfolio (A5) |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes of the universe | `multi_asset_closes` | correlations, variances (required) | sessions before the rebalance | present for core ETFs | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`).
* **Return / drawdown:** diversification by risk; holds less of the most volatile assets (TQQQ).
* **With the grid:** in `--mode hrp` every sleeve runs concurrently, which stretches the
  harness's additive-account approximation (deployed capital can exceed one account's).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Weights for grid sleeves | `python -m tools.rotation --mode hrp --universe QQQ RSP GLD USMV` | allowed | built, unmeasured |
| ETF allocator in the portfolio book | an `hrp` allocator wrapping `hrp_weights` | allowed; backtest only | not registered there |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any in-scope class with several assets | yes as an allocator | published (Monte Carlo, López de Prado 2016) | in scope |

## Evidence

### For

* **López de Prado (2016)**, *JPM* 42(4): addresses instability, concentration and
  underperformance of quadratic optimisers; needs no invertible covariance; lower out-of-sample
  variance than the critical-line algorithm in Monte Carlo experiments. (Abstract.) Simulations, not
  live results.

### Against, and what it means here

* Sensitive to window and distance metric; single linkage chains clusters (the CSV's caveat).
* Correlations converge in crashes, collapsing the tree.
* **DeMiguel, Garlappi & Uppal (2009)**: no optimiser consistently beat 1/N. (Abstract.)

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; data present. Pre-register `allocator` mode over the core spread, 252-session
window, monthly, against equal weight.

## Influence ranking

Unrated.

## Failure modes

1. **Correlation convergence** in crashes.
2. **Window sensitivity.**
3. **Additive-account approximation** in the sleeve harness.

## Related and equivalent algorithms

* [Risk Parity](risk-parity-equal-risk-contribution.md) (RK61), [Inverse Volatility](inverse-volatility-allocation.md)
  (RK129), [Global Minimum Variance](global-minimum-variance-portfolio.md) (RK60): risk-based
  allocators.
* [Equal-Weight Rebalancing](equal-weight-rebalancing.md) (RK117): the null.
* A5 (skfolio), Q13 (quant-trading's portfolio optimisation).

## Open questions

* Does HRP beat 1/N on the core spread out of sample?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* López de Prado, M. (2016). "Building Diversified Portfolios that Outperform Out of Sample."
  *Journal of Portfolio Management* 42(4), 59–69. Abstract.
* DeMiguel, V., Garlappi, L., Uppal, R. (2009). "Optimal Versus Naive Diversification." *Review of
  Financial Studies* 22(5), 1915–1953. Abstract.
* This repository: ledger A5; `research/strategies/hrp.py`; `tools/rotation.py`.
