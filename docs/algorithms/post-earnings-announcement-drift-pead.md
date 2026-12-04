---
name: post-earnings-announcement-drift-pead
title: Post-Earnings Announcement Drift (PEAD)
description: >-
  After an earnings surprise, prices kept drifting in its direction for weeks: buy after
  large positive standardised surprises and hold about 60 sessions. Reach for it only as a
  long-only small-cap event book; recent work finds the drift gone in large stocks since 2006
  (disputed), so it is not worth building for the Nasdaq-100 megacaps that move this book.
  Needs point-in-time EPS surprises with announcement times and a stock universe, neither held
  here.
kind: algorithm
id: RK45
rank: 45
family: Event-driven / earnings
roles: [allocator, signal]
inputs: [earnings_surprises, stock_universe, event_calendar, multi_asset_closes]
timeframe: event
asset_classes: [stock_universe, individual_stocks]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:earnings_drift]
code: [research.strategies.allocator_library:earnings_drift, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:sue, research.catalog.factors:event_drift_trades]
related: [RK207, RK29, RK40, V6]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Post-Earnings Announcement Drift (PEAD)

**Ledger ID RK45** · rank 45 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

After an earnings surprise, prices kept moving in the surprise's direction for weeks. Buy after
large positive standardised surprises (and short after negative ones in the academic form). It was
one of the most robust anomalies for decades (Ball & Brown 1968; Bernard & Thomas 1989), but
Martineau (2022) argues it has disappeared: since 2006 in large stocks, more recently in microcaps.
Others answer that the result depends on research design, or that an overnight version persists.
It needs EPS surprises with announcement times and a stock universe; the repository has release
dates for the megacaps (EDGAR) but not surprises. It is built as the long-only `earnings_drift`
allocator (backtest only), unmeasured. Verdict: reference only; for the megacaps that move TQQQ the
drift appears gone, so a surprise-conditioned version of V6 is not worth building.

## The rule

### As published (Bernard & Thomas 1989)

```
SUE = (EPS - expected EPS) / std of past surprises (or the consensus surprise, or the announcement return)
buy the top decile after the announcement, hold ~60 trading days; short the bottom decile in the academic form
```

Here: `allocator_library.earnings_drift` holds the top SUE names for a fixed window after each
announcement (`factors.sue`, `event_drift_trades`), from a fundamentals table dated by publication.

### Variants

| Variant | What changes | Source |
|---|---|---|
| SUE ranking (monthly) | cross-sectional, not event-timed | RK207 |
| Overnight drift (OPEAD) | the overnight component only | 2025 working paper (summary) |
| Revision-based surprise | analyst revisions | RK40 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| EPS surprises | `earnings_surprises` | SUE (required) | announcement time stamp; act the next session | file only (release dates only) | `--data fundamentals=FILE` (ask the user) |
| Stock universe | `stock_universe` | the cross-section | members as of each date | missing | ask the user |
| Earnings dates | `event_calendar` | timing | known in advance | present for megacaps (`earnings_calendar.py`, EDGAR file) | — |
| Daily closes | `multi_asset_closes` | returns | after the close | present for ETFs only | — |

## How it influences the outcome

* **Channel:** event-timed weights (`allocator`) in a stock book.
* **With the grid:** none. V6 already boosts lots on megacap earnings days for the volatility, not
  the surprise.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only event basket | `python -m tools.portfolio_book --allocator earnings_drift --data fundamentals=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |
| Surprise-conditioned V6 on TQQQ | — | allowed | not worth building (drift gone in megacaps) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | historically yes; now disputed | published (Bernard & Thomas 1989; Martineau 2022) | in scope; data missing |

## Evidence

### For

* **Bernard & Thomas (1989)**: a delayed price response, not a risk premium. (Not re-checked.)
* **Fink (2021)** (the CSV's reference): survey; explanations fall into risk, frictions and
  behaviour, and none alone accounts for the drift. (Abstract.)

### Against, and what it means here

* **Martineau (2022)**, *Critical Finance Review* 11(3–4): prices now absorb surprises on the
  announcement day; no drift in large stocks since 2006, recently none in microcaps. (Abstract.)
* **Pushback** (summaries): Subrahmanyam (2025 working paper) attributes the disagreement to design;
  another paper finds an overnight drift.
* *For this project:* what survives, if anything, is in small illiquid names.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; blocked on surprises and a universe (not asked in this pass), and not a priority.

## Influence ranking

Unrated.

## Failure modes

1. **Decay:** the effect has weakened as markets absorbed it.
2. **Execution cost** right after the announcement.

## Related and equivalent algorithms

* [Standardized Unexpected Earnings](standardized-unexpected-earnings-sue.md) (RK207): the ranking
  form.
* [Price + Earnings Momentum](price-earnings-momentum.md) (RK29) and
  [Estimate Revision Momentum](earnings-estimate-revision-momentum.md) (RK40).
* V6 (earnings-day lot boost on the grid).

## Open questions

* Does an overnight-only drift exist in Nasdaq-100 names?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Martineau, C. (2022). "Rest in Peace Post-Earnings Announcement Drift." *Critical Finance Review*
  11(3–4), 613–646. Abstract.
* Bernard, V. L., Thomas, J. K. (1989). "Post-Earnings-Announcement Drift: Delayed Price Response or
  Risk Premium?" *Journal of Accounting Research* 27. Not re-checked.
* UCLA Anderson Review, "Is Post-Earnings Announcement Drift a Thing Again?" Summary.
* Fink, J. (2021). "A review of the post-earnings-announcement drift." *Journal of Behavioral and
  Experimental Finance* 29, 100446 (the CSV's reference). Abstract.
