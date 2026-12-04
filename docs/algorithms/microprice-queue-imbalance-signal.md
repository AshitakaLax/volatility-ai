---
name: microprice-queue-imbalance-signal
title: Microprice / Queue-Imbalance Signal
description: >-
  Shift the mid toward the thinner queue: the weighted mid, or Stoikov's estimated micro-price
  (the expected near-future mid given imbalance and spread). Queue imbalance predicts the next
  tick for large-tick stocks such as TQQQ, but the horizon is ticks to seconds and a DAX
  replication failed. With no historical quotes it cannot be backtested; reach for it as a
  logging exercise at live grid triggers. Research code; needs Level 1 quotes with sizes.
kind: algorithm
id: RK306
rank: 306
family: Microstructure / order book
roles: [execution, forecaster]
inputs: [quotes_l1, order_book_l2]
timeframe: tick
asset_classes: [individual_stocks, index_etfs, leveraged_etfs, futures]
project_fit: reference_only
implemented: research
strategy_ids: []
code: [research.strategies.microstructure:micro_price, research.strategies.microstructure:depth_imbalance]
related: [C-MS2, RK322, RK252, RK276]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Microprice / Queue-Imbalance Signal

**Ledger ID RK306** · rank 306 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

The micro-price adjusts the mid toward the side with less queued size, because a thin queue is more likely to
be depleted next. Its simplest form weights each quote by the opposite side's size; Stoikov's (2018) version
is the expected near-future mid estimated from imbalance and spread, built to be a martingale and a better
short-term predictor than the mid. Gould & Bonart (2016) find queue imbalance most informative for large-tick
stocks (TQQQ is one); a DAX replication did not find Stoikov's improvement. It needs Level 1 quotes with
sizes, live only here. The weighted mid and depth imbalance are research code (C-MS2). Verdict: reference
only; the horizon is seconds, so the useful step is logging imbalance at live grid triggers and comparing with
fills, not a trading change.

## The rule

### As published

```text
imbalance I = Q_bid / (Q_bid + Q_ask)                      # L1 queue sizes
weighted mid = I * ask + (1 - I) * bid                        # the repo's micro_price
Stoikov: P_micro = mid + g(I, spread), g estimated so that P_micro is a martingale
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Order-book imbalance | deeper levels | RK322 |
| OFI | changes in queues | RK252 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Quotes with sizes | `quotes_l1` | I and the micro-price (required) | event time | live only (Alpaca, Fidelity) | ask the user for history (roadmap §3) |
| Depth | `order_book_l2` | deeper-level variants | event time | missing | ask the user |

## How it influences the outcome

* **Channel:** execution quality (`execution`) from a tick `forecaster`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Log imbalance at live triggers | record bid, ask, sizes, weighted mid, and the mid 1 s and 5 s later | n/a | not built |
| Trade on the micro-price | — | out of character at minute frequency | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `individual_stocks` (large tick) | yes, next tick | published (Gould & Bonart 2016) | in scope |
| `leveraged_etfs` | mechanism (TQQQ is large-tick) | in scope |
| `futures` | practitioner | out of scope |

## Evidence

### For

* **Stoikov (2018)**, *Quantitative Finance* 18(12): better short-term predictor than mid or weighted mid.
  (Abstract.)
* **Gould & Bonart (2016)**, arXiv 1512.03492: imbalance improves next-move prediction considerably for
  large-tick stocks. (Abstract.)

### Against, and what it means here

* A Frankfurt master's thesis on DAX 40 stocks found the micro-price no better for most horizons. (Summary.)
* Tick-to-second horizon; queue simulation needed (the CSV's caveat).

### What this repository has measured

Nothing; no quote history.

## Evaluation

Not evaluated; blocked on `quotes_l1` history (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Already priced** at minute granularity.

## Related and equivalent algorithms

* [Order-Book Imbalance](order-book-imbalance-signal.md) (RK322), [OFI](order-flow-imbalance-ofi-cross-sectional-alpha-predictor.md)
  (RK252), [Queue-Reactive](queue-reactive-market-making.md) (RK276).
* C-MS2.

## Open questions

* Do live grid buys placed with ask-side imbalance fill worse?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Stoikov, S. (2018). "The micro-price: a high-frequency estimator of future prices." *Quantitative
  Finance* 18(12), 1959–1966. Abstract.
* Gould, M. D., Bonart, J. (2016). "Queue imbalance as a one-tick-ahead price predictor in a limit order
  book." <https://arxiv.org/abs/1512.03492>. Abstract.
* "The Time-Adjusted Micro-Price and the Relevance of Deeper Limit Order Book Levels." Master's thesis,
  Goethe University Frankfurt. Summary.
* This repository: `research/strategies/microstructure.py` (C-MS2).
