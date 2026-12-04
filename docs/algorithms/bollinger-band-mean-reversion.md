---
name: bollinger-band-mean-reversion
title: Bollinger Band Mean Reversion
description: >-
  Fade excursions below the lower Bollinger band (20-period mean minus two standard
  deviations), expecting a return toward the mean. The conventional Bollinger reading did not
  beat buy-and-hold after costs; the contrarian, mean-reversion reading did better. Built as
  grid buy gates (`rk161_bollinger`, the Bollinger W gate X4). Bands widen in crises exactly
  when fading them is most dangerous. Needs daily or intraday closes.
kind: algorithm
id: RK161
rank: 161
family: Mean reversion
roles: [entry_gate, signal]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, fx, crypto, futures]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk161_bollinger]
code: [research.strategies.signal_gates:BandReversionGate, research.strategies.signal_gated_sizing:SignalGatedSizing, research.strategies.entry_gates:BollingerWGate, research.catalog.je_suis_tm:bollinger_w_trades]
related: [Q9, X4, RK147, RK146, RK160]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Bollinger Band Mean Reversion

**Ledger ID RK161** · rank 161 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-30 · revised 2026-12-03

## At a glance

Fade excursions outside volatility bands expecting a return toward the moving average. Lento, Gradojevic &
Wright (2007) found the conventional Bollinger rule did not beat buy-and-hold after costs, while the
contrarian reading (the mean-reversion form) improved results. It needs closes. It is built as the grid
buy gate `rk161_bollinger` (`BandReversionGate`, `band_gate=lower_band` on `hf_signal_gated`), unmeasured,
and as X4's Bollinger W gate (`entry_gates.BollingerWGate`); quant-trading's Bollinger W pattern (Q9) is
research code. Verdict: reference only, researched as a gate; the caveat is that bands widen in crises
exactly when fading them is most dangerous.

## The rule

```
mid = SMA(close, 20); band = k x std(close, 20), k = 2
contrarian: buy when close < mid - band (and confirms back inside); exit at mid
conventional (trend) reading: buy on a break above the upper band
gate here: grid buys allowed only below the lower band (band_gate=lower_band)
X4 (W gate): buy on a "W" double bottom where the second low holds inside the band
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Z-score | the same distance in σ units | RK147 |
| Bollinger W | double-bottom pattern | Q9, X4 |
| RSI oversold | momentum oscillator | RK146, RK160 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Closes | `ohlcv_daily` (or intraday) | bands (required) | completed bars | present | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`).
* **With the grid:** buys only stretched pullbacks; in a crash the band widens and keeps the gate shut or
  lets it buy all the way down, depending on the move's speed.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk161_bollinger` | allowed | built, unmeasured |
| Bollinger W gate | X4 (`entry_gates.BollingerWGate`) | allowed | built |
| Standalone trade | `je_suis_tm.bollinger_w_trades` | allowed | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | contrarian form better | published (Lento et al. 2007) | in scope |
| `leveraged_etfs`, `individual_stocks` | mechanism | in scope |
| `fx`, `crypto`, `futures` | practitioner use | practitioner | out of scope |

## Evidence

### For

* **Lento, Gradojevic & Wright (2007)**, *AFEL* 3(4): the contrarian reading improved on the
  conventional rule. (Abstract.)

### Against, and what it means here

* The conventional rule did not beat buy-and-hold after costs (same source).
* Bands widen in crises.

### What this repository has measured

Nothing on `rk161_bollinger`; the gate family measured as a refinement (L3).

## Evaluation

Not evaluated; screen `exposure` mode with decision = 1 below the lower band until the mean, 20/2, on the
core spread, as one family with RK147.

## Influence ranking

Unrated.

## Failure modes

1. **Falling knives.**
2. **Band widening** in crises.

## Related and equivalent algorithms

* [Moving-Average Z-Score Reversion](moving-average-z-score-reversion.md) (RK147): equivalent.
* [Connors RSI-2](connors-rsi-2-mean-reversion.md) (RK146), [RSI Reversion](rsi-oversold-overbought-reversion.md)
  (RK160).
* Q9, X4.

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Lento, C., Gradojevic, N., Wright, C. S. (2007). "Investment information content in Bollinger Bands?"
  *Applied Financial Economics Letters* 3(4), 263–267. Abstract.
