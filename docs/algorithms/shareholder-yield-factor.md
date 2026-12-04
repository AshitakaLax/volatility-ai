---
name: shareholder-yield-factor
title: Shareholder Yield Factor
description: >-
  Rank firms by everything returned to shareholders (dividends plus buybacks net of
  issuance, sometimes plus debt paydown) over market value and hold the highest. Reach for
  it as a long-only stock-selection allocator in a separate book; payout yield predicts
  returns where dividend yield alone does not. Buybacks must be measured net of issuance and
  dilution, a high yield can be a falling price, and it needs point-in-time cash-flow data
  and a stock universe, neither held here.
kind: algorithm
id: RK27
rank: 27
family: Equity factor / payout
roles: [allocator]
inputs: [stock_universe, fundamentals, multi_asset_closes]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:shareholder_yield]
code: [research.strategies.allocator_library:shareholder_yield, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:shareholder_yield]
related: [RK52, RK35, RK209, RK48]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Shareholder Yield Factor

**Ledger ID RK27** · rank 27 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Rank firms by everything they return to shareholders (dividends plus net buybacks, and in some
versions debt paydown) relative to market value, and buy the highest. Boudoukh et al. (2007)
found that once buybacks are counted and issuance netted out, payout yield predicts returns
far better than dividend yield, over time and across stocks. It needs point-in-time cash-flow
statements and a stock universe, neither in the repository; it is built as the long-only
`shareholder_yield` allocator (top 20%, backtest only), unmeasured. Verdict: candidate, as a
separate book; the caveat is measurement: announced programmes are not completed repurchases,
and option dilution must be netted.

## The rule

### As published (Boudoukh, Michaely, Richardson & Roberts 2007; practitioner form)

```
net payout yield = (dividends + repurchases - equity issuance) / market cap      # trailing 12 months
shareholder yield (practitioner form) adds net debt paydown / market cap
annual or quarterly: long the top quintile (with liquidity and quality screens)
```

Here: `allocator_library.shareholder_yield(closes, fundamentals, q=0.2)` ranks
(dividends + buybacks − issuance + debt paydown) / market cap from values published on or before
the decision date.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Dividend yield | dividends only | RK52 |
| Net issuance | the issuance term alone, inverted | RK35 |
| Buyback announcements | event drift after an announcement | RK209 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Stock universe | `stock_universe` | the cross-section (required) | members as of each date | missing | ask the user (roadmap §5) |
| Dividends, repurchases, issuance, debt, market cap | `fundamentals` | the yield (required) | filing date | file only | `--data fundamentals=FILE` (ask the user) |
| Daily closes | `multi_asset_closes` | holding returns | after the close | present for ETFs only | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) in a stock book.
* **Return / drawdown:** a value-like tilt toward cash-returning firms.
* **With the grid:** none; a separate book.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only stock basket | `python -m tools.portfolio_book --allocator shareholder_yield --data fundamentals=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |
| Shareholder-yield ETF | held in a separate allocation book | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | yes | published (Boudoukh et al. 2007, US) | in scope; data missing |

## Evidence

### For

* **Boudoukh et al. (2007)**, *Journal of Finance* 62(2): payout and net payout yields give
  significant return predictability where dividend yield does not; they carry more
  cross-sectional information, and the high-minus-low payout portfolio is a priced factor; the
  decline of dividends' predictive power is "vastly overstated" once repurchases are counted.
  (Abstract and working paper.)
* **Pontiff & Woodgate (2008)**: the net-issuance half (RK35). (Abstract.)

### Against, and what it means here

* Buybacks must be net of issuance and option dilution; announcements are not completions (the
  CSV's caveat).
* High yield can come from a falling price; practical versions add quality screens.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; blocked on `stock_universe` and `fundamentals` (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Value traps:** yield rising because the price is falling.
2. **Dilution** from option grants hidden in gross buybacks.

## Related and equivalent algorithms

* [Dividend Yield / Dividend Growth](dividend-yield-dividend-growth.md) (RK52): the narrower
  measure.
* [Net Stock Issuance Anomaly](net-stock-issuance-anomaly.md) (RK35): the issuance leg.
* [Corporate Buyback Announcement Drift](corporate-buyback-announcement-drift.md) (RK209): the
  event form.

## Open questions

* Which cash-flow data source would the owner accept?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Boudoukh, J., Michaely, R., Richardson, M., Roberts, M. R. (2007). "On the Importance of
  Measuring Payout Yield." *Journal of Finance* 62(2), 877–915. Abstract.
* Pontiff, J., Woodgate, A. (2008). "Share Issuance and Cross-sectional Returns." *Journal of
  Finance* 63(2), 921–945. Abstract.
