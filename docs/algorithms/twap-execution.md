---
name: twap-execution
title: TWAP Execution
description: >-
  Split a parent order into equal slices at equal intervals so the average fill tracks the
  time-weighted average price; the Almgren-Chriss optimum at zero risk aversion. Not useful
  here: the grid's orders are small against TQQQ's volume, price-triggered and single-venue, so
  there is no parent order to schedule and no impact worth modelling; predictable slices also
  invite front-running. The path is research code. Needs only a schedule and quotes.
kind: algorithm
id: RK363
rank: 363
family: Execution
roles: [execution]
inputs: [ohlcv_intraday, quotes_l1]
timeframe: intraday
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, futures, fx]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.leads:almgren_chriss]
related: [RK366, RK244, RK250, RK150]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# TWAP Execution

**Ledger ID RK363** · rank 363 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Split a parent order into equal slices at equal intervals over a set horizon, so the average fill tracks the
time-weighted average price. It is the simplest execution schedule and the Almgren-Chriss optimum when the
trader is indifferent to timing risk; a double-DQN execution agent converged toward it in simulation (Karpe et
al. 2020). It is predictable, and predictable flow can be detected and traded against. It needs minute bars
(and quotes for limit slices). The straight-line path is `leads.almgren_chriss` with zero risk aversion,
research code. Verdict: not useful; the grid's orders are small, price-triggered and single-venue, so there is
nothing to slice (execution scheduling is deferred as roadmap item 2).

## The rule

```text
slice = Q / N every T / N, for N intervals over horizon T
(each slice may rest as a limit order and convert to market near the interval end)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| VWAP | slices follow the volume profile | practitioner; RK150 (reversion, not execution) |
| Implementation shortfall | risk-averse front-loading | RK366 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Minute bars | `ohlcv_intraday` | schedule evaluation | bars in the window | present | — |
| Quotes | `quotes_l1` | limit slices | event time | live only | — |

## How it influences the outcome

* **Channel:** execution cost (`execution`).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Sliced execution | `leads.almgren_chriss(risk_aversion=0)` | n/a | research code; deferred (roadmap item 2) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| liquid instruments with large orders | yes | published (Almgren & Chriss 2001) | not this book's case |

## Evidence

### For

* **Almgren & Chriss (2001)**, *Journal of Risk* 3(2): the straight-line path at zero risk aversion. (Standard
  reference.)
* **BIS Markets Committee (2020)**: execution algorithms improve market functioning. (Summary; RK244.)
* **Karpe, Fang, Ma & Wang (2020)**, ICAIF: an RL agent converges toward TWAP in some scenarios. (Abstract.)

### Against, and what it means here

* Predictable timing invites front-running; ignores the volume profile.

### What this repository has measured

Nothing.

## Evaluation

Not applicable (execution).

## Influence ranking

Unrated.

## Failure modes

1. **Front-running** of predictable slices.

## Related and equivalent algorithms

* [Implementation Shortfall](implementation-shortfall-almgren-chriss.md) (RK366), [Adaptive Execution](liquidity-aware-adaptive-execution.md)
  (RK244), [Arrival-Price Limit vs Market](arrival-price-adaptive-limit-vs-market-execution.md) (RK250).

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Almgren, R., Chriss, N. (2001). "Optimal execution of portfolio transactions." *Journal of Risk* 3(2),
  5–39. Standard reference.
* BIS Markets Committee (2020). <https://www.bis.org/publ/mktc13.htm>. Summary.
* Karpe, M., Fang, J., Ma, Z., Wang, C. (2020). ICAIF '20. <https://arxiv.org/abs/2006.05574>. Abstract.
* This repository: `research/catalog/leads.py`.
