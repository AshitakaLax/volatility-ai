---
name: dual-thrust-breakout
title: Dual Thrust Breakout
description: >-
  Each day, long above the open plus k₁ × an N-day range and short below the open minus k₂ ×
  the range, reversing on the opposite break and flat at the close (attributed to Michael
  Chalek). The trade is out of scope (short side, end-of-day flattening); its lower band is
  built as the N1 buy gate, which pauses the grid's new lots during a breakdown. Measured as
  one of the gates that move CAGR about ±0.5 points. No primary or academic source. Needs
  daily and minute bars.
kind: algorithm
id: RK68
rank: 68
family: Breakout / intraday
roles: [entry_gate, signal]
inputs: [ohlcv_daily, ohlcv_intraday]
timeframe: intraday
asset_classes: [futures, index_etfs, leveraged_etfs, crypto]
project_fit: reference_only
implemented: research
strategy_ids: [hf_entry_gated]
code: [research.catalog.je_suis_tm:dual_thrust_trades, research.strategies.entry_gates:BreakdownGate]
related: [Q7, N1, RK69, RK110, RK43]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Dual Thrust Breakout

**Ledger ID RK68** · rank 68 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Each day, compute a range from the last N days, then go long if price breaks above the open plus
k₁ × range and short if it breaks below the open minus k₂ × range, reversing on the opposite break and
flat at the close. Attributed to Michael Chalek (1980s), it is a staple of Chinese futures quant
education and of quant-trading (Q7); no primary publication or academic study was found. It needs
daily bars for the range and minute bars for the breaks. The trade is out of scope (short side,
end-of-day flattening); its lower band is the N1 buy gate on `hf_entry_gated`
(`BreakdownGate` mode `dual_thrust`): no new lots while price is below the lower band. Verdict:
reference only; the gate family measured as a refinement (±0.5 points of CAGR on most funds, L3).

## The rule

### As practised (Chalek; QuantConnect tutorial)

```
range = max(HH - LC, HC - LL) over the last N days       # HH highest high, LC lowest close, HC highest close, LL lowest low
upper = open + k1 x range; lower = open - k2 x range
long above upper, short below lower; reverse on the opposite cross; flat at the close
N1 gate (this project): block new lots while price is below `lower`; release on reclaim or next session
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Opening-range gate | the first N minutes' low | N2 (RK69, RK110) |
| Prior-low gate | yesterday's low | N3 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily OHLC | `ohlcv_daily` | the range (required) | prior sessions only | present | — |
| Minute bars | `ohlcv_intraday` | the session open and breaks (required) | bars before t plus t's open | present (TQQQ QQQ SPY IWM) | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`); as published, an intraday `signal`.
* **With the grid:** the gate blocks new lots through the trigger level during a breakdown; it never
  sells. After a long block the grid's reference can be stale (read gate probes under causal fills).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| N1 buy gate | `hf_entry_gated` with `entry_gate: dual_thrust` (`config/probe_entry_gate_dual_thrust.yaml`) | allowed | built; measured in the gate batch |
| Long/short intraday trade | `je_suis_tm.dual_thrust_trades` | excluded: short side, flatten at close | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `futures` | practitioner home | practitioner | out of scope |
| `index_etfs`, `leveraged_etfs` | as a gate, marginal | measured (gate batch, L3) | in scope |
| `crypto` | practitioner use | practitioner | out of scope |

## Evidence

### For

* Attributed to Michael Chalek, 1980s; QuantConnect's tutorial says it works better in trends.
  (Summaries.)

### Against, and what it means here

* **No academic study found**; parameter-heavy (N, k₁, k₂); intraday reversals and flattening realise
  losses.

### What this repository has measured

* The gate batch N1–N4, X1, Q10 moved CAGR by about ±0.5 points on most funds
  ([ultimate-algorithm.md](../research/ultimate-algorithm.md) L3).

## Evaluation

Not screened; an intraday gate has no daily exposure analogue. The engine batch above is the
measurement.

## Influence ranking

Unrated (engine-measured as a refinement).

## Failure modes

1. **Stale reference** after a long block.
2. **Missing the bottom** of an intraday flush.

## Related and equivalent algorithms

* [London Session Breakout](london-session-breakout.md) (RK69) and [Opening Range Breakout](opening-range-breakout-orb.md)
  (RK110): the N2/N3 gate relatives.
* [Donchian / Turtle](donchian-turtle-channel-breakout.md) (RK43): the daily breakout.
* Q7, N1.

## Open questions

* None; the gate family is measured as a refinement.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* QuantConnect, "Dual Thrust Trading Algorithm" tutorial; practitioner write-ups (attribution to
  Michael Chalek).
* This repository: ledger Q7, N1; `research/catalog/je_suis_tm.py`; `research/strategies/entry_gates.py`;
  [ultimate-algorithm.md](../research/ultimate-algorithm.md) (L3).
