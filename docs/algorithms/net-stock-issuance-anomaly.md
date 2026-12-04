---
name: net-stock-issuance-anomaly
title: Net Stock Issuance Anomaly
description: >-
  Tilt toward firms that shrink their split-adjusted share count and away from heavy
  issuers; issuance predicts returns more significantly than size, value or momentum after
  1970, in the US and 41 other countries. Reach for it as a long-only stock allocator in a
  separate book. Corporate-action cleaning is most of the work, the effect was weak before
  1970, and it overlaps shareholder yield and asset growth. Needs share-count histories and
  a stock universe, neither held here.
kind: algorithm
id: RK35
rank: 35
family: Equity factor / issuance
roles: [allocator]
inputs: [stock_universe, fundamentals, corporate_actions, multi_asset_closes]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:net_issuance]
code: [research.strategies.allocator_library:net_issuance, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:net_issuance]
related: [RK27, RK51, RK15, RK209]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Net Stock Issuance Anomaly

**Ledger ID RK35** · rank 35 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Firms that issue shares go on to underperform, and firms that shrink their share count
outperform. Measure each firm's change in split-adjusted shares over a year or more and tilt
toward low or negative issuers. After 1970 this predicts returns more significantly than size,
value or momentum individually (Pontiff & Woodgate 2008), and it holds in 41 countries. It needs
share-count histories, corporate-action adjustments and a stock universe; the repository has
splits and dividends for its warehouse funds but no share counts or universe. It is built as the
long-only `net_issuance` allocator (lowest 20% by log share change, backtest only), unmeasured.
Verdict: candidate, as a separate book; the caveat is data cleaning (stock-paid acquisitions,
spin-offs, ADRs) and its pre-1970 absence.

## The rule

### As published (Pontiff & Woodgate 2008)

```
NSI = log(split-adjusted shares_t / split-adjusted shares_{t-12 months})        # or a multi-year window
annually or monthly: rank; long the lowest-issuance group (diversified, long-only)
test incremental value against shareholder yield (RK27) and value (RK48)
```

Here: `allocator_library.net_issuance(closes, fundamentals, q=0.2)` ranks the log change in
shares outstanding from values published on or before the decision date.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Composite issuance | equity issued minus repurchased over five years, in market value | Daniel & Titman 2006 (not re-checked) |
| Net payout yield | adds dividends | RK27 |
| Asset growth | investment rather than financing | RK51 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Stock universe | `stock_universe` | the cross-section (required) | members as of each date | missing | ask the user (roadmap §5) |
| Shares outstanding | `fundamentals` | NSI (required) | filing date | file only | `--data fundamentals=FILE` (ask the user) |
| Splits | `corporate_actions` | split adjustment | ex-date | present for warehouse funds only | — |
| Daily closes | `multi_asset_closes` | holding returns | after the close | present for ETFs only | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) in a stock book.
* **Return / drawdown:** a tilt toward buyback-heavy firms.
* **With the grid:** none; a separate book.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only stock basket | `python -m tools.portfolio_book --allocator net_issuance --data fundamentals=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | yes | published (US post-1970; 41 countries) | in scope; data missing |

## Evidence

### For

* **Pontiff & Woodgate (2008)**, *Journal of Finance* 63(2): post-1970, issuance predicts returns
  more significantly than size, book-to-market or momentum; pre-1970 mostly insignificant.
  (Abstract.)
* **McLean, Pontiff & Watanabe (2009)**, *JFE* 94(1): the effect holds in 41 non-US countries.
  (Abstract.)
* **Fama & French (2008)**, "Dissecting Anomalies": net-issue returns pervasive across size groups.
  (Cited in search results; not opened.)

### Against, and what it means here

* Messy corporate actions (the CSV's caveat).
* Pre-1970 absence suggests period specificity.
* Overlaps buyback/shareholder yield and asset growth.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; blocked on `stock_universe` and share counts (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Unadjusted corporate actions** creating false issuance.
2. **Period dependence.**

## Related and equivalent algorithms

* [Shareholder Yield Factor](shareholder-yield-factor.md) (RK27): includes the issuance term.
* [Asset Growth Anomaly](asset-growth-anomaly.md) (RK51) and
  [Conservative Investment](conservative-investment-factor.md) (RK15): related balance-sheet growth.
* [Corporate Buyback Announcement Drift](corporate-buyback-announcement-drift.md) (RK209): the event.

## Open questions

* How much does it add beyond shareholder yield?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Pontiff, J., Woodgate, A. (2008). "Share Issuance and Cross-sectional Returns." *Journal of
  Finance* 63(2), 921–945. Abstract.
* McLean, R. D., Pontiff, J., Watanabe, A. (2009). "Share Issuance and Cross-sectional Returns:
  International Evidence." *Journal of Financial Economics* 94(1), 1–17. Abstract.
* Fama, E. F., French, K. R. (2008). "Dissecting Anomalies." *Journal of Finance* 63(4) (the
  CSV's reference). Not opened.
