---
name: public-activist-filing-event-strategy
title: Public Activist-Filing Event Strategy
description: >-
  Watch SEC EDGAR for new Schedule 13D filings (an investor crossing 5% with intent to
  influence), parse filer, stake and demands, and buy liquid targets that have not already
  repriced. Reach for it as a long-only stock event book; activism announcements carried
  about 7% abnormal return without reversal, but much of it happens at or before disclosure,
  so the post-filing return is unmeasured. Needs a filings table with acceptance time stamps
  and the targets' prices; EDGAR is free but no poller exists.
kind: algorithm
id: RK47
rank: 47
family: Event-driven / filings
roles: [allocator, signal]
inputs: [filings_events, multi_asset_closes]
timeframe: event
asset_classes: [individual_stocks]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:activist_13d]
code: [research.strategies.allocator_library:activist_13d, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:activist_score, research.catalog.factors:market_model_car, research.catalog.factors:event_drift_trades]
related: [RK39, RK209, RK45]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Public Activist-Filing Event Strategy

**Ledger ID RK47** · rank 47 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Watch SEC EDGAR for Schedule 13D filings, which an investor must file after crossing 5% ownership
with intent to influence the company. Parse the filer, stake and stated demands, and buy targets
that remain liquid and have not already repriced. Hedge-fund activism announcements carried about a
7% abnormal return that did not reverse over the next year (Brav et al. 2008), but much of that move
happens at or before disclosure, so the return available after the filing is smaller and
unmeasured. It needs a filings table with acceptance time stamps and the targets' prices; EDGAR is
free (the repository already pulls EDGAR earnings releases), but no 13D poller exists. Built as the
long-only `activist_13d` allocator (`--data events=FILE`, backtest only), unmeasured. Verdict:
reference only, a separate event book with no link to the TQQQ grid.

## The rule

### As practised (from Brav et al. 2008's setting)

```
on each new SC 13D (not 13D/A unless the purpose changes): parse filer, target, stake, Item 4 purpose
filter: known activist, liquid target, post-filing reaction not already large (e.g. < +5% from the prior close)
buy at the next open after the filing time stamp; hold 6-12 months or until the campaign resolves
```

Here: `allocator_library.activist_13d` holds targets from an `events` table (date, ticker, value
[, text]) for a holding window; `factors.activist_score` and `market_model_car` support scoring and
event-study measurement.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Activist-quality filter | only filers with a track record | practitioner |
| 13G to 13D switch | passive holder turning active | practitioner |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| 13D filings | `filings_events` | the events (required) | EDGAR acceptance time stamp; trade after it | file only | EDGAR full-text search (ask the user; a poller would be new code) |
| Target closes | `multi_asset_closes` | returns, the reaction filter | after the close | missing for targets | Yahoo registry per ticker (ask first) |

## How it influences the outcome

* **Channel:** event-timed weights (`allocator`) in a stock book.
* **With the grid:** none.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only event basket | `python -m tools.portfolio_book --allocator activist_13d --data events=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `individual_stocks` | yes at announcement; unknown after filing | published (US 2001–2006) | in scope |

## Evidence

### For

* **Brav, Jiang, Partnoy & Thomas (2008)**, *FAJ* 64(6) (the CSV's reference): 2001–2006,
  hand-collected; about 7% abnormal return around the announcement, no reversal over a year;
  activists succeed fully or partly in two-thirds of cases; median holding about a year. (Abstract.)
* The SEC shortened the initial 13D deadline from 10 calendar days to 5 business days (rules adopted
  in 2023). (Recalled; effective dates not verified.)

### Against, and what it means here

* Announcement returns are not post-filing returns; separate filing time from trade date; gaps and
  spreads (the CSV's caveat).
* Lumpy event flow; thin small-cap targets.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; blocked on `filings_events` (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Already priced in** by the time of filing.
2. **Campaign failure** leaves a thin small-cap position.

## Related and equivalent algorithms

* [Merger Arbitrage](merger-arbitrage.md) (RK39), [Buyback Announcement Drift](corporate-buyback-announcement-drift.md)
  (RK209), [PEAD](post-earnings-announcement-drift-pead.md) (RK45): other event books.

## Open questions

* How much of the 7% remains after the acceptance time stamp under the 5-day rule?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Brav, A., Jiang, W., Partnoy, F., Thomas, R. S. (2008). "The Returns to Hedge Fund Activism."
  *Financial Analysts Journal* 64(6), 45–61. <https://doi.org/10.2469/faj.v64.n6.7>. Abstract.
* ECGI working paper, "Value creation in shareholder activism" (the CSV's second reference). Not
  opened.
* SEC EDGAR full-text search (the CSV's third reference).
