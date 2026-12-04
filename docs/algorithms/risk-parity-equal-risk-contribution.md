---
name: risk-parity-equal-risk-contribution
title: Risk Parity / Equal Risk Contribution
description: >-
  Weight assets so each contributes the same share of portfolio risk (ERC), classically then
  levered to a target volatility so the larger bond weight earns enough. Reach for the
  unlevered long-only weights as an allocator across ETFs; borrowing to lever is out of
  scope, and the classic levered form had its worst case in 2022 when stocks and bonds fell
  together. Risk contributions jump when correlations do. Needs daily closes of the universe.
kind: algorithm
id: RK61
rank: 61
family: Portfolio construction / risk parity
roles: [allocator]
inputs: [multi_asset_closes]
timeframe: monthly
asset_classes: [index_etfs, bond_etfs, commodity_etfs, sector_etfs, futures]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:equal_risk_contribution]
code: [research.strategies.allocators:equal_risk_contribution, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.strategies.hrp:hrp_weights]
related: [A5, RK56, RK60, RK95, RK99, RK129, RK117]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Risk Parity / Equal Risk Contribution

**Ledger ID RK61** · rank 61 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Weight assets so each contributes the same share of portfolio risk, then (in the classic form) lever
the whole book to a target volatility. Because bonds are less volatile, an equal-risk book holds much
more of them than a 60/40, and the leverage brings the return back. Asness, Frazzini & Pedersen
(2012) justify it by leverage aversion: investors who will not borrow overpay for risky assets. It
needs daily closes of the universe, present for the core ETFs. The unlevered weights are built as the
`equal_risk_contribution` allocator (backtest only), unmeasured; HRP is the related built allocator.
Verdict: candidate, unlevered; the caveat is that risk contributions change suddenly when
correlations jump, and the classic levered form failed in 2022.

## The rule

### As published (Maillard, Roncalli & Teiletche 2010)

```
risk contribution RC_i = w_i x (Sigma w)_i / sqrt(w' Sigma w)
solve for w >= 0, sum w = 1 with RC_i equal for all i          # ERC
special case (zero correlations): w_i proportional to 1 / sigma_i   # inverse volatility
classic risk parity: then lever the book to a target volatility (e.g. 10%)
```

Here: `allocators.equal_risk_contribution` solves the ERC weights over a trailing window, long-only,
unlevered.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Inverse volatility | ignores correlations | RK129 |
| HRP | tree-based | RK56 |
| Tail-risk parity | equal CVaR contributions | RK95 |
| Conformally constrained | prediction-set bounds on risk | RK99 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes of the universe | `multi_asset_closes` | the covariance (required) | sessions before the rebalance | present for core ETFs | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`).
* **Return / drawdown:** unlevered, a low-volatility, bond-heavy mix with modest return; on the core
  spread TQQQ gets a tiny weight.
* **With the grid:** none directly.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Unlevered ERC allocator | `python -m tools.portfolio_book --allocator equal_risk_contribution --universe ...` | allowed; backtest only (roadmap §1) | built, unmeasured |
| Levered risk parity | — | excluded: borrowing | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `bond_etfs`, `commodity_etfs` | yes | published (Asness et al. 2012; Maillard et al. 2010) | in scope |
| `sector_etfs` | yes as an optimiser | mechanism | in scope |
| `futures` | yes (practitioner home) | practitioner | out of scope |

## Evidence

### For

* **Maillard, Roncalli & Teiletche (2010)**, *JPM* 36(4): ERC's volatility lies between minimum
  variance and equal weight. (Summaries.)
* **Asness, Frazzini & Pedersen (2012)**, *FAJ* 68(1): leverage aversion makes safer assets offer
  higher risk-adjusted returns. (Abstract; the authors' firm offers risk-parity funds.)

### Against, and what it means here

* Contested in the same journal: Goldberg and co-authors, "Will My Risk Parity Outperform?" (2012).
  (Index records.)
* Contributions jump with correlations; the levered bond leg was its worst case in 2022.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; data present. Pre-register `allocator` mode over the core spread, 252-session
window, monthly, against equal weight and HRP.

## Influence ranking

Unrated.

## Failure modes

1. **Correlation breaks** (2022 stocks and bonds together).
2. **Low return** without leverage.

## Related and equivalent algorithms

* [HRP](hierarchical-risk-parity-hrp.md) (RK56), [Inverse Volatility](inverse-volatility-allocation.md)
  (RK129), [Global Minimum Variance](global-minimum-variance-portfolio.md) (RK60).
* [Asymmetric Tail-Risk Parity](asymmetric-tail-risk-parity-allocation.md) (RK95),
  [Conformally Constrained Risk Parity](conformally-constrained-risk-parity-portfolio.md) (RK99).

## Open questions

* ERC, HRP, minimum variance and 1/N on one universe fixed in advance: which wins out of sample?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Maillard, S., Roncalli, T., Teiletche, J. (2010). "The Properties of Equally Weighted Risk
  Contribution Portfolios." *Journal of Portfolio Management* 36(4), 60–70. Summaries.
* Asness, C., Frazzini, A., Pedersen, L. H. (2012). "Leverage Aversion and Risk Parity." *Financial
  Analysts Journal* 68(1), 47–59. Abstract.
* The CSV's own reference: <https://github.com/PyPortfolio/PyPortfolioOpt>.
