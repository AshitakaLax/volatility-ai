---
name: merger-arbitrage
title: Merger Arbitrage
description: >-
  After a takeover is announced, buy the target below the offer price (and in a stock deal
  short the acquirer) and collect the spread when the deal closes. Reach for its cash-deal,
  long-only form only as a separate event book: its payoff resembles writing index puts, with
  losses clustering in sharp market declines, when this project's grid is already
  accumulating. Needs a deal table (announce, close, offer, fallback), which the repository
  does not hold.
kind: algorithm
id: RK39
rank: 39
family: Event-driven / risk arbitrage
roles: [allocator, relative_value]
inputs: [deals, multi_asset_closes]
timeframe: event
asset_classes: [individual_stocks]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:merger_arbitrage]
code: [research.strategies.allocator_library:merger_arbitrage, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.stat_arb:merger_arb_return, research.catalog.stat_arb:merger_implied_probability]
related: [RK47, RK209, RK82]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Merger Arbitrage

**Ledger ID RK39** · rank 39 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

After a takeover is announced, the target trades below the offer price because the deal might
fail. Buy the target (and, in a stock deal, short the acquirer at the exchange ratio) and collect
the spread when the deal closes. Over 4,750 US deals from 1963 to 1998 this earned about 4% a year
in excess returns after costs (Mitchell & Pulvino 2001). It needs a deal table and the targets'
prices; neither is in the repository. The cash-deal, long-only form is built as the
`merger_arbitrage` allocator (backtest only, `--data deals=FILE`), unmeasured. Verdict: reference
only; the caveat is the payoff shape: like writing index puts, with breaks clustering in sharp
declines, the same moments this book's grid accumulates lots.

## The rule

### As published (Mitchell & Pulvino 2001)

```
cash deal: buy target at P < offer; spread = offer / P - 1; annualise over the expected time to close
stock deal: buy target, short ratio x acquirer shares
skip or size down: regulatory, financing or shareholder risk; exit on completion or break
```

Here: `allocator_library.merger_arbitrage` holds announced cash-deal targets between announcement
and close from a `deals` table (announce, close, ticker, offer, fallback), dated by announcement;
`stat_arb.merger_implied_probability` backs out the market's completion probability.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Spread-weighted | weight by annualised spread | practitioner |
| Probability-filtered | skip deals whose implied completion probability is low | `merger_implied_probability` |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Deal terms and dates | `deals` | the book (required) | announcement date; close or break known only when it happens | file only | `--data deals=FILE` (ask the user) |
| Target and acquirer closes | `multi_asset_closes` | spreads and returns | after the close | missing for deal targets | Yahoo registry per ticker (ask first) |

## How it influences the outcome

* **Channel:** cross-asset weights across live deals (`allocator`); the stock-deal hedge is
  `relative_value`.
* **Return / drawdown:** steady small gains with rare large losses on breaks, correlated in crises.
* **With the grid:** none directly; as a second book its losses coincide with the grid's worst
  periods, so it diversifies little.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Cash-deal target book | `python -m tools.portfolio_book --allocator merger_arbitrage --data deals=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |
| Stock-deal hedge | — | excluded: short leg | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `individual_stocks` | yes | published (US 1963–1998) | in scope; deal data missing |

## Evidence

### For

* **Mitchell & Pulvino (2001)**, *Journal of Finance* 56(6): 4,750 mergers 1963–1998; returns
  correlated with the market only in sharp declines, like uncovered index puts; about 4% a year
  excess after a contingent-claims adjustment and costs. (Abstract.)

### Against, and what it means here

* Breaks lose many times the spread; correlated breaks in crises.
* *For this project:* the put-like payoff stacks on top of the grid's own crash exposure.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; blocked on `deals` (not asked in this pass). The isolated screen does not fit an
event book well; a study would need a survivorship-free deal history.

## Influence ranking

Unrated.

## Failure modes

1. **Crisis breaks** (2008) arriving together.
2. **Look-ahead** if deals are filtered by their known outcome.

## Related and equivalent algorithms

* [Public Activist Filing Event Strategy](public-activist-filing-event-strategy.md) (RK47) and
  [Corporate Buyback Announcement Drift](corporate-buyback-announcement-drift.md) (RK209): other
  event books.
* [Closed-End Fund Discount Reversion](closed-end-fund-discount-reversion.md) (RK82): another
  spread-to-value convergence trade.

## Open questions

* None until a deal source exists.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Mitchell, M., Pulvino, T. (2001). "Characteristics of Risk and Return in Risk Arbitrage."
  *Journal of Finance* 56(6), 2135–2175. Abstract.
