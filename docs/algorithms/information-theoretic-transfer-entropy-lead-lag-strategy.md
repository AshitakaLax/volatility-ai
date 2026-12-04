---
name: information-theoretic-transfer-entropy-lead-lag-strategy
title: Information-Theoretic Transfer Entropy Lead-Lag Strategy
description: >-
  Measure how much a leader's past reduces uncertainty about a follower's next move beyond the
  follower's own past (transfer entropy), capturing nonlinear, directional information flow,
  and trade the follower on it. Used to measure flows between markets, never tested as a trade.
  Reach for it as a measurement after linear lead-lag (RK204); built as a gate
  (`rk221_transfer_entropy`). Sample-hungry, and any lead faces the spread problem. Needs
  synchronised returns of both series.
kind: algorithm
id: RK221
rank: 221
family: Information theory / lead-lag
roles: [forecaster, entry_gate]
inputs: [ohlcv_intraday, benchmark_closes]
timeframe: intraday
asset_classes: [index_etfs, leveraged_etfs, futures, bond_etfs, fx]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk221_transfer_entropy]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:TransferEntropyGate, research.catalog.information:te_lead_lag_positions, research.catalog.information:transfer_entropy]
related: [RK204, RK253]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Information-Theoretic Transfer Entropy Lead-Lag Strategy

**Ledger ID RK221** · rank 221 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Transfer entropy (Schreiber 2000) measures how much knowing X's past reduces uncertainty about Y's next move
beyond Y's own past, capturing nonlinear and directional information flow. It is used to measure flows
between markets (CDS and bonds, VIX and credit indices; Dimpfl & Peter 2013); no study of trading on it was
found. It needs synchronised returns of both series. It is built as the grid gate `rk221_transfer_entropy`
(`TransferEntropyGate` over `information.transfer_entropy`), unmeasured. Verdict: reference only, a
measurement to run after RK204's linear estimators; any lead it finds faces the same spread problem.

## The rule

```text
TE(X -> Y) = sum p(y_(t+1), y_t^k, x_t^l) log [ p(y_(t+1) | y_t^k, x_t^l) / p(y_(t+1) | y_t^k) ]   # on discretised returns
significance by surrogate (shuffled) series; direction = sign(TE(X->Y) - TE(Y->X))
gate here: when the leader dominates and its last move is down, pause the follower's buys
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Linear lead-lag | cross-correlation, Hayashi-Yoshida | RK204 |
| Volume-clock imbalance | information-driven bars | RK253 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Follower and leader returns | `ohlcv_intraday`, `benchmark_closes` | TE (required) | trailing window | present (QQQ, TQQQ minute bars) | — |

## How it influences the outcome

* **Channel:** a lead `forecaster`; as a gate, buy timing.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid gate | `strategy_id: rk221_transfer_entropy` | allowed | built, unmeasured |
| Flow measurement | `information.transfer_entropy` | n/a | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `bond_etfs` (credit and bond markets) | as a measurement | published (Dimpfl & Peter 2013) | measurement only |
| `index_etfs`, `leveraged_etfs` | unknown | mechanism | in scope |

## Evidence

### For

* **Dimpfl & Peter (2013)**, *SNDE* 17(1): model-free information flow between CDS and bonds and between VIX
  and iTraxx around 2008. A measurement study. (Abstract.)
* **Schreiber (2000)**: the measure. (Standard reference.)

### Against, and what it means here

* **No trading study found.** Long samples and discretisation choices; costly significance tests.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; run RK204's linear measurement first.

## Influence ranking

Unrated.

## Failure modes

1. **Discretisation-dependent** estimates.
2. **Sub-bar leads** invisible at minute frequency.

## Related and equivalent algorithms

* [Lead-Lag Cross-Asset](lead-lag-cross-asset-predictive-trading.md) (RK204): the linear version.
* [Volume-Clock Imbalance Momentum](information-driven-volume-clock-imbalance-momentum.md) (RK253).

## Open questions

* Is there a nonlinear lead from QQQ to TQQQ that the linear estimator misses?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Schreiber, T. (2000). "Measuring Information Transfer." *Physical Review Letters* 85(2). Standard
  reference.
* Dimpfl, T., Peter, F. J. (2013). "Using transfer entropy to measure information flows between financial
  markets." *Studies in Nonlinear Dynamics & Econometrics* 17(1), 85–102. Abstract.
