---
name: moving-average-z-score-reversion
title: Moving-Average Z-Score Reversion
description: >-
  Standardise the distance from a rolling mean as a z-score and fade the extremes: buy below
  about −2, exit near zero. It is Bollinger-band reversion written as a z-score; the plain rule
  failed after costs and the contrarian form did better. Reach for it as a grid buy gate
  (`rk147_zscore`) only knowing that the Bollinger gates already cover it and that fading a 3×
  ETF's extremes without a regime filter buys falling knives. Needs daily closes.
kind: algorithm
id: RK147
rank: 147
family: Mean reversion
roles: [entry_gate, signal]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, fx]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk147_zscore]
code: [research.strategies.signal_gates:BandReversionGate, research.strategies.signal_gated_sizing:SignalGatedSizing, research.catalog.je_suis_tm:bollinger_bands]
related: [RK161, RK146, RK160, Q9, X4]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Moving-Average Z-Score Reversion

**Ledger ID RK147** · rank 147 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Standardise the distance from a rolling mean and fade extreme z-scores. It is Bollinger-band reversion with
the band width written as a z-score, and its evidence is Bollinger's (RK161): Lento, Gradojevic & Wright
(2007) found the plain rule did not beat buy-and-hold after costs, while the contrarian form did better. It
needs daily closes. It is built as the grid gate `rk147_zscore` (`BandReversionGate`,
`zscore_gate=oversold` on `hf_signal_gated`), unmeasured. Verdict: reference only; the Bollinger gates
(Q9, X4) already test this signal, and fading a 3× ETF's extremes without a regime filter buys falling
knives.

## The rule

```
z_t = (close_t - SMA(close, n)_t) / std(close, n)_t           # n = 20
buy (or allow grid buys) when z_t < -k (k = 2); exit at z_t > 0
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Bollinger bands | band touches | RK161 |
| RSI oversold | momentum oscillator | RK146, RK160 |
| OU s-score | z-score of a fitted OU process | RK75 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | z (required) | completed sessions | present | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`).
* **With the grid:** restricts buying to stretched pullbacks; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk147_zscore` | allowed | built, unmeasured |
| Bollinger W gate | `entry_gates.BollingerWGate` (X4) | allowed | built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `fx` | contrarian form better | published (Lento et al. 2007) | fx out of scope |
| `leveraged_etfs` | mechanism | in scope; needs a regime filter |

## Evidence

### For

* **Lento, Gradojevic & Wright (2007)**, *AFEL* 3(4): contrarian Bollinger rules improved on the
  conventional reading. (Abstract.)

### Against, and what it means here

* The conventional rule did not beat buy-and-hold after costs (same source).
* Falling knives without a regime filter.

### What this repository has measured

Nothing on this gate; gate family measured as a refinement (L3).

## Evaluation

Not evaluated; screen with RK161 as one family.

## Influence ranking

Unrated.

## Failure modes

1. **Falling knives** in crashes.
2. **Band widening** in crises moves the threshold away.

## Related and equivalent algorithms

* [Bollinger Band Mean Reversion](bollinger-band-mean-reversion.md) (RK161): equivalent.
* [Connors RSI-2](connors-rsi-2-mean-reversion.md) (RK146), [RSI Reversion](rsi-oversold-overbought-reversion.md)
  (RK160), [OU Spread Trading](ornstein-uhlenbeck-spread-trading.md) (RK75).
* Q9, X4.

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Lento, C., Gradojevic, N., Wright, C. S. (2007). "Investment information content in Bollinger Bands?"
  *Applied Financial Economics Letters* 3(4), 263–267. Abstract.
