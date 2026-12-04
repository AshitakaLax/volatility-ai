---
name: london-session-breakout
title: London Session Breakout
description: >-
  Mark the Asian session's high and low and trade a break of that box after the London open,
  with a stop and target, flat by session end; an FX practitioner staple with no academic
  test. The trade is out of scope (FX, stops, short side); mapped to US hours its downside
  half is the N2 opening-range and N3 prior-low buy gates, which pause new grid lots after a
  breakdown and measured as refinements. Needs minute bars.
kind: algorithm
id: RK69
rank: 69
family: Breakout / session
roles: [entry_gate, signal]
inputs: [ohlcv_intraday]
timeframe: intraday
asset_classes: [fx, futures, index_etfs, leveraged_etfs]
project_fit: reference_only
implemented: research
strategy_ids: [hf_entry_gated]
code: [research.catalog.je_suis_tm:london_breakout_trades, research.strategies.entry_gates:BreakdownGate]
related: [Q4, N2, N3, RK110, RK68, C-M2]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# London Session Breakout

**Ledger ID RK69** · rank 69 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Mark the high and low of the quiet Asian session; when London opens, trade a break of that box with a
stop and target, flat by session end. It is an FX practitioner staple; no academic test was found, and
its nearest published relative, the equity opening-range breakout (C-M2, RK110), did not survive a
third-party replication with spread and slippage. It needs minute bars. The trade is out of scope (spot
FX, stops, short side). Mapped onto US hours, its downside half is built as buy gates on
`hf_entry_gated`: N2 (`opening_range`, no new lots while price is below the first N minutes' low) and N3
(`prior_low`, the gap variant). Verdict: reference only; N2 trimmed TQQQ/SOXL drawdown 6–9 points for
1.5–2.3 points of CAGR in the gate batch, and was neutral inside Ultimate (L3).

## The rule

### As practised

```
box = high and low of the pre-London window (e.g. 00:00-06:55 UTC; quant-trading: the last Tokyo hour)
in the first minutes after the London open: long above the box high, short below the box low
skip a break that overshoots the box by more than a set distance; stop and target fixed; flat at session end
N2 gate (this project): block new lots while price is below the low of the first N minutes of the US session
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Opening-range gate (US) | N2 | this repository |
| Prior-session low | N3 | this repository |
| Equity ORB trade | long/short on the first 5 minutes | Zarattini & Aziz 2023 (RK110, C-M2) |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Minute bars | `ohlcv_intraday` | the box and breaks (required) | bars before t plus t's open | present (TQQQ QQQ SPY IWM); no FX | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`).
* **With the grid:** pauses new lots during an opening breakdown; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| N2 opening-range gate | `hf_entry_gated`, `entry_gate: opening_range` (`config/probe_entry_gate_opening_range.yaml`) | allowed | built; measured in the gate batch |
| N3 prior-low gate | `entry_gate: prior_low` | allowed | built; measured |
| FX session breakout | `je_suis_tm.london_breakout_trades` | excluded: FX, stops, shorts | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `fx` | practitioner home | practitioner | out of scope |
| `futures` | ORB replication negative after costs | published (summary) | out of scope |
| `index_etfs`, `leveraged_etfs` | as a gate | measured (L3) | in scope |

## Evidence

### For

* Practitioner material only (DailyForex, StockSharp's "London BreakOut Classic"). The owner-supplied
  answer cites Chaboud et al. (2014), which studies algorithmic trading and FX efficiency, not session
  breakouts.

### Against, and what it means here

* **No academic study found.** DST and server-time handling move the boundaries (the CSV's caveat).
* **Nearest published evidence:** Zarattini & Aziz (2023) report a 5-minute ORB on QQQ with 33%
  annualised alpha net of commissions; a third-party replication on five index futures found nothing
  after spread and slippage. (Summaries.)

### What this repository has measured

* Gate batch: N1–N4, X1, Q10 move CAGR about ±0.5 points on most funds; N2 trims TQQQ/SOXL drawdown 6–9
  points for 1.5–2.3 points of CAGR. Inside Ultimate, N2 Calmar 2.17, N3 2.08, against the base's ~2.16:
  neutral ([ultimate-algorithm.md](../research/ultimate-algorithm.md) L3, experiment 18).

## Evaluation

Not screened; an intraday gate has no daily exposure analogue. The engine measurements above are the
result to quote.

## Influence ranking

Unrated (engine-measured as a refinement).

## Failure modes

1. **Opening flushes that reverse** keep the grid out of its best buys.
2. **Stale reference** after a long block.

## Related and equivalent algorithms

* [Opening Range Breakout](opening-range-breakout-orb.md) (RK110): the equity version.
* [Dual Thrust Breakout](dual-thrust-breakout.md) (RK68): the N1 gate.
* Q4, N2, N3, C-M2.

## Open questions

* None; the gate is measured as neutral inside Ultimate.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Practitioner descriptions (DailyForex, StockSharp). No primary or academic source.
* Zarattini, C., Aziz, A. (2023). "Can Day Trading Really Be Profitable?" SSRN 4416622. Abstract and
  summaries, plus an MQL5 blog replication (not peer reviewed).
* This repository: ledger Q4, N2, N3, C-M2; `research/catalog/je_suis_tm.py`;
  `research/strategies/entry_gates.py`; [ultimate-algorithm.md](../research/ultimate-algorithm.md).
