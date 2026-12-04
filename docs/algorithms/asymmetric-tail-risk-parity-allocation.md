---
name: asymmetric-tail-risk-parity-allocation
title: Asymmetric Tail-Risk Parity Allocation
description: >-
  Equalise each asset's contribution to expected shortfall (or downside semivariance) instead of
  variance, so only losses count (CVaR risk budgets, Boudt, Carl & Peterson). Reach for it as a
  variant of risk parity across ETFs in a backtest book. Tail estimates need long samples,
  equalising tails in a sample without a bond crash overweights bonds, and no out-of-sample
  comparison with ordinary risk parity was found. Needs daily closes of the universe.
kind: algorithm
id: RK95
rank: 95
family: Portfolio construction / risk parity
roles: [allocator]
inputs: [multi_asset_closes]
timeframe: monthly
asset_classes: [index_etfs, bond_etfs, commodity_etfs, sector_etfs]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:tail_risk_parity]
code: [research.strategies.allocator_library:tail_risk_parity, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.allocation:downside_risk_parity, research.catalog.allocation:cvar_risk_parity]
related: [RK61, RK53, RK88, RK99, RK56]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Asymmetric Tail-Risk Parity Allocation

**Ledger ID RK95** · rank 95 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Risk parity (RK61) equalises each asset's contribution to *variance*, treating upside and downside alike.
This variant equalises contributions to a downside measure instead: semivariance or expected shortfall.
The ES version has a clear source, CVaR risk budgets (Boudt, Carl & Peterson 2013), and a recent
CVaR-based risk parity with ML forecasts (Sheng et al. 2025); no study of the semivariance form, and none
showing either beats ordinary risk parity out of sample, was found. It needs daily closes, present for
the core ETFs. It is built as the `tail_risk_parity` allocator (504-session ES at α = 0.95, backtest
only), unmeasured. Verdict: reference only; the caveat is a decade's tails rest on a few crises.

## The rule

### As published (Boudt, Carl & Peterson 2013)

```
ES contribution:  ES_i = w_i x dES(w)/dw_i        # Euler decomposition, sums to portfolio ES
solve for w >= 0, sum w = 1 with ES_i equal (or each ES_i <= a budget)
semivariance form: replace Sigma with the downside semicovariance matrix in the ERC problem
```

Here: `allocator_library.tail_risk_parity(closes, lookback=504, alpha=0.95)` via
`allocation.cvar_risk_parity`; `downside_risk_parity` is the semivariance form.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Variance ERC | symmetric risk | RK61 |
| Minimum CVaR | minimise rather than equalise | RK53 |
| Conformal bounds | prediction-set risk budgets | RK99 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | ES estimates (required) | sessions before the rebalance | present for core ETFs | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF allocator | `python -m tools.portfolio_book --allocator tail_risk_parity` | allowed; backtest only (roadmap §1) | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| multi-asset ETF universes | as an optimiser | published (method) | in scope |

## Evidence

### For

* **Boudt, Carl & Peterson (2013)**, *Journal of Risk* 15(3): minimising the largest ES contribution and
  bounding each. (Index record and a citing description.)
* **Boudt, Peterson & Croux**: modified ES for non-normal returns and per-holding decomposition.
  (Abstract.)
* **Sheng et al. (2025)**, *PBFJ* 93: CVaR-based risk parity with ML forecasts. (Abstract.)

### Against, and what it means here

* No source for the semivariance form; no out-of-sample comparison with variance risk parity. The
  owner-supplied answer cites Roncalli (2013) and Qian (2011), both general risk-budgeting works.
* Tail estimates need long samples; without a bond crash in the sample, bonds are overweighted (2022).

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; run with RK61 and RK53 as one family in `allocator` mode on the core spread, against equal
weight.

## Influence ranking

Unrated.

## Failure modes

1. **Sample-dependent tails.**
2. **Bond overweight** before a rate shock.

## Related and equivalent algorithms

* [Risk Parity](risk-parity-equal-risk-contribution.md) (RK61), [CVaR Optimization](cvar-expected-shortfall-optimization.md)
  (RK53), [DRO CVaR](distributionally-robust-cvar-allocation.md) (RK88),
  [Conformally Constrained Risk Parity](conformally-constrained-risk-parity-portfolio.md) (RK99),
  [HRP](hierarchical-risk-parity-hrp.md) (RK56).

## Open questions

* Does it beat variance ERC out of sample on the core spread?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Boudt, K., Carl, P., Peterson, B. G. (2013). "Asset Allocation with Conditional Value-at-Risk Budgets."
  *Journal of Risk* 15(3), 39–68. Index record and a citing description.
* Sheng et al. (2025). CVaR-based risk parity with machine-learning forecasts. *Pacific-Basin Finance
  Journal* 93. Abstract.
* The CSV's own references: Riskfolio-Lib, PyPortfolioOpt.
