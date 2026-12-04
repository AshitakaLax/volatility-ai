---
name: corporate-buyback-announcement-drift
title: Corporate Buyback Announcement Drift
description: >-
  Buy after a company announces an open-market repurchase programme and hold one to four
  years; 1980–1990 announcements earned 12.1% four-year abnormal returns, 45.3% for value
  stocks. Reach for it as a long-only stock event book separate from the grid. Whether it
  survives is disputed (much smaller after 2001), an authorisation is not a purchase, and
  long-horizon abnormal returns depend on the benchmark. Needs a filings table, which the
  repository does not hold.
kind: algorithm
id: RK209
rank: 209
family: Event-driven / corporate actions
roles: [allocator, signal]
inputs: [filings_events, multi_asset_closes, fundamentals]
timeframe: event
asset_classes: [individual_stocks, stock_universe]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:buyback_drift]
code: [research.strategies.allocator_library:buyback_drift, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:event_drift_trades, research.catalog.factors:market_model_car]
related: [RK27, RK35, RK47, RK39]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Corporate Buyback Announcement Drift

**Ledger ID RK209** · rank 209 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Buy after a company announces an open-market repurchase programme. Ikenberry, Lakonishok & Vermaelen (1995)
found a 12.1% four-year abnormal return after 1980–1990 announcements, 45.3% for value stocks and nothing for
glamour stocks. Later work disagrees on survival: Peyer & Vermaelen (2009) reject its disappearance; Lee,
Park & Pearson (2019) find much smaller returns after 2001; Bargeron, Bonaime & Thomas (2017) find the
returns come at later authorisations and completions. It needs a filings table (announcement dates) and the
targets' prices, neither held. It is built as the `buyback_drift` allocator (`--data events=FILE`, backtest
only), unmeasured. Verdict: reference only, a separate book; an authorisation is not a purchase.

## The rule

```text
event: open-market repurchase authorisation (8-K / press release)
long at the next open; screen for value (high book-to-market) and liquidity; hold 1-4 years
```

Here: `allocator_library.buyback_drift` holds announced firms for the holding window
(`factors.event_drift_trades`); `market_model_car` measures abnormal returns.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Value-screened | high B/M only | Ikenberry et al. 1995 |
| Shareholder yield | completed buybacks in a yield | RK27 |
| Net issuance | the share-count change | RK35 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Buyback announcements | `filings_events` | the events (required) | filing time stamp; act next open | file only | `--data events=FILE`; SEC EDGAR (ask the user) |
| Target closes | `multi_asset_closes` | returns | after the close | missing for targets | Yahoo registry (ask first) |
| Book-to-market | `fundamentals` | the value screen (optional) | publication date | file only | ask the user |

## How it influences the outcome

* **Channel:** event-timed weights (`allocator`); none on the grid.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Buyback event book | `python -m tools.portfolio_book --allocator buyback_drift --data events=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `individual_stocks`, `stock_universe` | historically; disputed since 2001 | published (Ikenberry et al. 1995; Lee et al. 2019) | in scope; data missing |

## Evidence

### For

* **Ikenberry, Lakonishok & Vermaelen (1995)**, *JFE* 39: 12.1% four-year abnormal return, 45.3% for value
  stocks. (Abstract.)
* **Peyer & Vermaelen (2009)**, *RFS* 22(4): reject disappearance. (Abstract.)

### Against, and what it means here

* **Lee, Park & Pearson (2019)**: much smaller after 2001. (Working paper.)
* **Bargeron, Bonaime & Thomas (2017)**, *JFQA* 52(2): returns between authorisation and completion are
  indistinguishable from zero. (Abstract.)
* Authorisation is not purchase; benchmark-dependent long-run returns.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; blocked on `filings_events` (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Unexecuted programmes.**
2. **Decay** after 2001.

## Related and equivalent algorithms

* [Shareholder Yield](shareholder-yield-factor.md) (RK27), [Net Issuance](net-stock-issuance-anomaly.md)
  (RK35): the capital-return factors.
* [Activist Filings](public-activist-filing-event-strategy.md) (RK47), [Merger Arbitrage](merger-arbitrage.md)
  (RK39): other event books.

## Open questions

* None until a filings source exists.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Ikenberry, D., Lakonishok, J., Vermaelen, T. (1995). "Market Underreaction to Open Market Share
  Repurchases." *Journal of Financial Economics* 39. Abstract.
* Peyer, U., Vermaelen, T. (2009). "The Nature and Persistence of Buyback Anomalies." *Review of Financial
  Studies* 22(4). Abstract.
* Lee, I., Park, Y. J., Pearson, N. D. (2019). "Repurchases Have Changed." Working paper. Abstract.
* Bargeron, L., Bonaime, A., Thomas, S. (2017). "The Timing and Source of Long-Run Returns Following
  Repurchases." *JFQA* 52(2). Abstract.
