---
name: kalman-filter-dynamic-hedge-pairs
title: Kalman-Filter Dynamic-Hedge Pairs
description: >-
  Let a pair's hedge ratio follow a random walk, estimate it bar by bar with a Kalman filter,
  and trade the forecast error scaled by its own variance. Out of scope as a pair (short leg);
  the filter and a long-only spread signal exist as research code, and the filter could track
  a drifting relationship such as TQQQ's beta to QQQ. The noise ratio decides whether it
  tracks drift or noise. Needs daily closes of both legs.
kind: algorithm
id: RK73
rank: 73
family: Mean reversion / statistical arbitrage
roles: [relative_value, forecaster]
inputs: [multi_asset_closes]
timeframe: daily
asset_classes: [individual_stocks, sector_etfs, index_etfs, futures, fx]
project_fit: out_of_scope
implemented: research
strategy_ids: []
code: [research.strategies.pairs:KalmanHedgeRatio, research.strategies.pairs:spread_long_signal]
related: [RK37, RK75, RK33, Q2]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Kalman-Filter Dynamic-Hedge Pairs

**Ledger ID RK73** · rank 73 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Instead of a fixed regression hedge ratio, let the hedge ratio (and intercept) follow a random walk and
estimate it bar by bar with a Kalman filter; the forecast error, scaled by its own variance, is the
signal. The state-space view of pairs trading goes back to Elliott, van der Hoek & Malcolm (2005). It
needs daily closes of both legs. The short leg puts it out of scope; `pairs.KalmanHedgeRatio` and a
long-only spread signal are research code. Verdict: out of scope as a pair; no study comparing the
Kalman-hedge form with the static form out of sample was found, and the filter adapts to noise as
readily as to drift.

## The rule

### As published (Elliott, van der Hoek & Malcolm 2005; practitioner form)

```
state beta_t = beta_{t-1} + w_t (process noise delta); observation y_t = beta_t' [1, x_t] + v_t
filter -> forecast error e_t and its variance Q_t
long the spread when e_t < -sqrt(Q_t), short when e_t > sqrt(Q_t); exit near zero
long-only form (this repository): buy the cheap leg only
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Static cointegration hedge | fixed beta | RK37 |
| OU spread bands | threshold from OU parameters | RK75 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Closes of both legs | `multi_asset_closes` | the filter (required) | after the close; act next session | present for ETFs | — |

## How it influences the outcome

* **Channel:** a spread (`relative_value`); the filter alone is a `forecaster` of a drifting beta.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Pairs trade | `pairs.KalmanHedgeRatio` | excluded: short leg | research code |
| Long-only cheap-leg signal | `pairs.spread_long_signal` | allowed | research code |
| Drifting-beta estimate (e.g. TQQQ vs QQQ) | the filter as a tool | n/a | no use planned |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `individual_stocks`, `sector_etfs`, `index_etfs` | as pairs | published (method) | short leg out of scope |
| `futures`, `fx` | practitioner | practitioner | out of scope |

## Evidence

### For

* **Elliott, van der Hoek & Malcolm (2005)**, *Quantitative Finance* 5(3): spread as a mean-reverting
  Gaussian Markov chain observed in noise; Kalman filtering and EM estimation. (Secondary summaries.)

### Against, and what it means here

* No out-of-sample comparison with the static form found; the general pairs record applies (RK37).
* The noise ratio δ decides whether it tracks drift or noise (the CSV's caveat).

### What this repository has measured

Nothing.

## Evaluation

Not evaluated: out of scope.

## Influence ranking

Unrated.

## Failure modes

1. **Over-adaptation:** the spread never looks wide.
2. **Broken relationships** the filter follows into losses.

## Related and equivalent algorithms

* [Cointegration-Based Pairs](cointegration-based-pairs-trading.md) (RK37),
  [OU Spread Trading](ornstein-uhlenbeck-spread-trading.md) (RK75),
  [Residual Mean Reversion](market-neutral-residual-mean-reversion.md) (RK33).

## Open questions

* None until a short leg is allowed (roadmap §11).

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Elliott, R. J., van der Hoek, J., Malcolm, W. P. (2005). "Pairs trading." *Quantitative Finance* 5(3),
  271–276. Secondary summaries.
* This repository: `research/strategies/pairs.py`.
