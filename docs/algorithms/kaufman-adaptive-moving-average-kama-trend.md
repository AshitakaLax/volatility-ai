---
name: kaufman-adaptive-moving-average-kama-trend
title: Kaufman Adaptive Moving Average (KAMA) Trend
description: >-
  A moving average that speeds up when price moves efficiently in one direction and slows in
  noise, using Kaufman's efficiency ratio; long while price is above it. Built as a grid gate
  (`rk112_kama`: no new lots while price is below a falling KAMA) and as
  `catalog_exposure:kama`. The one comparison found says adaptive and simple averages win in
  different conditions; it adds three parameters and no better evidence. Needs daily closes.
kind: algorithm
id: RK112
rank: 112
family: Trend / adaptive moving average
roles: [entry_gate, regime_filter, signal]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, futures, fx]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk112_kama, catalog_exposure:kama]
code: [research.strategies.signal_gates:KamaTrendGate, research.strategies.signal_gated_sizing:SignalGatedSizing, research.strategies.indicator_library]
related: [RK62, RK17, RK64, V15]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Kaufman Adaptive Moving Average (KAMA) Trend

**Ledger ID RK112** · rank 112 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

KAMA speeds up when price moves efficiently in one direction and slows in noise, using Kaufman's
efficiency ratio (net change over the sum of absolute changes). It is a sensible smoother, but the one
comparison found (Ellis & Parbery 2005) says adaptive and simple averages win in different market
conditions, and no reliable published hit rate exists. It needs daily closes. It is built as the grid gate
`rk112_kama` (`KamaTrendGate`, `kama_gate=below_falling` on `hf_signal_gated`) and as
`catalog_exposure:kama` (hold while the close is above KAMA), both unmeasured; TA-Lib's KAMA is in the
indicator library (V15). Verdict: reference only; nothing suggests it changes a result relative to a plain
moving average, and direction regimes measured poorly here (L1).

## The rule

### As published (Kaufman 1995)

```
ER_t = |close_t - close_{t-n}| / sum_{i=0..n-1} |close_{t-i} - close_{t-i-1}|      # efficiency ratio, n = 10
sc_t = (ER_t x (2/(fast+1) - 2/(slow+1)) + 2/(slow+1))^2                           # fast 2, slow 30
KAMA_t = KAMA_{t-1} + sc_t x (close_t - KAMA_{t-1})
long while close > KAMA (gate here: block buys while close < KAMA and KAMA falling)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Simple / dual SMA | fixed speed | RK17, RK62 |
| Ribbon | many averages | RK64 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | KAMA (required) | completed sessions | present | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`) or exposure (`regime_filter`).
* **With the grid:** pauses buying in a confirmed downtrend; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk112_kama` | allowed | built, unmeasured |
| Exposure book | `catalog_exposure`, `catalog_signal: kama` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | mixed | published (S&P 500, DJIA, NASDAQ; Ellis & Parbery 2005) | in scope |
| other trending classes | mechanism | practitioner | futures/fx out of scope |

## Evidence

### For

* **Ellis & Parbery (2005)**, *RIBAF* 19(3): adaptive vs simple averages on three US indices; relative
  effectiveness depended on conditions. (Secondary summary.)

### Against, and what it means here

* Three more parameters (ER window, fast and slow constants), no better evidence.

### What this repository has measured

Nothing on KAMA.

## Evaluation

Not evaluated; screen with the other trend rules in `exposure` mode (10/2/30) on the core spread if the
family is screened together.

## Influence ranking

Unrated.

## Failure modes

1. **Same lag and whipsaw** as other averages, with more parameters.

## Related and equivalent algorithms

* [Dual MA Crossover](dual-moving-average-crossover.md) (RK62), [10-Month MA](10-month-moving-average-risk-filter.md)
  (RK17), [Triple EMA Ribbon](triple-ema-moving-average-ribbon.md) (RK64).

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Ellis, C. A., Parbery, S. A. (2005). "Is smarter better? A comparison of adaptive, and simple moving
  average trading strategies." *Research in International Business and Finance* 19(3). Secondary summary.
* Kaufman, P. J. (1995). *Smarter Trading*. Standard reference; not re-checked.
