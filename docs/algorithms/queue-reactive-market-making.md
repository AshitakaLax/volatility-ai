---
name: queue-reactive-market-making
title: Queue-Reactive Market Making
description: >-
  Model the order book as a Markov queuing system whose arrival, cancellation and execution
  rates depend on queue sizes, and condition quotes on queue state. Market making is out of
  scope; its useful role here is fill realism: a resting grid buy fills only if its queue
  clears, while the backtest fills any touched level outright. The queue-position estimator
  exists (C-MM5) but needs Level 2 depth to calibrate, which the repository lacks.
kind: algorithm
id: RK276
rank: 276
family: Market making / microstructure
roles: [execution, market_making]
inputs: [order_book_l2, quotes_l1]
timeframe: tick
asset_classes: [individual_stocks, index_etfs, leveraged_etfs, futures]
project_fit: reference_only
implemented: partial
strategy_ids: []
code: [research.strategies.microstructure:QueuePositionEstimator]
related: [C-MM5, RK274, RK246, RK322]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Queue-Reactive Market Making

**Ledger ID RK276** · rank 276 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Condition where and how much to quote on the state of the queues, using the probability that a queue empties
or the price moves against a resting order. Huang, Lehalle & Rosenbaum's (2015) queue-reactive model treats
the book as a Markov queuing system in which intensities depend on queue sizes, and works as a realistic
simulator and a transaction-cost tool. It needs Level 2 depth (and Level 1 quotes), neither held
historically. Market making is out of scope. Its value here is fill realism: the backtest fills a touched
level outright (optimistic); a queue model would fill a resting grid buy only once its queue clears. The
estimator exists (`microstructure.QueuePositionEstimator`, C-MM5), uncalibrated. Verdict: reference only;
deferred with Level 2 data (roadmap item 3).

## The rule

### As published (Huang, Lehalle & Rosenbaum 2015)

```text
state = (queue sizes at the best levels); intensities lambda_arrival(q), lambda_cancel(q), lambda_exec(q)
simulate the book as a continuous-time Markov chain; estimate fill probability of a resting order from its queue position
market making: quote where the expected fill value net of adverse selection is positive
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Avellaneda-Stoikov | intensity decays with distance | RK274 |
| Book imbalance | queue sizes as a signal | RK322 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Depth by level | `order_book_l2` | the model (required) | event time | missing | a depth feed (ask the user; roadmap §3) |
| Best quotes | `quotes_l1` | queue position | event time | missing historically | ask the user |

## How it influences the outcome

* **Channel:** fill realism and cost (`execution`); as published, `market_making`.
* **With the grid:** would make backtested level fills less optimistic.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Queue-aware fill model | `microstructure.QueuePositionEstimator` in the fill engine | n/a | research code; needs L2 |
| Market making | — | excluded | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `individual_stocks` | yes (simulation) | published (Huang et al. 2015, French stocks) | in scope; data missing |
| ETFs, `futures` | mechanism | futures out of scope |

## Evidence

### For

* **Huang, Lehalle & Rosenbaum (2015)**, *JASA* 110(509): intensities depend on book state; usable as a
  simulator and for transaction-cost analysis. (Abstract.)

### Against, and what it means here

* Top-of-book bars cannot simulate queue priority (the CSV's caveat).

### What this repository has measured

Nothing; no L2 data.

## Evaluation

Not evaluated; blocked on `order_book_l2` (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Uncalibrated intensities** without depth data.

## Related and equivalent algorithms

* [Avellaneda-Stoikov](avellaneda-stoikov-market-making.md) (RK274), [Inventory Skew](inventory-skewed-market-making.md)
  (RK246), [Order-Book Imbalance](order-book-imbalance-signal.md) (RK322).
* C-MM5.

## Open questions

* How optimistic are the backtest's level fills on TQQQ?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Huang, W., Lehalle, C.-A., Rosenbaum, M. (2015). "Simulating and analyzing order book data: The
  queue-reactive model." *JASA* 110(509), 107–122. <https://arxiv.org/abs/1312.0563>. Abstract.
* This repository: `research/strategies/microstructure.py`, ledger C-MM5, `engine/roadmap.md` (item 3).
