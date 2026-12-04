---
name: standardized-unexpected-earnings-sue
title: Standardized Unexpected Earnings (SUE)
description: >-
  Score each earnings report by its surprise (EPS minus the same quarter a year ago, or minus
  consensus) over the dispersion of past surprises, buy the top decile after the announcement
  and hold about a quarter. The measurement behind post-earnings drift: strong for decades,
  largely gone in large stocks since 2006. Reach for it as a long-only stock allocator in a
  separate book; needs point-in-time EPS with announcement times and a stock universe, neither
  held here.
kind: algorithm
id: RK207
rank: 207
family: Event-driven / earnings
roles: [allocator, signal]
inputs: [earnings_surprises, stock_universe, event_calendar, multi_asset_closes]
timeframe: event
asset_classes: [stock_universe, individual_stocks]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:standardized_unexpected_earnings]
code: [research.strategies.allocator_library:standardized_unexpected_earnings, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:sue]
related: [RK45, RK29, RK40, V6]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Standardized Unexpected Earnings (SUE)

**Ledger ID RK207** · rank 207 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Standardised unexpected earnings: this quarter's EPS minus a forecast (the same quarter a year ago, or the
consensus), divided by the standard deviation of past surprises. Buy the highest-SUE stocks after they
report and hold for about a quarter. SUE is the classic measurement behind post-earnings drift (RK45) and
shares its record: strong for decades, much weaker in large stocks since the mid-2000s (Martineau 2022).
It needs point-in-time EPS with announcement times and a stock universe; the repository holds release dates
for megacaps only. It is built as the `standardized_unexpected_earnings` allocator (backtest only),
unmeasured. Verdict: reference only; for the megacaps driving the Nasdaq-100 the drift appears gone.

## The rule

### As published (Foster, Olsen & Shevlin 1984)

```text
SUE = (EPS_q - EPS_(q-4)) / std(last 8 surprises)          # seasonal random walk; or (EPS - consensus) / price
long the top decile at the next open after the announcement; hold ~60 trading days
```

Here: `allocator_library.standardized_unexpected_earnings` via `factors.sue` (window 8).

### Variants

| Variant | What changes | Source |
|---|---|---|
| Event-timed drift | hold from each announcement | RK45 |
| With price momentum | double sort | RK29 |
| Revisions | analyst estimate changes | RK40 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| EPS history | `earnings_surprises` | SUE (required) | announcement time | file only (release dates only) | `--data fundamentals=FILE` (ask the user) |
| Stock universe | `stock_universe` | the cross-section | members as of each date | missing | ask the user |
| Earnings dates | `event_calendar` | timing | known in advance | present for megacaps | — |
| Daily closes | `multi_asset_closes` | returns | after the close | present for ETFs only | — |

## How it influences the outcome

* **Channel:** event-timed weights (`allocator`); none on the grid (V6 sizes on reaction volatility, not
  surprise).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| SUE stock basket | `python -m tools.portfolio_book --allocator standardized_unexpected_earnings --data fundamentals=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | historically; decayed in large caps | published (Foster et al. 1984; Martineau 2022) | in scope; data missing |

## Evidence

### For

* **Foster, Olsen & Shevlin (1984)**, *Accounting Review* 59(4): returns drift in the direction of SUE. (Not
  re-checked.)
* **Bernard & Thomas (1989)**: a delayed response, not a risk premium. (See RK45.)

### Against, and what it means here

* **Martineau (2022)**: no drift in large stocks since 2006. (Abstract.)
* **Fink (2021)**: survey of the drift literature. (Abstract.)
* Point-in-time estimates and announcement times are essential; consensus data is licensed.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; blocked on data (not asked in this pass) and not a priority.

## Influence ranking

Unrated.

## Failure modes

1. **Decay** in liquid names.
2. **Look-ahead** in announcement timing.

## Related and equivalent algorithms

* [PEAD](post-earnings-announcement-drift-pead.md) (RK45): equivalent, event-timed.
* [Price + Earnings Momentum](price-earnings-momentum.md) (RK29), [Estimate Revisions](earnings-estimate-revision-momentum.md)
  (RK40).
* V6.

## Open questions

* None for this project.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Foster, G., Olsen, C., Shevlin, T. (1984). "Earnings Releases, Anomalies, and the Behavior of Security
  Returns." *The Accounting Review* 59(4). Not re-checked.
* Martineau, C. (2022). "Rest in Peace Post-Earnings Announcement Drift." *Critical Finance Review* 11(3–4),
  613–646. Abstract.
* Fink, J. (2021). "A review of the post-earnings-announcement drift." *Journal of Behavioral and
  Experimental Finance* 29, 100446. Abstract.
