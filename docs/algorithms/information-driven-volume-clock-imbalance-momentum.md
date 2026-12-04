---
name: information-driven-volume-clock-imbalance-momentum
title: Information-Driven Volume Clock Imbalance Momentum
description: >-
  Sample prices every fixed amount of traded volume, or when order-flow imbalance exceeds its
  expectation, instead of every minute, then trade the imbalance. Volume and dollar bars have
  better statistical properties than time bars; a momentum rule on them is untested. The bars
  are built (C-ML5), and a grid gate pauses buys on sell-side volume imbalance
  (`rk253_imbalance`). Backtests must be indexed by event, not clock. Needs minute bars with
  volume (ticks as published).
kind: algorithm
id: RK253
rank: 253
family: Microstructure / information-driven bars
roles: [entry_gate, signal, forecaster]
inputs: [ohlcv_intraday, trades_tick]
timeframe: intraday
asset_classes: [futures, index_etfs, leveraged_etfs, individual_stocks, crypto]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk253_imbalance]
code: [research.strategies.signal_gates:VolumeImbalanceGate, research.strategies.signal_gated_sizing:SignalGatedSizing, research.ml.info_bars:volume_bars, research.ml.info_bars:tick_imbalance_bars]
related: [C-ML5, RK247, RK252, RK300]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Information-Driven Volume Clock Imbalance Momentum

**Ledger ID RK253** · rank 253 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Sample prices every fixed amount of traded volume (or when order-flow imbalance exceeds its expectation)
instead of every minute, so each bar carries a similar amount of information, then trade the imbalance.
Easley, López de Prado & O'Hara (2012) argued high-frequency markets run on a volume clock; López de Prado
(2018) shows volume and dollar bars have better statistical properties than time bars. No study of a momentum
rule on such bars was found. It needs minute bars with volume (present; ticks as published are not). The bars
are built (`ml.info_bars`, C-ML5), and the grid gate `rk253_imbalance` (`VolumeImbalanceGate`,
`imbalance_gate=sell_imbalance`) pauses buys on sell-side imbalance, unmeasured. Verdict: reference only; the
caveat is that the engine runs on clock-time bars.

## The rule

```text
volume bars: close a bar each V shares; tick-imbalance bars: close when |sum b_t| > E[T] x |2P[b=1] - 1|
signal: sign of the imbalance over the last bars; gate here: pause buys while sell imbalance dominates
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| VPIN | toxicity from volume buckets | RK247 |
| OFI | quote-queue imbalance | RK252 |
| Fractional differentiation | stationary features on these bars | RK300 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Minute bars with volume | `ohlcv_intraday` | approximate volume clock (required here) | completed bars | present (TQQQ QQQ SPY IWM) | — |
| Ticks | `trades_tick` | true imbalance bars | exchange time | missing | ask the user (roadmap §9) |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`); as published, a `signal`.
* **With the grid:** pauses buying in one-sided selling, where lot accumulation happens; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Sell-imbalance gate | `strategy_id: rk253_imbalance` | allowed | built, unmeasured |
| Volume / imbalance bars for ML features | `ml.info_bars` | n/a | built (C-ML5) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `futures` | bar properties shown | published (López de Prado 2018) | out of scope |
| `index_etfs`, `leveraged_etfs`, `individual_stocks` | mechanism | in scope |
| `crypto` | practitioner use | practitioner | out of scope |

## Evidence

### For

* **Easley, López de Prado & O'Hara (2012)**, *JPM* 39(1): the volume clock. (Not re-checked.)
* **López de Prado (2018)**, *AFML* ch. 2: volume/dollar/imbalance bars; returns closer to normal, less
  serially dependent. (Not re-opened.)

### Against, and what it means here

* **No study of a momentum rule on imbalance bars.**
* Event-indexed backtests required (the CSV's caveat).

### What this repository has measured

Nothing.

## Evaluation

Not screened (intraday gate). Engine test: `rk253_imbalance` against `signal: off`.

## Influence ranking

Unrated.

## Failure modes

1. **Clock mismatch** with the minute-bar engine.

## Related and equivalent algorithms

* [VPIN](vpin-flow-toxicity-filter.md) (RK247), [OFI](order-flow-imbalance-ofi-cross-sectional-alpha-predictor.md)
  (RK252), [Fractional Differentiation](fractional-differentiation-feature-pipeline.md) (RK300).
* C-ML5.

## Open questions

* None until a tick source exists.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley. Not re-opened.
* Easley, D., López de Prado, M., O'Hara, M. (2012). "The Volume Clock." *Journal of Portfolio Management*
  39(1). Not re-checked.
* This repository: `research/ml/info_bars.py`, ledger C-ML5.
