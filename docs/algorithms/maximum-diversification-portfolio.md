---
name: maximum-diversification-portfolio
title: Maximum-Diversification Portfolio
description: >-
  Choose long-only weights that maximise the diversification ratio (weighted-average asset
  volatility over portfolio volatility), so held assets' risks cancel (Choueifaty &
  Coignard). Reach for it as a return-free allocator across ETFs, mainly as a robustness check
  beside minimum variance, ERC and HRP, which give similar weights on a few assets.
  Covariance-dependent, diversification vanishes when correlations spike, and independent
  evidence is thin. Needs daily closes of the universe.
kind: algorithm
id: RK66
rank: 66
family: Portfolio construction / diversification
roles: [allocator]
inputs: [multi_asset_closes]
timeframe: monthly
asset_classes: [index_etfs, sector_etfs, bond_etfs, commodity_etfs, stock_universe]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:max_diversification]
code: [research.strategies.allocator_library:max_diversification, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.allocation:max_diversification_weights, research.catalog.allocation:diversification_ratio]
related: [RK60, RK61, RK56, RK129]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Maximum-Diversification Portfolio

**Ledger ID RK66** · rank 66 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Choose weights that maximise the diversification ratio: the weighted-average volatility of the assets
divided by the portfolio's volatility. The ratio is high when the book holds assets whose risks
cancel. Choueifaty & Coignard (2008) introduced it as a forecast-free alternative to cap-weighting;
every asset it holds has the same correlation with the portfolio. It needs daily closes of the
universe, present for the core ETFs. Built as the `max_diversification` allocator (252-session
covariance, backtest only), unmeasured. Verdict: reference only; on four or five assets it gives
weights close to ERC and HRP, so testing it is a robustness check, and its independent evidence is
thinner than minimum variance's (the authors' firm markets it).

## The rule

### As published (Choueifaty & Coignard 2008)

```
DR(w) = (w . sigma) / sqrt(w' Sigma w)
maximise DR(w) subject to sum w = 1, w >= 0
```

Here: `allocator_library.max_diversification(closes, lookback=252)`.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Minimum variance | minimise variance instead | RK60 |
| ERC / HRP | equal risk contributions / tree bisection | RK61, RK56 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | σ and Σ (required) | sessions before the rebalance | present for core ETFs | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`); none on the grid.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF allocator | `python -m tools.portfolio_book --allocator max_diversification --universe ...` | allowed; backtest only (roadmap §1) | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any multi-asset universe | as an optimiser | published (method) | in scope |

## Evidence

### For

* **Choueifaty & Coignard (2008)**, *JPM* 35(1): the diversification ratio and the Most-Diversified
  Portfolio, compared with cap-weighted, equal-weight and minimum-variance portfolios. (Abstract.)
* **Choueifaty, Froidure & Reynier (2013)**: every held asset has the same positive correlation with
  the portfolio, equal to the inverse of its diversification ratio. (Abstract and summary.)

### Against, and what it means here

* Covariance-dependent; diversification disappears in correlation spikes (the CSV's caveat).
* The authors' firm (TOBAM) markets it; independent out-of-sample evidence is thinner.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; data present. Run beside RK60, RK61 and RK56 in `allocator` mode on the core spread
as one family against equal weight.

## Influence ranking

Unrated.

## Failure modes

1. **Correlation spikes** erase the diversification it targets.
2. **Estimation error** in Σ.

## Related and equivalent algorithms

* [Global Minimum Variance](global-minimum-variance-portfolio.md) (RK60), [Risk Parity](risk-parity-equal-risk-contribution.md)
  (RK61), [HRP](hierarchical-risk-parity-hrp.md) (RK56), [Inverse Volatility](inverse-volatility-allocation.md)
  (RK129).

## Open questions

* None beyond the allocator family's.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Choueifaty, Y., Coignard, Y. (2008). "Toward Maximum Diversification." *Journal of Portfolio
  Management* 35(1), 40–51. Abstract.
* Choueifaty, Y., Froidure, T., Reynier, J. (2013). "Properties of the Most Diversified Portfolio."
  *Journal of Investment Strategies*. Abstract.
* The CSV's own references: skfolio, Riskfolio-Lib.
