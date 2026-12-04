---
name: top-k-with-dropout-portfolio-rotation
title: Top-K with Dropout Portfolio Rotation
description: >-
  Qlib's portfolio rule: hold the top K assets by a score, but replace at most N of them per
  rebalance (sell the worst-ranked holdings, buy the best-ranked non-holdings). A turnover
  limiter for any ranking signal, not a signal itself. Reach for it to cap switching in a
  multi-ETF rotation, where each switch out of a grid sleeve is a regime exit. No independent
  study exists; its value depends on the signal, K, N and costs. Needs daily closes.
kind: algorithm
id: RK216
rank: 216
family: Portfolio construction / turnover control
roles: [allocator]
inputs: [multi_asset_closes]
timeframe: weekly
asset_classes: [stock_universe, sector_etfs, index_etfs]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:topk_dropout]
code: [research.strategies.allocator_library:topk_dropout, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.allocation:topk_dropout]
related: [RK7, RK214, X3]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Top-K with Dropout Portfolio Rotation

**Ledger ID RK216** · rank 216 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Qlib's portfolio rule: hold the top K assets by forecast score, but at each rebalance replace at most N of
them (sell the worst-ranked holdings, buy the best-ranked non-holdings). It is a turnover limiter for a
ranking signal, not a signal; no study beyond Qlib's documentation and benchmarks was found. It needs daily
closes. It is built as the `topk_dropout` allocator (momentum score, backtest only), unmeasured. Verdict:
reference only; useful if X3's rotation is widened to hold more than one ETF, since each switch there
liquidates a grid sleeve.

## The rule

```text
each rebalance: rank by score; sell up to N held names ranked worst; buy the N best names not held; hold K in total
```

Here: `allocator_library.topk_dropout` ranks by `lookback`-session momentum (`allocation.topk_dropout`).

### Variants

| Variant | What changes | Source |
|---|---|---|
| Plain top-k | replace freely | RK7 |
| Learned score | a ranker as the score | RK214 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | the score (required) | sessions before the rebalance | present for core ETFs | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`); lower turnover than plain top-k.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF rotation with a turnover cap | `python -m tools.portfolio_book --allocator topk_dropout` | allowed; backtest only (roadmap §1) | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any ranked universe | as a turnover control | documentation (Qlib) | in scope |

## Evidence

### For

* Qlib's `TopkDropoutStrategy`, used in its published benchmarks. (Documentation.)

### Against, and what it means here

* **No independent study**; value depends on the signal, K, N and costs (the CSV's caveat).

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; compare against `cross_sectional_momentum` with the same score, reporting turnover beside
returns.

## Influence ranking

Unrated.

## Failure modes

1. **Holding losers** the cap prevents replacing.

## Related and equivalent algorithms

* [Cross-Sectional Momentum](cross-sectional-momentum.md) (RK7), [XGBoost Ranking](xgboost-cross-sectional-ranking.md)
  (RK214), X3.

## Open questions

* None until a multi-holding rotation exists.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Microsoft Qlib, strategy documentation (`TopkDropoutStrategy`) and portfolio examples (the CSV's
  references).
