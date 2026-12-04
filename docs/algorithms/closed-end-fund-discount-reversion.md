---
name: closed-end-fund-discount-reversion
title: Closed-End Fund Discount Reversion
description: >-
  Buy closed-end funds trading at unusually wide discounts to NAV and hold for the narrowing;
  a 20% discount predicted a 12-month return about 6 points higher. Reach for it as a
  long-only income book of listed funds, separate from the grid. Discounts can persist or
  widen for years, NAVs of illiquid holdings are stale, and fees, leverage and thin trading
  erode the return. Needs daily NAV histories, which the repository does not hold.
kind: algorithm
id: RK82
rank: 82
family: Relative value / closed-end funds
roles: [allocator]
inputs: [fund_nav, multi_asset_closes, dividends]
timeframe: monthly
asset_classes: [individual_stocks, bond_etfs]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:cef_discount]
code: [research.strategies.allocator_library:cef_discount, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.stat_arb:cef_discount, research.catalog.stat_arb:cef_positions]
related: [RK39, RK147]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Closed-End Fund Discount Reversion

**Ledger ID RK82** · rank 82 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Closed-end funds trade on exchanges at prices that can sit well below (or above) the value of their
holdings, and the discount mean-reverts. Buy funds at unusually wide discounts and hold for the
narrowing. Unlike most arbitrage entries, the basic form is long-only in listed securities. Pontiff
(1995) found a fund at a 20% discount had a 12-month expected return about 6 points higher than an
undiscounted fund, driven by the discount narrowing. It needs daily NAVs, prices and distributions for a
CEF universe; none is in the repository. It is built as the `cef_discount` allocator (`--data
navs=FILE`, backtest only), unmeasured. Verdict: candidate, as a separate income book; the caveat is
persistence: discounts can stay wide for years.

## The rule

### As practised (after Pontiff 1995)

```
discount = price / NAV - 1; z = (discount - its own 1-3 year mean) / std
buy when the discount is wide in absolute terms and relative to its history (z < -2); sell as it narrows (z > 0)
screens: liquidity, leverage, expense ratio, distribution source (avoid return-of-capital payers), catalysts
```

Here: `allocator_library.cef_discount` from a `date, ticker, nav` table (`stat_arb.cef_discount`,
`cef_positions`).

### Variants

| Variant | What changes | Source |
|---|---|---|
| Catalyst-driven | tender offers, activists | practitioner |
| Hedged | short the holdings' asset class | out of scope |
| History-aware | premium history adds information | Patro, Piccotti & Wu 2017 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily NAVs | `fund_nav` | the discount (required) | NAV published after the close; act next session | file only | `--data navs=FILE` (ask the user; sponsors or a vendor) |
| CEF prices | `multi_asset_closes` | the discount, returns | after the close | missing for CEFs | Yahoo registry (ask first) |
| Distributions | `dividends` | total return | ex-date | file only | ask the user |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) in a CEF book; none on the grid.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| CEF discount book | `python -m tools.portfolio_book --allocator cef_discount --data navs=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `individual_stocks` (listed CEFs) | yes | published (Pontiff 1995) | in scope; data missing |
| `bond_etfs` | partly (bond CEFs are the bulk) | mechanism | in scope |

## Evidence

### For

* **Pontiff (1995)**, *JFE* 37: confirms Thompson (1978): premia predict returns negatively; a 20%
  discount implies about 6% higher 12-month returns, from mean reversion of the premium. (Abstract.)
* **Lee, Shleifer & Thaler (1991)**: discounts move with small-investor sentiment. (Standard reference.)
* **Pontiff (1996)**, *QJE* 111(4): discounts are wider where arbitrage is costlier. (Listing.)
* **Patro, Piccotti & Wu (2017)**: premium history adds information. (Summary.)

### Against, and what it means here

* Discounts persist or widen; stale NAVs; leverage, fees and return-of-capital distributions; thin
  trading and wide spreads (the CSV's caveat).

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; blocked on `fund_nav` (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Persistent discounts.**
2. **Return-of-capital distributions** disguised as yield.

## Related and equivalent algorithms

* [Merger Arbitrage](merger-arbitrage.md) (RK39): another convergence-to-value trade.
* [Moving-Average Z-Score Reversion](moving-average-z-score-reversion.md) (RK147): the same z-score
  logic on price.

## Open questions

* Which NAV source would the owner accept?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Pontiff, J. (1995). "Closed-end fund premia and returns." *Journal of Financial Economics* 37,
  341–370. Abstract.
* Thompson, R. (1978). "The information content of discounts and premiums on closed-end fund shares."
  *Journal of Financial Economics*. Via Pontiff.
* Lee, C. M. C., Shleifer, A., Thaler, R. H. (1991). "Investor Sentiment and the Closed-End Fund
  Puzzle." *Journal of Finance* 46(1). Not re-checked.
* Pontiff, J. (1996). "Costly arbitrage: evidence from closed-end funds." *Quarterly Journal of
  Economics* 111(4), 1135–1151. Listing.
