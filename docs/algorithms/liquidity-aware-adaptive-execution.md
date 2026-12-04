---
name: liquidity-aware-adaptive-execution
title: Liquidity-Aware Adaptive Execution
description: >-
  Execution algorithms that adjust aggressiveness and child-order timing to live spreads,
  depth, volume, volatility and the deadline, trading market impact against timing risk
  (Almgren-Chriss). This book's orders are small against TQQQ's volume, so impact is negligible;
  what matters is not paying a wide spread, which the live loop already handles (grid buys skip
  while the spread exceeds `live.orders.max_spread`). Adaptive execution is roadmap item 2.
  Needs live quotes.
kind: algorithm
id: RK244
rank: 244
family: Execution
roles: [execution]
inputs: [quotes_l1, ohlcv_intraday]
timeframe: tick
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, fx, futures]
project_fit: in_use
implemented: partial
strategy_ids: []
code: [engine.execution.limit_pricing:grid_buy, engine.execution.limit_pricing:marketable_buy]
related: [RK366, RK363, RK250, RK59]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Liquidity-Aware Adaptive Execution

**Ledger ID RK244** · rank 244 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Execution algorithms adjust aggressiveness and child-order timing to live spreads, depth, volume, volatility
and the deadline, trading off market impact against the risk of the price moving before the order completes
(Almgren & Chriss 2001). A 2020 BIS study found they improve FX market functioning but shift execution risk to
end users. It needs live quotes: the live loop reads them (Fidelity Level 1, Alpaca), but no historical quote
data exists for research. This project's orders are small against TQQQ's volume, so slicing buys nothing;
what matters is the spread, and that half is in use: `limit_pricing.grid_buy` skips grid buys while the
spread exceeds `live.orders.max_spread`, and `marketable_buy` caps a must-fill order's premium. Verdict: in
use (partial); full adaptive execution is deferred (engine/roadmap.md item 2).

## The rule

```text
Almgren-Chriss: minimise E[cost] + lambda Var[cost] over the schedule x_1..x_N, given temporary and permanent impact
adaptive: speed up when spreads are tight and depth is good; slow down or wait when wide
here: no grid buy while (ask - bid) / mid > max_spread; marketable orders capped at a premium over the quote
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Implementation shortfall | the Almgren-Chriss schedule | RK366 |
| TWAP | time-sliced | RK363 |
| Limit vs market choice | arrival-price adaptive | RK250 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Live quotes | `quotes_l1` | spread and depth (required) | at order time | live only (`engine/core/quotes.py`); no history | Alpaca quotes for research (ask the user) |
| Minute bars | `ohlcv_intraday` | volume and volatility context | completed bars | present | — |

## How it influences the outcome

* **Channel:** cost and fill quality (`execution`), not exposure.
* **With the grid:** skipping buys in wide spreads avoids paying for thin extended-hours books; at the
  cost of occasional missed lots.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Spread gate on grid buys | `live.orders.max_spread` | allowed | built, live |
| Premium cap on must-fill orders | `limit_pricing.marketable_buy` | allowed | built, live |
| Adaptive slicing | — | allowed | deferred (roadmap item 2) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `fx` | yes | published (BIS 2020) | out of scope |
| `index_etfs`, `leveraged_etfs`, `individual_stocks` | the spread gate, yes | built here | in scope |

## Evidence

### For

* **Almgren & Chriss (2001)**, *Journal of Risk* 3(2): the impact/timing-risk frontier. (Not re-checked.)
* **BIS Markets Committee (2020)**, Paper 13 (the CSV's reference): algorithms improve market functioning,
  transfer execution risk to users, raise the bar for data and tools. (Report summary.)

### Against, and what it means here

* Objectives trade cost, completion risk and leakage; vendor methods differ (the CSV's caveat).
* *For this project:* order size makes impact negligible.

### What this repository has measured

Nothing on slippage against arrival price; no quote history exists to measure it (roadmap §2–3).

## Evaluation

Not screened: execution has no exposure analogue. Measure slippage against arrival price on live fills.

## Influence ranking

Unrated.

## Failure modes

1. **Missed lots** when spreads stay wide.

## Related and equivalent algorithms

* [Implementation Shortfall](implementation-shortfall-almgren-chriss.md) (RK366), [TWAP](twap-execution.md)
  (RK363), [Arrival-Price Limit vs Market](arrival-price-adaptive-limit-vs-market-execution.md) (RK250),
  [Liquidity Factor](liquidity-factor.md) (RK59).

## Open questions

* What do live fills cost against arrival price, by session window?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Almgren, R., Chriss, N. (2001). "Optimal execution of portfolio transactions." *Journal of Risk* 3(2).
  Not re-checked.
* BIS Markets Committee (2020). "FX execution algorithms and market functioning." Markets Committee Papers
  No 13. <https://www.bis.org/publ/mktc13.htm>. Summary.
* This repository: `engine/execution/limit_pricing.py`, `engine/trading/live_trading_loop.py`,
  `engine/roadmap.md` (item 2).
