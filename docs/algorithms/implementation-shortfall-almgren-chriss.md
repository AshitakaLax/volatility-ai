---
name: implementation-shortfall-almgren-chriss
title: Implementation-Shortfall / Almgren–Chriss
description: >-
  Measure execution against the price at the decision (Perold's implementation shortfall) and
  schedule a parent order to minimise expected shortfall plus a penalty on its variance; the
  Almgren-Chriss optimum front-loads trading as risk aversion rises. The grid has no parent
  orders to schedule; reach for the measurement half: log each live grid buy's shortfall against
  its trigger. The trajectory is research code. Needs fills and quotes.
kind: algorithm
id: RK366
rank: 366
family: Execution
roles: [execution]
inputs: [quotes_l1, portfolio_state, ohlcv_intraday]
timeframe: intraday
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, futures, fx]
project_fit: reference_only
implemented: research
strategy_ids: []
code: [research.catalog.leads:almgren_chriss]
related: [RK363, RK250, RK244]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Implementation-Shortfall / Almgren–Chriss

**Ledger ID RK366** · rank 366 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Implementation shortfall measures execution against the price when the decision was made, counting impact,
delay and the cost of what never filled (Perold 1988). An implementation-shortfall algorithm minimises
expected shortfall plus a penalty on its variance, which in the Almgren-Chriss (2001) model front-loads
trading as risk aversion rises. It needs fills, decision prices and quotes. The trajectory is research code
(`leads.almgren_chriss`, `almgren_chriss_objective`). Verdict: reference only; the grid's orders are small and
price-triggered, so there is no schedule to optimise, but logging each live fill's shortfall against its
trigger (as RK250 proposes) would show what extended-hours limit pricing costs. Scheduling is deferred
(roadmap item 2).

## The rule

```text
minimise E[cost] + lambda Var[cost] over holdings x_0 = X, ..., x_N = 0
optimum: x_j = X sinh(kappa (T - t_j)) / sinh(kappa T), cosh(kappa tau) = 1 + tau^2 lambda sigma^2 / (2 eta~)
shortfall of a fill = side x (fill price - decision price) x quantity (+ fees, + missed-fill opportunity cost)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| TWAP | λ = 0 | RK363 |
| Adaptive aggressiveness | live spreads and depth | RK244 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Quotes | `quotes_l1` | decision and fill prices | event time | live only | — |
| Fills and triggers | `portfolio_state` | the measurement | journaled | present (live journals) | — |
| Minute bars | `ohlcv_intraday` | volatility for the schedule | trailing | present | — |

## How it influences the outcome

* **Channel:** execution cost (`execution`).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Shortfall measurement on live fills | journal vs trigger price | n/a | not built |
| Scheduling | `leads.almgren_chriss` | n/a | research code; deferred |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any traded instrument | yes | published (Perold 1988; Almgren & Chriss 2001) | in scope |

## Evidence

### For

* **Perold (1988)**, *JPM* 14(3): the paper-versus-real gap, including unfilled orders; the Value Line paper
  portfolio returned 26.2% a year (1979–1991) against 16.1% for the real fund (a later paper's figures).
  (Secondary sources.)
* **Almgren & Chriss (2001)**: the mean-variance optimal path and efficient frontier. (Standard reference.)

### Against, and what it means here

* Linear impact and known volatility are strong assumptions; parameters hard to estimate for small traders.

### What this repository has measured

Nothing.

## Evaluation

Not applicable (execution); the measurement is a journal analysis.

## Influence ranking

Unrated.

## Failure modes

1. **Mis-estimated impact parameters.**

## Related and equivalent algorithms

* [TWAP](twap-execution.md) (RK363), [Arrival-Price Limit vs Market](arrival-price-adaptive-limit-vs-market-execution.md)
  (RK250), [Adaptive Execution](liquidity-aware-adaptive-execution.md) (RK244).

## Open questions

* What is the shortfall of extended-hours limit buys at Fidelity?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Perold, A. F. (1988). "The implementation shortfall: paper versus reality." *Journal of Portfolio
  Management* 14(3), 4–9. Secondary sources.
* Almgren, R., Chriss, N. (2001). "Optimal execution of portfolio transactions." *Journal of Risk* 3(2),
  5–39. Standard reference.
* This repository: `research/catalog/leads.py`.
