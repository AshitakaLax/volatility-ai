---
name: global-minimum-variance-portfolio
title: Global Minimum-Variance Portfolio
description: >-
  Choose the long-only weights with the lowest estimated portfolio variance; it needs no
  expected returns, only a covariance matrix, and is the parent of minimum-volatility ETFs
  like USMV. Reach for it as a defensive allocator across ETFs in a multi-asset backtest book.
  It concentrates in whatever was calm or uncorrelated in the window (long bonds before 2022)
  and rarely beats equal weight reliably. Needs daily closes of the universe.
kind: algorithm
id: RK60
rank: 60
family: Portfolio construction / minimum variance
roles: [allocator]
inputs: [multi_asset_closes]
timeframe: monthly
asset_classes: [index_etfs, sector_etfs, bond_etfs, commodity_etfs, stock_universe]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:global_min_variance]
code: [research.strategies.allocator_library:global_min_variance, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.je_suis_tm_projects:markowitz_weights]
related: [Q13, RK18, RK56, RK61, RK66, RK117, RK129]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Global Minimum-Variance Portfolio

**Ledger ID RK60** · rank 60 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Pick the weights with the lowest estimated portfolio variance. It is the one point on the efficient
frontier that needs no expected-return forecasts, only a covariance matrix, which is why it survives
where mean-variance fails. In US stocks since 1968 the long-only version had about three-quarters of
the market's risk with higher average returns (Clarke et al. 2006). It needs daily closes of the
universe, present for the core ETFs. It is built as the `global_min_variance` allocator (252-session
covariance, long-only, backtest only), unmeasured. Verdict: candidate; the caveat is concentration
in whatever had the lowest variance in the window, and DeMiguel et al. (2009): no optimiser
consistently beat 1/N.

## The rule

### As published (Clarke, de Silva & Thorley 2006)

```
minimise w' Sigma w  subject to  sum w = 1, w >= 0 (long-only), optional caps per asset
Sigma: shrunk sample covariance (Ledoit-Wolf) over 1-5 years; rebalance monthly or quarterly
```

Here: `allocator_library.global_min_variance(closes, lookback=252)`; quant-trading's
`markowitz_weights(...)["min_variance"]` is the Q13 version.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Minimum-volatility ETF | an index product (USMV) | RK18 |
| Maximum diversification | maximise the diversification ratio | RK66 |
| HRP / ERC | risk-based without inversion / equal contributions | RK56, RK61 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes of the universe | `multi_asset_closes` | the covariance (required) | sessions before the rebalance | present for core ETFs | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`).
* **Return / drawdown:** low-volatility tilt; on the core spread it would hold mostly TLT and GLD,
  which made 2022 its worst case.
* **With the grid:** none directly.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF allocator | `python -m tools.portfolio_book --allocator global_min_variance --universe ...` | allowed; backtest only (roadmap §1) | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe` | yes | published (Clarke et al. 2006, US stocks) | in scope; universe missing |
| ETF classes | yes as an optimiser | mechanism | in scope |

## Evidence

### For

* **Clarke, de Silva & Thorley (2006)**, *JPM* 33(1): long-only minimum variance of US stocks since
  1968 had about three-fourths of the market's risk with higher returns. (Abstract.)
* **DeMiguel, Garlappi & Uppal (2009)**: minimum variance among the better of 14 optimisers.
  (Abstract and a citing summary.)

### Against, and what it means here

* Concentrates in low-volatility or correlated assets; estimated risk shifts fast (the CSV's caveat).
* None of the 14 optimisers consistently beat 1/N (DeMiguel et al. 2009).

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; data present. Pre-register `allocator` mode over the core spread, 252-session
window, monthly, against equal weight.

## Influence ranking

Unrated.

## Failure modes

1. **Bond concentration** before a rate shock (2022).
2. **Covariance estimation error** with short windows.

## Related and equivalent algorithms

* [Low-Volatility Equity](low-volatility-equity.md) (RK18): the ETF product form.
* [HRP](hierarchical-risk-parity-hrp.md) (RK56), [Risk Parity](risk-parity-equal-risk-contribution.md)
  (RK61), [Maximum Diversification](maximum-diversification-portfolio.md) (RK66),
  [Inverse Volatility](inverse-volatility-allocation.md) (RK129).
* [Equal-Weight Rebalancing](equal-weight-rebalancing.md) (RK117): the null.

## Open questions

* Does it beat 1/N on the core spread out of sample?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Clarke, R., de Silva, H., Thorley, S. (2006). "Minimum-Variance Portfolios in the U.S. Equity
  Market." *Journal of Portfolio Management* 33(1), 10–24. Abstract.
* DeMiguel, V., Garlappi, L., Uppal, R. (2009). "Optimal Versus Naive Diversification." *Review of
  Financial Studies* 22(5), 1915–1953. Abstract.
* This repository: `research/catalog/je_suis_tm_projects.py` (`markowitz_weights`), ledger Q13.
