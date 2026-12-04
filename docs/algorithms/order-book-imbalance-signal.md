---
name: order-book-imbalance-signal
title: Order-Book Imbalance Signal
description: >-
  Compare resting buy and sell volume near the mid, often over several levels and standardised
  against its own history; a positive imbalance predicts an upward mid move over the next ticks.
  The micro-price's multi-level cousin, with a tick horizon and depth that is easily spoofed.
  The repository has no depth data, live or historical (Alpaca's feed is top-of-book only), so it
  cannot even be logged; research code only, deferred with Level 2 data. Needs order-book depth.
kind: algorithm
id: RK322
rank: 322
family: Microstructure / order book
roles: [forecaster, execution]
inputs: [order_book_l2, quotes_l1]
timeframe: tick
asset_classes: [individual_stocks, index_etfs, leveraged_etfs, futures, crypto]
project_fit: reference_only
implemented: research
strategy_ids: []
code: [research.strategies.microstructure:depth_imbalance]
related: [C-MS2, RK306, RK252, RK276]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Order-Book Imbalance Signal

**Ledger ID RK322** · rank 322 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Order-book imbalance compares resting buy and sell volume near the mid, often over several levels and
standardised against its own recent history; a positive imbalance predicts an upward mid move over the next
ticks. It is the same family as the micro-price (RK306) with depth beyond the best quotes; order-flow
imbalance (changes in queues, RK252) explains short-horizon price changes better than a static snapshot. It
needs Level 2 depth, which the repository has neither historically nor live (Alpaca's equity feed gives the
best quotes only). `microstructure.depth_imbalance` and `standardized` are research code (C-MS2). Verdict:
reference only; deferred with Level 2 data (roadmap item 3).

## The rule

```text
OBI_t = (sum_{k<=K} Q^b_k - sum_{k<=K} Q^a_k) / (sum Q^b_k + sum Q^a_k)    # K levels
z_t = (OBI_t - mean_W(OBI)) / std_W(OBI); predicted next-tick move sign = sign(z_t)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Best-queue imbalance / micro-price | K = 1 | RK306 |
| Order-flow imbalance | queue changes | RK252 |
| Queue-reactive model | full book dynamics | RK276 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Depth by level | `order_book_l2` | OBI (required) | event time | missing | a depth feed (ask the user; roadmap §3) |
| Best quotes | `quotes_l1` | K = 1 form | event time | live only | ask the user for history |

## How it influences the outcome

* **Channel:** a tick `forecaster` for execution timing.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Execution timing on depth | `microstructure.depth_imbalance` | n/a | research code; no data |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `individual_stocks` | next-tick prediction | published (Gould & Bonart 2016) | in scope; no data |
| ETFs | mechanism | in scope |
| `futures`, `crypto` | practitioner | out of scope |

## Evidence

### For

* **Gould & Bonart (2016)**: best-queue imbalance predicts the next mid move, most for large-tick stocks (see
  RK306). (Abstract.)
* **Cont, Kukanov & Stoikov (2014)**, *JFEc* 12(1): order-flow imbalance explains short-interval price
  changes (RK252). (Standard reference.)

### Against, and what it means here

* Depth is spoofed and cancelled; tick horizon.

### What this repository has measured

Nothing; no depth data.

## Evaluation

Not evaluated; blocked on `order_book_l2` (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Spoofed depth.**

## Related and equivalent algorithms

* [Micro-Price](microprice-queue-imbalance-signal.md) (RK306), [OFI](order-flow-imbalance-ofi-cross-sectional-alpha-predictor.md)
  (RK252), [Queue-Reactive](queue-reactive-market-making.md) (RK276).
* C-MS2.

## Open questions

* None until depth data exists.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Gould, M. D., Bonart, J. (2016). <https://arxiv.org/abs/1512.03492>. Abstract.
* Cont, R., Kukanov, A., Stoikov, S. (2014). *Journal of Financial Econometrics* 12(1). Standard reference.
* This repository: `research/strategies/microstructure.py` (C-MS2).
