---
name: macro-surprise-economic-release-strategy
title: Macro Surprise / Economic Release Strategy
description: >-
  Trade the market's reaction to scheduled macro releases (CPI, payrolls, FOMC) when the
  number differs from consensus. The reaction trade is a sub-second institutional game and out
  of scope; what matters for a long-only holder is that equity premia concentrate on
  announcement days and before FOMC decisions. Reach for the calendar half, already the
  champion's FOMC-day lot boost (V6); a pre-FOMC-session boost is a cheap variant. Needs the
  event calendar.
kind: algorithm
id: RK211
rank: 211
family: Event-driven / macro
roles: [sizer, signal]
inputs: [event_calendar, macro_releases, ohlcv_intraday]
timeframe: event
asset_classes: [index_etfs, leveraged_etfs, futures, fx, bond_etfs]
project_fit: in_use
implemented: partial
strategy_ids: [hf_local_reference]
code: [research.strategies.high_frequency_sizing:HighFrequencyLocalReferenceSizing]
related: [V6, RK41, RK153]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Macro Surprise / Economic Release Strategy

**Ledger ID RK211** · rank 211 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Trade rates, FX or equity-index futures in the seconds and minutes after a scheduled release when the number
differs from consensus. That reaction is a speed game for institutional desks. The finding that matters for a
long-only holder is different: equity excess returns concentrate on announcement days (11.4 bp against
1.1 bp on other days, 1958–2009; Savor & Wilson 2013) and in the 24 hours before FOMC decisions (Lucca &
Moench 2015). It needs the event calendar (present: FOMC, CPI/jobs/PPI/PCE, megacap earnings) and, for the
surprise, consensus snapshots (not held). The calendar half is in use: V6 boosts the champion's lots on FOMC
days (2.5×; about +1.7 points on a 166% backtest return). Verdict: in use (partial); a pre-FOMC-session
boost is the one cheap variant to test.

## The rule

### As published

```text
surprise = (actual - consensus) / std(past surprises), known at the release timestamp
trade the instrument's expected response in the first minutes; flat after the event window
long-only reading (Savor & Wilson; Lucca & Moench): hold more equity on announcement days / the day before FOMC
V6 (here): lot size x 2.5 on FOMC decision days, from a hand-verified calendar
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Pre-FOMC drift | the session before the decision | Lucca & Moench 2015 |
| Inflation regime | slow macro state | RK41 |
| Turn of the month | calendar days | RK153 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Event dates | `event_calendar` | the days (required) | known in advance | present (`engine/data/fomc_calendar.py`, `macro_calendar.py`) | — |
| Releases and consensus | `macro_releases` | the surprise (optional) | release time stamp; consensus snapshot before it | partial (FRED actuals; no consensus) | ask the user for consensus data |
| Minute bars | `ohlcv_intraday` | the intraday reaction | bars after the release | present | — |

## How it influences the outcome

* **Channel:** lot size on event days (`sizer`); as published, a short-lived `signal`.
* **With the grid:** larger lots on high-volatility event days harvest more; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| FOMC-day lot boost | V6 on `hf_local_reference` | allowed | built, measured |
| Pre-FOMC-session boost | V6's calendar shifted one session earlier | allowed | not built |
| Release reaction trade | — | out of character (sub-second; futures/FX) | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | yes (announcement premium) | published (Savor & Wilson 2013; Lucca & Moench 2015) | in scope |
| `leveraged_etfs` | as V6 | measured | in scope |
| `futures`, `fx`, `bond_etfs` | yes (reaction) | published (Andersen et al. 2003) | futures/fx out of scope |

## Evidence

### For

* **Savor & Wilson (2013)**, *JFQA* 48(2): 11.4 bp vs 1.1 bp, 1958–2009; Sharpe about ten times higher;
  an update reports 10.7 vs 0.9 bp for 1961–2023. (Abstract and summaries.)
* **Lucca & Moench (2015)**, *Journal of Finance* 70(1): pre-FOMC drift. (Not re-checked.)
* **Andersen, Bollerslev, Diebold & Vega (2003)**, *AER* 93(1): surprises jump exchange rates within
  minutes. (Not re-checked.)

### Against, and what it means here

* Consensus snapshots and release time stamps must be point-in-time (the CSV's caveat).
* The reaction trade needs sub-second execution.

### What this repository has measured

* FOMC days carry +34.1% realised intraday volatility (74 sessions); V6's 2.5× boost added about 1.7 points
  to a 166% backtest return (`high_frequency_sizing.py` docstring).

## Evaluation

The calendar half is engine-measured (V6). A screen of the announcement-day premium could use `exposure` mode
with decision = 1 on event days, on QQQ and TQQQ.

## Influence ranking

Unrated.

## Failure modes

1. **Event-day selloffs** with boosted lots.
2. **Calendar errors** (the calendar is hand-verified; the FOMC/earnings lists need extending past 2026).

## Related and equivalent algorithms

* [Inflation-Regime Rotation](inflation-regime-asset-rotation.md) (RK41), [Turn of the Month](turn-of-the-month-effect.md)
  (RK153).
* V6.

## Open questions

* Does a pre-FOMC boost add to V6 under causal fills?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Savor, P., Wilson, M. (2013). "How Much Do Investors Care About Macroeconomic Risk?" *Journal of Financial
  and Quantitative Analysis* 48(2). Abstract.
* Lucca, D. O., Moench, E. (2015). "The Pre-FOMC Announcement Drift." *Journal of Finance* 70(1). Not
  re-checked.
* Andersen, T. G., Bollerslev, T., Diebold, F. X., Vega, C. (2003). "Micro Effects of Macro Announcements."
  *American Economic Review* 93(1). Not re-checked.
* This repository: `research/strategies/high_frequency_sizing.py` (V6).
