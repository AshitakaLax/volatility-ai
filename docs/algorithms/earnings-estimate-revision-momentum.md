---
name: earnings-estimate-revision-momentum
title: Earnings Estimate Revision Momentum
description: >-
  Rank companies by the direction and size of recent revisions to analysts' earnings
  estimates and hold the improvers; analysts update slowly, so revisions trend and prices
  follow. Reach for it as a long-only stock-selection allocator in a separate book. Needs
  point-in-time estimate histories (licensed, often revised after the fact) and a stock
  universe, neither held here; overlaps price and earnings momentum.
kind: algorithm
id: RK40
rank: 40
family: Equity factor / earnings momentum
roles: [allocator]
inputs: [stock_universe, earnings_surprises, multi_asset_closes]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:estimate_revisions]
code: [research.strategies.allocator_library:estimate_revisions, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:revision_score]
related: [RK29, RK45, RK207, RK6]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Earnings Estimate Revision Momentum

**Ledger ID RK40** · rank 40 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Rank companies by the direction and size of recent revisions to analysts' earnings estimates and
hold the improvers. Analysts update slowly, especially after bad news, so revisions trend and
prices follow; in Chan, Jegadeesh & Lakonishok (1996) forecast revisions, SUE and announcement
returns each predicted drifts that price momentum did not explain. It needs point-in-time
consensus histories and a stock universe; neither is in the repository, and estimate data is
licensed. It is built as the long-only `estimate_revisions` allocator (top 20% by the change in
consensus EPS over price, backtest only), unmeasured. Verdict: candidate, as a separate book; the
caveat is lookahead in revised analyst datasets.

## The rule

### As published (Chan, Jegadeesh & Lakonishok 1996; practitioner form)

```
revision_i = (consensus FY1 EPS now - 3 months ago) / price (or the up-minus-down count of revisions)
rank monthly; hold the top decile (long-only); skip around announcements if desired
```

Here: `allocator_library.estimate_revisions` ranks the change in the consensus EPS field over the
lookback, scaled by price (`factors.revision_score`), from values published on or before the
decision date.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Revision breadth | count of up minus down revisions | practitioner |
| SUE | realised surprise instead of estimate changes | RK207 |
| Combined with price momentum | double sort | RK29 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Stock universe | `stock_universe` | the cross-section (required) | members as of each date | missing | ask the user (roadmap §5) |
| Consensus estimate history | `earnings_surprises` | revisions (required) | snapshot date, never revised | file only | `--data fundamentals=FILE` (ask the user; licensed) |
| Daily closes | `multi_asset_closes` | price scaling, returns | after the close | present for ETFs only | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) in a stock book.
* **Return / drawdown:** an earnings-momentum tilt; correlated with price momentum.
* **With the grid:** none; a separate book.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only stock basket | `python -m tools.portfolio_book --allocator estimate_revisions --data fundamentals=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | yes | published (US 1977–1993) | in scope; data missing |

## Evidence

### For

* **Chan, Jegadeesh & Lakonishok (1996)**, *Journal of Finance* 51(5): past returns and earnings
  surprises (including forecast revisions) each predict drifts after controlling for the other;
  analysts respond sluggishly, especially for past losers. (Abstract.)

### Against, and what it means here

* Analyst datasets are licensed and revised after the fact; without point-in-time snapshots a
  backtest has lookahead (the CSV's caveat).
* Overlaps with price and earnings momentum.
* The CSV's reference, **Fink (2021)**, is a survey of post-earnings-announcement drift
  (explanations: risk, frictions, behaviour; none suffices alone), about surprises rather than
  revisions. (Abstract.)

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; blocked on `stock_universe` and estimate histories (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Look-ahead** from revised consensus histories.
2. **Crowding** with price momentum.

## Related and equivalent algorithms

* [Price + Earnings Momentum](price-earnings-momentum.md) (RK29): this as one leg.
* [Standardized Unexpected Earnings](standardized-unexpected-earnings-sue.md) (RK207) and
  [Post-Earnings Announcement Drift](post-earnings-announcement-drift-pead.md) (RK45): the
  surprise-based relatives.

## Open questions

* Which licensed point-in-time estimate source, if any, would the owner accept?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Chan, L. K. C., Jegadeesh, N., Lakonishok, J. (1996). "Momentum Strategies." *Journal of
  Finance* 51(5), 1681–1713. Abstract.
* Fink, J. (2021). "A review of the post-earnings-announcement drift." *Journal of Behavioral and
  Experimental Finance* 29, 100446. <https://doi.org/10.1016/j.jbef.2020.100446> (the CSV's
  reference). Abstract and publisher listing.
