---
name: arrival-price-adaptive-limit-vs-market-execution
title: Arrival-Price Adaptive Limit-vs-Market Execution
description: >-
  Choose between a resting limit and a marketable order from the drift since the order
  arrived, urgency, volatility and the quantity left, judged by implementation shortfall (the
  gap between the decision price and the fill). The engine already prices orders by purpose
  (grid buys rest at their trigger; must-fill orders cross within a cap); the useful addition
  is measuring live shortfall against trigger prices. No arrival-price model exists. Needs live
  quotes and fills.
kind: algorithm
id: RK250
rank: 250
family: Execution
roles: [execution]
inputs: [quotes_l1, portfolio_state]
timeframe: tick
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, futures, fx]
project_fit: in_use
implemented: partial
strategy_ids: []
code: [engine.execution.limit_pricing:grid_buy, engine.execution.limit_pricing:marketable_buy]
related: [RK244, RK366, RK363]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Arrival-Price Adaptive Limit-vs-Market Execution

**Ledger ID RK250** · rank 250 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Decide between a resting limit and a marketable order using how far the price has moved since the order
arrived, urgency, volatility and the quantity left, and judge the result by implementation shortfall (Perold
1988): the gap between the paper portfolio at the decision price and what was filled. Limits risk not filling
and adverse selection; market orders pay the spread and impact. It needs live quotes and fills. The engine
already prices orders by purpose (`limit_pricing.grid_buy` rests at the trigger, `marketable_buy` /
`marketable_sell` cross within a cap; notional market orders in regular hours on Alpaca, limits outside).
Verdict: in use (partial); the useful addition is measurement: compare journaled live fills with each trigger
to get the book's real shortfall. The CSV's reference could not be identified.

## The rule

```text
arrival price p0 at decision; shortfall = side x (fill - p0) x qty + opportunity cost of unfilled qty
adaptive: if price drifts away and urgency is high -> cross the spread; if favourable -> keep resting
here: grid buy = resting limit at the trigger; must-fill = marketable limit capped at a premium
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Implementation shortfall schedule | Almgren-Chriss | RK366 |
| Liquidity-aware aggressiveness | spread / depth adaptive | RK244 |
| TWAP | time slicing | RK363 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Live quotes | `quotes_l1` | the choice (required) | at order time | live only; no history | Alpaca quotes for research (ask the user) |
| Fills and triggers | `portfolio_state` | shortfall measurement | journaled | present (live journals) | — |

## How it influences the outcome

* **Channel:** cost and fill quality (`execution`).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Purpose-based order pricing | `engine/execution/limit_pricing.py` | allowed | built, live |
| Shortfall measurement | journaled fills vs trigger prices | n/a | not built |
| Arrival-price adaptive choice | — | allowed | deferred (roadmap item 2) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any traded instrument | as an execution policy | published (Perold 1988) | in scope where traded |

## Evidence

### For

* **Perold (1988)**, *JPM* 14(3): the implementation-shortfall benchmark. (Not re-checked.)
* **Almgren & Chriss (2001)**: the impact-versus-risk schedule. (See RK244.)

### Against, and what it means here

* Every fill model must be benchmarked against realised shortfall (the CSV's caveat).
* The CSV's reference (doi 10.1080/14697688.2015.1032543) was not identified.

### What this repository has measured

Nothing on live shortfall.

## Evaluation

Not screened (execution). Measure realised shortfall from live journals by session window.

## Influence ranking

Unrated.

## Failure modes

1. **Non-fills** of resting limits in fast markets.

## Related and equivalent algorithms

* [Liquidity-Aware Adaptive Execution](liquidity-aware-adaptive-execution.md) (RK244),
  [Implementation Shortfall](implementation-shortfall-almgren-chriss.md) (RK366), [TWAP](twap-execution.md)
  (RK363).

## Open questions

* What is the live book's average shortfall per grid fill?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Perold, A. F. (1988). "The Implementation Shortfall: Paper versus Reality." *Journal of Portfolio
  Management* 14(3). Not re-checked.
* This repository: `engine/execution/limit_pricing.py`, `engine/brokers/alpaca_broker.py`,
  `engine/roadmap.md` (item 2).
