---
name: turn-of-the-month-effect
title: Turn-of-the-Month Effect
description: >-
  Hold more equity from the last trading day of a month through the first three of the next;
  over 1926–2005 US investors earned essentially no market premium outside those four days.
  One of the few entries that fits as is (long-only, index-level, daily): reach for it as a
  lot-size boost or buy gate on the TQQQ grid. Calendar effects weaken once published, and
  four days a month give few trades to confirm it after 2008. Not built. Needs daily bars and a
  trading calendar.
kind: algorithm
id: RK153
rank: 153
family: Calendar / seasonality
roles: [sizer, entry_gate, signal]
inputs: [ohlcv_daily, event_calendar]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, sector_etfs, individual_stocks]
project_fit: worth_testing
implemented: "no"
strategy_ids: []
code: []
related: [V6, RK154, RK211]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Turn-of-the-Month Effect

**Ledger ID RK153** · rank 153 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Hold more equity from the last trading day of a month through the first three of the next. McConnell & Xu
(2008) found that over 1926–2005 US investors earned essentially no market premium outside these four days,
unexplained by risk, size or fund flows; later studies disagree on whether it persists (some find it moved
earlier or faded). It needs daily bars and the NYSE calendar, both present. No code exists. It is listed as
an open entry lead in `docs/research/README.md`. Verdict: worth testing as a lot boost or buy gate on TQQQ,
the grid already boosting lots on event days (V6); the caveat is post-publication decay, so judge it on
post-2008 data.

## The rule

### As published (McConnell & Xu 2008)

```
turn-of-month window = trading day -1 through +3 around each month end
hold the index in the window, cash otherwise (or: overweight in the window)
grid form (here): lot size x boost inside the window, or buys allowed only inside it
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Shifted window | earlier days | an S&P 500 study, 2001–2011 |
| Event-day lot boost | megacap earnings, FOMC | V6 |
| Overnight-only | close-to-open returns | RK154 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily bars | `ohlcv_daily` | returns (required) | completed sessions | present | — |
| Trading calendar | `event_calendar` | month-end trading days (required) | known in advance | present (NYSE calendar in the engine) | — |

## How it influences the outcome

* **Channel:** lot size (`sizer`) or buy permission (`entry_gate`); standalone a timing `signal`.
* **With the grid:** more inventory bought just before month end; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Lot boost in the window | a `turn_of_month` sizer in `signal_library.py` | allowed | not built |
| Buy gate | buys only in the window | allowed | not built |
| Standalone long-or-cash | `algo_eval` adapter | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | historically yes | published (McConnell & Xu 2008, US 1926–2005; also other countries) | in scope |
| `leveraged_etfs` | mechanism | in scope |
| `sector_etfs`, `individual_stocks` | partly | published (equal-weighted effect larger) | in scope |

## Evidence

### For

* **McConnell & Xu (2008)**, *FAJ* 64(2): turn-of-month daily returns 0.15% (value-weighted) and 0.22%
  (equal-weighted), 1926–2005; no reward for market risk outside them; not explained by volume or flows.
  (Abstract.)

### Against, and what it means here

* An S&P 500 study (2001–2011) finds the effect earlier in the month; a 2025 paper is titled "The
  disappearing turn-of-month effect". (Secondary sources; title only.)
* Few trades a year to confirm it.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; needs an adapter only. Pre-register `exposure` mode, decision = 1 on trading days −1..+3, on
the core spread, with 2017–present reported apart.

## Influence ranking

Unrated.

## Failure modes

1. **Decay** after publication.
2. **Few observations** per year.

## Related and equivalent algorithms

* [Overnight Equity Anomaly](overnight-equity-anomaly.md) (RK154): another calendar-time split.
* [Macro Surprise Economic Release](macro-surprise-economic-release-strategy.md) (RK211): event days.
* V6 (event-day lot boost).

## Open questions

* Is there any turn-of-month effect in TQQQ since 2010?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* McConnell, J. J., Xu, W. (2008). "Equity Returns at the Turn of the Month." *Financial Analysts Journal*
  64(2), 49–64. Abstract.
* "The disappearing turn-of-month effect" (2025). Title only.
