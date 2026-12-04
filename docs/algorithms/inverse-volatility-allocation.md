---
name: inverse-volatility-allocation
title: Inverse-Volatility Allocation
description: >-
  Weight assets inversely to their recent volatility so each carries similar risk: the simplest
  risk-parity rule across assets, and volatility targeting for a single asset. Reach for it as
  the first allocator after 1/N in a multi-ETF book; its single-asset form is already the grid's
  `vol_target` lever (S4). It ignores correlations and its volatility estimates lag regime
  changes. Needs daily closes.
kind: algorithm
id: RK129
rank: 129
family: Portfolio construction / risk parity
roles: [allocator, sizer]
inputs: [multi_asset_closes, realized_volatility]
timeframe: monthly
asset_classes: [index_etfs, sector_etfs, bond_etfs, commodity_etfs, leveraged_etfs, stock_universe]
project_fit: in_use
implemented: "yes"
strategy_ids: [book:inverse_volatility, hf_entry_gated]
code: [research.strategies.allocators:inverse_volatility, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.strategies.hrp:hrp_weights]
related: [RK22, RK61, RK56, RK117, RK18, A5]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Inverse-Volatility Allocation

**Ledger ID RK129** · rank 129 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Weight assets inversely to their volatility so each carries similar risk. Across assets it is the simplest
risk-parity rule (ERC with zero correlations); for a single asset it is volatility targeting, which has
good evidence for equities (RK2, RK22) and is the grid's `vol_target` lever (S4), measured on TQQQ. It needs
daily closes, present for the core ETFs. The cross-asset form is the `inverse_volatility` allocator
(backtest only), unmeasured; HRP uses inverse-variance weights inside clusters. Verdict: in use in its
single-asset form; across assets it is the natural first allocator after 1/N; the caveat is that it ignores
correlations.

## The rule

```
w_i = (1 / sigma_i) / sum_j (1 / sigma_j)      # sigma from a trailing window of daily returns
rebalance monthly
single asset: exposure = sigma_target / sigma (S4)
```

Here: `allocators.inverse_volatility`.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Equal risk contribution | includes correlations | RK61 |
| HRP | inverse variance within clusters | RK56 |
| Volatility targeting | single asset | RK22 / S4 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | σ per asset (required) | sessions before the rebalance | present for core ETFs | — |
| Realized volatility | `realized_volatility` | σ | trailing window | present | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`); for one asset, size (`sizer`).
* **Return / drawdown:** low-volatility assets dominate; TQQQ gets about a third of QQQ's weight.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF allocator | `python -m tools.portfolio_book --allocator inverse_volatility` | allowed; backtest only (roadmap §1) | built, unmeasured |
| Grid lot sizer | `hf_entry_gated` `vol_target` (S4) | allowed | built, measured (RK22) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| multi-asset ETF universes | yes as an allocator | published (risk-based strategies) | in scope |
| `leveraged_etfs` | as volatility targeting | measured (S4 on TQQQ) | in scope |

## Evidence

### For

* **Leote de Carvalho, Lu & Moulin (2012)**, *JPM* 38(3): equal-risk weighting tilts toward small caps; the
  defensive strategies toward low beta. (Secondary summary.)

### Against, and what it means here

* Ignores correlations; volatility estimates lag regime changes.

### What this repository has measured

* The single-asset form: S4 on TQQQ (see [RK22](volatility-targeting-risk-scaling.md)).

## Evaluation

Not evaluated as an allocator; `allocator` mode over the core spread against equal weight is the screen.

## Influence ranking

Unrated.

## Failure modes

1. **Correlated assets** double-counted.
2. **Volatility lag** at regime changes.

## Related and equivalent algorithms

* [Volatility Targeting](volatility-targeting-risk-scaling.md) (RK22): the single-asset form.
* [Risk Parity](risk-parity-equal-risk-contribution.md) (RK61), [HRP](hierarchical-risk-parity-hrp.md)
  (RK56), [Equal Weight](equal-weight-rebalancing.md) (RK117), [Low-Volatility Equity](low-volatility-equity.md)
  (RK18).

## Open questions

* Does it beat 1/N on the core spread?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Leote de Carvalho, R., Lu, X., Moulin, P. (2012). "Demystifying Equity Risk-Based Strategies." *Journal
  of Portfolio Management* 38(3). Secondary summary.
