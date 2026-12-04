---
name: adx-filtered-trend-following
title: ADX-Filtered Trend Following
description: >-
  Trade a trend only when Wilder's ADX says the trend is strong (above 20–25), with +DI/−DI
  giving direction. ADX measures strength, not direction, so reach for it as a
  direction-agnostic grid buy gate: `rk55_adx` pauses new lots in a strong downtrend (ADX ≥ 25
  and −DI > +DI), the kind of volatility-like regime lesson L1 favours. Double smoothing makes
  it slow; no academic study of ADX filtering was found. Needs daily OHLC bars.
kind: algorithm
id: RK55
rank: 55
family: Trend / strength filter
roles: [entry_gate, regime_filter, signal]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, futures, commodity_etfs]
project_fit: worth_testing
implemented: "yes"
strategy_ids: [rk55_adx]
code: [research.strategies.signal_gates:AdxTrendGate, research.strategies.signal_gated_sizing:SignalGatedSizing, research.strategies.indicator_library]
related: [V15, RK46, RK62, RK70, RK67]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# ADX-Filtered Trend Following

**Ledger ID RK55** · rank 55 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Trade a trend signal only when the trend is strong, measured by Wilder's ADX (above 20 or 25). ADX
measures trend *strength*, not direction: it rises in strong moves either way and falls in ranges.
That makes it the most interesting indicator in its family for this project: the grid earns in
choppy markets and loses in crashes (lots pile up), and ADX is the standard measure of choppy versus
trending. It needs daily OHLC bars. It is built as a grid buy gate, `rk55_adx` (also
`hf_signal_gated adx_gate=strong_downtrend`): no new lots while ADX(14) ≥ 25 and −DI > +DI on
completed daily bars; unmeasured. Ultimate-RSP's core vote is Wilder's +DM, one of two robust ridges
on RSP. Verdict: worth testing as a gate; the caveat is lag: ADX is double-smoothed and peaks after
the move.

## The rule

### As published (Wilder 1978)

```
+DM, -DM = Wilder's directional movements; TR = true range
+DI = 100 x smoothed(+DM) / ATR; -DI = 100 x smoothed(-DM) / ATR      # Wilder smoothing, n = 14
DX = 100 x |+DI - -DI| / (+DI + -DI); ADX = smoothed(DX)
trend trade: long when +DI > -DI and ADX > 25; flat when ADX < 20
```

Here (`AdxTrendGate`): blocked while ADX(`period`=14) ≥ `threshold` (25) and −DI > +DI; the gate
reads only completed sessions and never sells.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Harvest gate | grid only while ADX < threshold, either direction | plan.md's proposal |
| +DM vote | +DM below its trailing median (upside volatility) | Ultimate-RSP |
| DMI crossover | +DI vs −DI alone | Wilder 1978 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily OHLC | `ohlcv_daily` | DM, TR, ADX (required) | completed sessions; act next session | present | — |
| The market's bars | `benchmark_closes` | ADX on QQQ for TQQQ (optional, L15) | as above | present | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`); as published, exposure timing (`signal`).
* **Return / drawdown:** a strong-downtrend gate stops lot accumulation deep in crashes, at the cost
  of fewer buys at their bottoms; it should cost little in uptrends.
* **With the grid and the no-loss guard:** never sells; shapes inventory only.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk55_adx`, `signal_params: "period=14,threshold=25"` | allowed | built, unmeasured |
| Gate on `hf_signal_gated` | `adx_gate: strong_downtrend` | allowed | built, unmeasured |
| Buy policy in composition | `composed`, `buy: rk55_adx` | allowed | built, unmeasured |
| Trend trade with a short side | — | excluded | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `leveraged_etfs`, `individual_stocks` | unknown | mechanism (trend strength vs chop) | in scope |
| `futures`, `commodity_etfs` | traditional home | practitioner (Wilder) | futures out of scope |

## Evidence

### For

* **Wilder (1978)**: introduced ADX/DMI, ATR, Parabolic SAR and RSI. (Secondary sources.)
* The general technical-analysis record (Park & Irwin 2007). (Abstract.)

### Against, and what it means here

* **No academic study of ADX filtering found.**
* Double smoothing: slow, peaks after the move.
* V15's ADX flags carried the same-session lookahead (ledger caveat 1).

### What this repository has measured

* Nothing causal on ADX itself.
* Ultimate-RSP's +DM vote (with ADOSC): 11.2% CAGR at 11.9% max DD on RSP, against buy-and-hold's
  12.0% at 39.1% ([ultimate-rsp.md](../research/ultimate-rsp.md)).

## Evaluation

Not evaluated yet; data present. Pre-register `exposure` mode, decision = 1 unless ADX(14) ≥ 25 and
−DI > +DI (the gate's open days), thresholds 25 and 30, on the core spread, TQQQ from QQQ's bars too.
Engine: `rk55_adx` against `hf_entry_gated` with `signal: off`, 2020 and 2022 apart.

## Influence ranking

Unrated.

## Failure modes

1. **Late:** the gate shuts after a crash is well under way and opens late.
2. **Missed bottoms:** strong downtrends end with capitulation, the grid's best buys.

## Related and equivalent algorithms

* [MACD](macd-signal-line-crossover.md) (RK46), [Dual MA Crossover](dual-moving-average-crossover.md)
  (RK62): direction rules it would filter.
* [Parabolic SAR](parabolic-sar-trend-stop.md) (RK70), [ATR Sizing](atr-based-position-sizing.md)
  (RK67): Wilder's other tools.
* V15 (TA-Lib regime sweep).

## Open questions

* Does the gate cut 2020/2022 inventory without costing the 2023–2024 trend?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Wilder, J. W. (1978). *New Concepts in Technical Trading Systems*. Trend Research. Secondary
  descriptions.
* Park, C.-H., Irwin, S. H. (2007). *Journal of Economic Surveys* 21(4), 786–826. Abstract.
* This repository: `plan.md`, `research/strategies/signal_gates.py`,
  `research/strategies/ultimate_rsp_sizing.py`, [ultimate-rsp.md](../research/ultimate-rsp.md).
