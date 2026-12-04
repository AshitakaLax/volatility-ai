---
name: ema-pullback-continuation
title: EMA Pullback Continuation
description: >-
  In an established uptrend, buy a pullback toward a short or medium EMA once price resumes
  upward. A practitioner rule with no academic test. Its long side is what the grid already
  does mechanically (buy declines, sell recoveries), so at most it is a trend-confirmed gate on
  the grid (`rk115_ema_pullback`); waiting for the bounce buys higher than the grid's resting
  order. Needs daily closes.
kind: algorithm
id: RK115
rank: 115
family: Trend / pullback entry
roles: [entry_gate, entry_level, signal]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk115_ema_pullback]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:EmaPullbackGate, research.strategies.entry_gates]
related: [RK164, RK62, RK147, RK146]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# EMA Pullback Continuation

**Ledger ID RK115** · rank 115 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

In an established uptrend, buy a pullback toward a short or medium exponential moving average once price
resumes upward. It is a practitioner rule; no academic test was found. It needs daily closes. Its long side
is what the grid does mechanically: buy every configured step down, sell each lot's recovery. It is built
as the gate `rk115_ema_pullback` (`EmaPullbackGate`), unmeasured. Verdict: reference only; a separate EMA
pullback rule adds nothing the grid and its trend gates do not already cover, and waiting for the bounce
buys higher than the grid's resting order.

## The rule

### As practised

```
uptrend: close > EMA(slow) and EMA(fast) > EMA(slow)
pullback: close within k x ATR of EMA(fast) (or touches it)
entry: first close back above the prior bar's high; exit at a target or trend break
gate here: grid buys allowed only during a pullback inside an uptrend
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Grid rungs | every step down, no trend condition | the champion (RK164) |
| Z-score pullback | buy below a band | RK147 |
| RSI-2 | short-term oversold within a trend | RK146 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes (and ATR) | `ohlcv_daily` | EMAs, pullback depth (required) | completed sessions | present | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`) and buy price (`entry_level`).
* **With the grid:** restricts buying to trend pullbacks, so fewer lots in downtrends and fewer at the
  lows of uptrend dips.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk115_ema_pullback` | allowed | built, unmeasured |
| Buy policy in composition | `composed`, `buy: rk115_ema_pullback` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `leveraged_etfs`, `individual_stocks` | unknown | mechanism | in scope |

## Evidence

### For

* None beyond practitioner use.

### Against, and what it means here

* **No study found.** Waits for the bounce, buying higher.
* Entry gates in general moved CAGR about ±0.5 points (L3).

### What this repository has measured

Nothing on this gate.

## Evaluation

Not evaluated; a gate's screen is `exposure` mode with decision = 1 on open days. Expected: negligible.

## Influence ranking

Unrated.

## Failure modes

1. **Buying higher** than a resting grid order.
2. **Trend filter lag** keeps it shut early in recoveries.

## Related and equivalent algorithms

* [Grid / Price-Ladder Trading](grid-price-ladder-trading.md) (RK164): the mechanism it overlaps.
* [Moving-Average Z-Score Reversion](moving-average-z-score-reversion.md) (RK147),
  [Connors RSI-2](connors-rsi-2-mean-reversion.md) (RK146): other pullback entries.

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* The CSV's references are je-suis-tm/quant-trading and QuantConnect's strategy library. No academic
  source found.
