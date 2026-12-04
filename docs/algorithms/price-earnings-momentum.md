---
name: price-earnings-momentum
title: Price + Earnings Momentum
description: >-
  Buy stocks strong on both price momentum (12-1 return) and earnings momentum (a
  standardised surprise or upward revisions); each predicts returns after controlling for
  the other, with little reversal. Reach for it as a long-only stock-selection allocator in a
  separate book. Needs point-in-time earnings and estimate data and a stock universe,
  neither held here; crowding and momentum crashes apply.
kind: algorithm
id: RK29
rank: 29
family: Trend / momentum (earnings)
roles: [allocator]
inputs: [stock_universe, earnings_surprises, multi_asset_closes]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:price_earnings_momentum]
code: [research.strategies.allocator_library:price_earnings_momentum, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:price_earnings_momentum, research.catalog.factors:sue]
related: [RK6, RK40, RK45, RK207]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Price + Earnings Momentum

**Ledger ID RK29** · rank 29 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Combine price momentum with earnings momentum (a standardised earnings surprise, or upward
analyst revisions) and buy stocks strong on both. Chan, Jegadeesh & Lakonishok (1996) found each
predicts returns after controlling for the other, with little reversal, and that analysts'
forecasts adjust slowly. It needs point-in-time EPS histories and a stock universe; the
repository has release dates for the TQQQ basket's top holdings (EDGAR) but not surprises,
estimates or a universe. It is built as the long-only `price_earnings_momentum` allocator
(intersection of the top thirds, backtest only), unmeasured. Verdict: candidate, as a separate
book; the caveat is data timing: earnings must be dated by announcement, not period end.

## The rule

### As published (Chan, Jegadeesh & Lakonishok 1996)

```
monthly, for each stock:
    price momentum    = return over t-12..t-2 (RK6)
    earnings momentum = SUE (latest earnings surprise / its volatility, RK207)
                        or the 6-month change in consensus forecasts / price (RK40)
rank on each, combine (average rank or double sort), long the top group
```

Here: `allocator_library.price_earnings_momentum(closes, fundamentals, q=1/3)` holds the
intersection of the top third by 12-1 momentum and the top third by SUE (`factors.sue`).

### Variants

| Variant | What changes | Source |
|---|---|---|
| SUE only | the earnings leg alone | RK207 |
| Revisions only | consensus changes | RK40 |
| Event form | drift after the announcement | PEAD, RK45 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Stock universe | `stock_universe` | the cross-section (required) | members as of each date | missing | ask the user (roadmap §5) |
| EPS history and surprises | `earnings_surprises` | SUE (required) | announcement date | file only (release dates only: `earnings_releases_edgar.csv`) | `--data fundamentals=FILE` (ask the user) |
| Daily closes | `multi_asset_closes` | price momentum | after the close | present for ETFs only | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) in a stock book.
* **Return / drawdown:** a momentum tilt concentrated where news and price agree; crashes with
  momentum in rebounds.
* **With the grid:** none. (The earnings calendar only sizes grid lots around megacap reports, V6.)

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only stock basket | `python -m tools.portfolio_book --allocator price_earnings_momentum --data fundamentals=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |
| Long/short | — | excluded | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | yes | published (NYSE, AMEX, Nasdaq 1977–1993) | in scope; data missing |

## Evidence

### For

* **Chan, Jegadeesh & Lakonishok (1996)**: past return and past earnings surprise each predict
  large drifts after controlling for the other; little reversal for stocks high on both; market,
  size and book-to-market do not explain them; analysts respond sluggishly, especially for the
  worst past performers. (Abstract and CFA Digest summary.)

### Against, and what it means here

* **Data timing:** earnings and estimates must be point-in-time; restatements flatter backtests.
* **Crowding and valuation risk** (the CSV's caveat).
* Momentum's crash exposure in rebounds.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; blocked on `stock_universe` and `earnings_surprises` (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Look-ahead** in earnings dated by fiscal period.
2. **Momentum crashes** in panic rebounds.
3. **Crowded, expensive winners** falling together.

## Related and equivalent algorithms

* [12-1 Momentum](12-1-momentum-skip-month.md) (RK6): the price leg.
* [Standardized Unexpected Earnings](standardized-unexpected-earnings-sue.md) (RK207) and
  [Earnings Estimate Revision Momentum](earnings-estimate-revision-momentum.md) (RK40): the
  earnings leg.
* [Post-Earnings Announcement Drift](post-earnings-announcement-drift-pead.md) (RK45): the event
  form.

## Open questions

* Which earnings-surprise source with announcement dates would the owner accept?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Chan, L. K. C., Jegadeesh, N., Lakonishok, J. (1996). "Momentum Strategies." *Journal of
  Finance* 51(5), 1681–1713. Abstract and CFA Digest summary.
