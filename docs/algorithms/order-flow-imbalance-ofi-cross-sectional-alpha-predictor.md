---
name: order-flow-imbalance-ofi-cross-sectional-alpha-predictor
title: Order-Flow Imbalance (OFI) Cross-Sectional Alpha Predictor
description: >-
  Net the changes in bid and ask queue sizes at the best quotes (order-flow imbalance); over
  short intervals it explains most price changes, linearly, scaled by depth. As alpha it lasts
  seconds and needs Level 1 (or Level 2) quote history; the cross-sectional form needs many
  stocks. A sell-side OFI burst could pause grid buys for a minute, but with no historical
  quotes it cannot be backtested here first. Single-instrument OFI is research code.
kind: algorithm
id: RK252
rank: 252
family: Microstructure / order flow
roles: [signal, entry_gate, forecaster]
inputs: [quotes_l1, order_book_l2]
timeframe: tick
asset_classes: [individual_stocks, stock_universe, index_etfs, leveraged_etfs, futures]
project_fit: candidate
implemented: partial
strategy_ids: []
code: [research.strategies.microstructure:ofi, research.strategies.microstructure:ofi_events]
related: [C-MS1, RK306, RK322, RK253, RK204]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Order-Flow Imbalance (OFI) Cross-Sectional Alpha Predictor

**Ledger ID RK252** · rank 252 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Order-flow imbalance (OFI) nets the changes in bid and ask queue sizes at the best quotes. Over short
intervals it explains most price changes, linearly, with a slope inversely proportional to depth, in 50 NYSE
stocks (Cont, Kukanov & Stoikov 2014); multi-level and cross-asset versions extend it. As alpha it lasts
seconds. It needs Level 1 quote history (Level 2 for multi-level), which the repository does not hold; the
live loop has a quote stream (Alpaca, Fidelity). Single-instrument OFI is research code (`microstructure.ofi`,
C-MS1); no cross-sectional model exists. Verdict: candidate as a short-lived buy pause on live quotes; it
cannot be backtested here until quote history exists (roadmap item 3).

## The rule

### As published (Cont, Kukanov & Stoikov 2014)

```text
e_n = 1{b_n >= b_(n-1)} q^b_n - 1{b_n <= b_(n-1)} q^b_(n-1) - 1{a_n <= a_(n-1)} q^a_n + 1{a_n >= a_(n-1)} q^a_(n-1)
OFI over [t, t + dt] = sum e_n; dP ~ beta x OFI / depth
cross-sectional: rank stocks by normalised OFI; gate here: pause buys after a strong negative OFI burst
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Micro-price | imbalance-weighted mid | RK306 |
| Book imbalance | queue sizes, not changes | RK322 |
| Volume-clock imbalance | trade-classified volume | RK253 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Best bid/ask and sizes | `quotes_l1` | OFI (required) | event time | missing (live only) | Alpaca quotes or a vendor (ask the user; roadmap §3) |
| Depth | `order_book_l2` | multi-level OFI | event time | missing | a depth feed (ask the user) |

## How it influences the outcome

* **Channel:** a seconds-horizon `forecaster`; as a gate, buy timing.
* **With the grid:** avoids buying into an active sell burst; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Buy pause on live quotes | `microstructure.ofi` over the live quote stream | allowed | not wired |
| Cross-sectional alpha | — | allowed but needs many stocks and depth | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `individual_stocks` | yes (price impact) | published (50 NYSE stocks) | in scope; data missing |
| `index_etfs`, `leveraged_etfs`, `futures` | mechanism | futures out of scope |

## Evidence

### For

* **Cont, Kukanov & Stoikov (2014)**, *JFEc* 12(1): short-interval price changes mainly driven by OFI at the
  best quotes; linear; slope inversely proportional to depth; robust across stocks and time scales.
  (Abstract.)

### Against, and what it means here

* Heavy data and compute for multi-level, multi-stock OFI; seconds horizon (the CSV's caveat).

### What this repository has measured

Nothing; no quote history.

## Evaluation

Not evaluated; blocked on `quotes_l1` (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Horizon mismatch:** seconds of alpha against minute-level decisions.

## Related and equivalent algorithms

* [Micro-Price Queue Imbalance](microprice-queue-imbalance-signal.md) (RK306),
  [Order-Book Imbalance](order-book-imbalance-signal.md) (RK322),
  [Volume-Clock Imbalance](information-driven-volume-clock-imbalance-momentum.md) (RK253),
  [Lead-Lag](lead-lag-cross-asset-predictive-trading.md) (RK204).
* C-MS1.

## Open questions

* Would a live OFI pause change fills enough to matter for minute-level grid buys?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Cont, R., Kukanov, A., Stoikov, S. (2014). "The Price Impact of Order Book Events." *Journal of Financial
  Econometrics* 12(1), 47–88. <https://arxiv.org/abs/1011.6402>. Abstract.
* This repository: `research/strategies/microstructure.py`, ledger C-MS1, `engine/roadmap.md` (item 3).
