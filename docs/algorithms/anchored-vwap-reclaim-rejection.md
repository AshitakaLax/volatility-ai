---
name: anchored-vwap-reclaim-rejection
title: Anchored VWAP Reclaim / Rejection
description: >-
  VWAP anchored at an event (a swing high or low, an earnings or FOMC session) is the average
  price paid since; a reclaim says buyers since the event are back in profit, a rejection the
  opposite. A discretionary practitioner method with no academic test. Reach for it only as a
  grid buy gate (`rk208_avwap`, anchored at swing highs or lows); anchor choice is easy to fit in
  hindsight. Needs minute or daily bars with volume.
kind: algorithm
id: RK208
rank: 208
family: Volume / VWAP
roles: [entry_gate, signal]
inputs: [ohlcv_intraday, ohlcv_daily, event_calendar]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk208_avwap]
code: [research.strategies.signal_gates:AnchoredVwapGate, research.strategies.signal_gated_sizing:SignalGatedSizing, research.strategies.intraday_gates:session_vwap, research.strategies.intraday_gates:VwapGate]
related: [RK150, C-MS3, V6]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Anchored VWAP Reclaim / Rejection

**Ledger ID RK208** · rank 208 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

VWAP anchored at an event (an earnings release, a swing low, the open) is the average price paid by
everyone who traded since. Price reclaiming it says the buyers since the event are back in profit;
rejection says the opposite. The practice comes from discretionary traders (associated with Brian
Shannon); no academic test was found. It needs bars with volume. It is built as the grid gate
`rk208_avwap` (`AnchoredVwapGate`, `avwap_gate=swing_high|swing_low` on `hf_signal_gated`), unmeasured;
the session-anchored form is C-MS3's `VwapGate`. Verdict: reference only; anchors are easy to choose in
hindsight, and a volume-weighted average carries the same lag as any other.

## The rule

```text
AVWAP_t = sum(typical price x volume, anchor..t) / sum(volume, anchor..t)
long after a close back above AVWAP (reclaim); exit or avoid on a rejection from below
gate here: grid buys blocked while price is below the AVWAP from the last swing high (or allowed near the swing-low AVWAP)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Session VWAP | anchored at the open | RK150, C-MS3 |
| Event anchors | FOMC or earnings-reaction sessions | would reuse V6's event list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Bars with volume | `ohlcv_intraday` / `ohlcv_daily` | AVWAP (required) | from the anchor up to t | present | — |
| Event dates | `event_calendar` | event anchors (optional) | known in advance | present (FOMC, megacap earnings) | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`).
* **With the grid:** pauses buying while price sits below a recent swing-high AVWAP; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk208_avwap` | allowed | built, unmeasured |
| Event-anchored variant | extend `AnchoredVwapGate` with V6's events | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `leveraged_etfs`, `individual_stocks` | unknown | practitioner | in scope |

## Evidence

### For

* Practitioner sources only. (Not opened.)

### Against, and what it means here

* **No academic test found.** Hindsight anchors (the CSV's caveat); moving-average lag.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; a daily-anchored form could be screened in `exposure` mode (decision = 1 above the
swing-low AVWAP), expected negligible.

## Influence ranking

Unrated.

## Failure modes

1. **Hindsight anchors.**
2. **Lag** like any average.

## Related and equivalent algorithms

* [VWAP Reversion](vwap-reversion.md) (RK150), C-MS3.

## Open questions

* None until the session VWAP gate is measured.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Practitioner descriptions of anchored VWAP found by search. No academic source.
* This repository: `research/strategies/intraday_gates.py`, `research/strategies/signal_gates.py`, ledger
  C-MS3.
