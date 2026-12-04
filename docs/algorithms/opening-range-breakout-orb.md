---
name: opening-range-breakout-orb
title: Opening Range Breakout (ORB)
description: >-
  Trade the break of the first minutes' high or low (five minutes in the recent studies), flat
  by the close. Net-profitable on news-driven "stocks in play" in the authors' own work, but an
  index replication reproduced the gross edge and found nothing net. The day trade is out of
  scope; its downside half is the N2 opening-range buy gate (and `rk110_orb`), measured as a
  refinement. Needs minute bars.
kind: algorithm
id: RK110
rank: 110
family: Breakout / intraday
roles: [entry_gate, signal]
inputs: [ohlcv_intraday]
timeframe: intraday
asset_classes: [individual_stocks, index_etfs, leveraged_etfs, futures]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk110_orb, hf_entry_gated]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:OpeningRangeGate, research.catalog.trend_following:orb_trade, research.strategies.entry_gates:BreakdownGate]
related: [C-M2, N2, RK69, RK79, RK68]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Opening Range Breakout (ORB)

**Ledger ID RK110** · rank 110 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Trade the break of the first minutes' high or low. Zarattini, Barbon & Aziz (2024) report large net
profits on "stocks in play" (unusually high volume on news); an independent replication on five index
CFDs reproduced the gross edge and found nothing net. TQQQ is an index product, so the index result is
the relevant one. It needs minute bars, present for TQQQ, QQQ, SPY and IWM. The day trade (`orb_trade`,
C-M2) is research code; its downside half is the N2 opening-range gate on `hf_entry_gated` and the
library gate `rk110_orb` (`OpeningRangeGate`). Verdict: reference only; N2 trimmed TQQQ/SOXL drawdown 6–9
points for 1.5–2.3 points of CAGR and was neutral inside Ultimate (L3).

## The rule

### As published (Zarattini, Barbon & Aziz 2024)

```
opening range = high and low of the first 5 minutes
long above the range high, short below the range low (stocks in play: top 20 by relative volume on news)
stop at the opposite side or a fraction of ATR; flat at the close
gate (this project): no new lots while price is below the opening range's low
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| London breakout | the Asian-session box in FX | RK69 |
| Gap continuation | the gap from the prior close | RK79 |
| Dual Thrust | a range-scaled band | RK68 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Minute bars | `ohlcv_intraday` | the range and breaks (required) | bars before t plus t's open | present (TQQQ QQQ SPY IWM) | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`); as published, an intraday `signal`.
* **With the grid:** pauses new lots during an opening breakdown; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| N2 opening-range gate | `hf_entry_gated`, `entry_gate: opening_range` | allowed | built; measured (batch) |
| Library gate | `strategy_id: rk110_orb` | allowed | built, unmeasured |
| ORB day trade | `trend_following.orb_trade` | excluded: short side, flatten at close | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `individual_stocks` (stocks in play) | claimed | published (authors' own) | in scope; needs news/volume screening |
| `index_etfs`, `futures` | gross only | published replication (net zero) | futures out of scope |
| `leveraged_etfs` | as a gate | measured (L3) | in scope |

## Evidence

### For

* **Zarattini, Barbon & Aziz (2024)**, SFI RP 24-98: a 5-minute ORB on the top 20 stocks in play earned
  over 1,600% net, Sharpe 2.81. (Abstract; authors' results.)

### Against, and what it means here

* **Independent replication (MQL5 blog, 2026)**: NQ, SPX, Dow, DAX and FTSE CFDs, 2015–2026: gross
  reproduced, net zero. (Title and summary.)
* The edge depends on stock-specific news flow.

### What this repository has measured

* Gate batch: N2 trims TQQQ/SOXL drawdown 6–9 points for 1.5–2.3 points of CAGR; inside Ultimate N2
  Calmar 2.17 against ~2.16, neutral ([ultimate-algorithm.md](../research/ultimate-algorithm.md) L3,
  experiment 18).

## Evaluation

Not screened; an intraday gate has no daily exposure analogue. The engine measurement above is the one to
quote.

## Influence ranking

Unrated (engine-measured as a refinement).

## Failure modes

1. **Costs** consume the index edge.
2. **Opening flushes that reverse** keep the grid out of good buys.

## Related and equivalent algorithms

* [London Session Breakout](london-session-breakout.md) (RK69), [Opening Gap Continuation](opening-gap-continuation.md)
  (RK79), [Dual Thrust](dual-thrust-breakout.md) (RK68).
* C-M2, N2.

## Open questions

* None; researched as a gate.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Zarattini, C., Barbon, A., Aziz, A. (2024). "A Profitable Day Trading Strategy For The U.S. Equity
  Market." Swiss Finance Institute RP 24-98. Abstract.
* An ORB replication on five indices, MQL5 blog, 2026. Title and summary.
* This repository: ledger C-M2, N2; `research/catalog/trend_following.py`;
  `research/strategies/entry_gates.py`.
