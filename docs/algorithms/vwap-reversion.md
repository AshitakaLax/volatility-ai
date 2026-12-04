---
name: vwap-reversion
title: VWAP Reversion
description: >-
  Fade intraday deviations from the session VWAP back toward it when order flow is not strongly
  directional. VWAP's academic role is as an execution benchmark; no peer-reviewed test of VWAP
  reversion exists. Reach for it only as a grid buy gate (`rk150_vwap`, C-MS3's VWAP gate);
  as a stand-alone intraday strategy it contradicts the grid's hold-to-target lots, and costs
  consume edges this small. Needs minute bars with volume.
kind: algorithm
id: RK150
rank: 150
family: Mean reversion / intraday
roles: [entry_gate, entry_level, signal]
inputs: [ohlcv_intraday]
timeframe: intraday
asset_classes: [index_etfs, leveraged_etfs, individual_stocks]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk150_vwap]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:VwapReversionGate, research.strategies.intraday_gates:VwapGate, research.strategies.intraday_gates:session_vwap]
related: [C-MS3, RK208, RK363, RK147]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# VWAP Reversion

**Ledger ID RK150** · rank 150 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Fade intraday deviations from the session VWAP back toward it when order flow is not strongly directional.
VWAP's academic role is as an execution benchmark (Berkowitz, Logue & Noser 1988); no peer-reviewed test of
VWAP reversion was found, only vendor code and blogs. It needs minute bars with volume, present for TQQQ,
QQQ, SPY and IWM. It is built as the grid gate `rk150_vwap` (`VwapReversionGate`) and as C-MS3's
`intraday_gates.VwapGate` (buys only below session VWAP), unmeasured. Verdict: reference only; the caveat is
that intraday edges this small are consumed by costs, and a stand-alone intraday fade contradicts the
grid's per-lot targets.

## The rule

```
VWAP_t = sum(price x volume) / sum(volume) since the session open
deviation d_t = (close_t - VWAP_t) / VWAP_t (or in ATR / std units)
buy when d_t < -k and order flow is balanced; exit at VWAP
gate here: grid buys allowed only below VWAP (or k below it)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Anchored VWAP | VWAP from an event, not the open | RK208 |
| VWAP execution | slice orders to match VWAP | execution (RK363 family) |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Minute bars with volume | `ohlcv_intraday` | VWAP (required) | bars up to t | present (TQQQ QQQ SPY IWM) | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`) and buy price (`entry_level`).
* **With the grid:** buys only at below-average prices of the session; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk150_vwap` | allowed | built, unmeasured |
| VWAP gate (C-MS3) | `intraday_gates.VwapGate` | allowed | research |
| Intraday fade | — | allowed but contradicts hold-to-target lots | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `leveraged_etfs`, `individual_stocks` | unknown | mechanism | in scope |

## Evidence

### For

* VWAP as an execution benchmark: **Berkowitz, Logue & Noser (1988)**. (Standard reference.)

### Against, and what it means here

* **No peer-reviewed study** of VWAP reversion; vendor backtests only.
* Costs consume small intraday edges.

### What this repository has measured

Nothing.

## Evaluation

Not screened; an intraday gate has no daily exposure analogue. Engine test: `rk150_vwap` against
`hf_entry_gated` with `signal: off`.

## Influence ranking

Unrated.

## Failure modes

1. **Trend days:** price stays below VWAP all session.
2. **Costs.**

## Related and equivalent algorithms

* [Anchored VWAP Reclaim/Rejection](anchored-vwap-reclaim-rejection.md) (RK208).
* [TWAP Execution](twap-execution.md) (RK363): the execution side.
* [Moving-Average Z-Score Reversion](moving-average-z-score-reversion.md) (RK147).
* C-MS3.

## Open questions

* None beyond the gate's engine test.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Berkowitz, S. A., Logue, D. E., Noser, E. A. (1988). "The Total Cost of Transactions on the NYSE."
  *Journal of Finance* 43(1). Standard reference.
