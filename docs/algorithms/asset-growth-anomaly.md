---
name: asset-growth-anomaly
title: Asset-Growth Anomaly
description: >-
  Firms that grow total assets fastest earn the lowest subsequent returns; hold the slowest
  growers (Cooper, Gulen & Schill). Reach for it as a long-only stock allocator in a separate
  book, read together with the conservative-investment factor and net issuance. Later work
  ties the effect to external financing or to inventory and receivables growth rather than
  growth itself. Needs point-in-time balance sheets and a stock universe, neither held here.
kind: algorithm
id: RK51
rank: 51
family: Equity factor / investment
roles: [allocator]
inputs: [stock_universe, fundamentals, multi_asset_closes]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:asset_growth]
code: [research.strategies.allocator_library:asset_growth, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:asset_growth]
related: [RK15, RK35, RK9, RK50]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Asset-Growth Anomaly

**Ledger ID RK51** · rank 51 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Firms that grow total assets fastest earn the lowest subsequent returns; restrained growers earn the
highest. Cooper, Gulen & Schill (2008) found annual asset growth predicts abnormal returns, including
among large stocks, beyond value, size, momentum and accruals, with a spread of about 20% a year over
four decades in the working paper. It became the investment factor of the five-factor and q-factor
models (RK15). It needs point-in-time balance sheets and a stock universe, neither in the
repository; it is built as the long-only `asset_growth` allocator (lowest 20%, backtest only),
unmeasured. Verdict: candidate, as a separate book; the caveat is that later work attributes the
effect to external financing, or to inventory and receivables growth.

## The rule

### As published (Cooper, Gulen & Schill 2008)

```
asset growth = total assets_t / total assets_{t-1} - 1       # fiscal year, lagged to June
June each year: long the lowest-growth decile, short the highest; hold 12 months
```

Here: `allocator_library.asset_growth(closes, fundamentals, q=0.2)`.

### Variants

| Variant | What changes | Source |
|---|---|---|
| CMA, size-neutral | within size halves | RK15 |
| Inventory and receivables growth | the informative components | Cooper, Gulen & Ion 2024 |
| Net issuance | financing rather than assets | RK35 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Stock universe | `stock_universe` | the cross-section (required) | members as of each date | missing | ask the user (roadmap §5) |
| Total assets | `fundamentals` | growth (required) | filing date | file only | `--data fundamentals=FILE` (ask the user) |
| Daily closes | `multi_asset_closes` | returns | after the close | present for ETFs only | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) in a stock book. No link to the grid.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only stock basket | `python -m tools.portfolio_book --allocator asset_growth --data fundamentals=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | yes | published (US non-financials 1968–2007) | in scope; data missing |

## Evidence

### For

* **Cooper, Gulen & Schill (2008)**, *Journal of Finance* 63(4): a strong predictor, including
  among large caps, beyond B/M, size, prior returns and accruals; the working paper reports ~20% a
  year for low over high growth, 1968–2007. (Abstract and working paper.)

### Against, and what it means here

* A critique finds the high-growth losers concentrated among firms raising large external finance;
  controlling for delisting bias and financing leaves no independent effect. (Search-result summary;
  authors not identified.)
* **Cooper, Gulen & Ion (2024)**: the information is mostly in inventory and receivables growth.
  (Abstract.)
* Effects vary over time and overlap other factors.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; blocked on `stock_universe` and `fundamentals` (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Acquisition-driven growth** mislabelled.
2. **Overlap** with issuance and value.

## Related and equivalent algorithms

* [Conservative Investment Factor](conservative-investment-factor.md) (RK15): equivalent, size-neutral.
* [Net Stock Issuance Anomaly](net-stock-issuance-anomaly.md) (RK35).
* [Accrual Anomaly](accrual-anomaly.md) (RK50).

## Open questions

* None for this project until a universe exists.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Cooper, M. J., Gulen, H., Schill, M. J. (2008). "Asset Growth and the Cross-Section of Stock
  Returns." *Journal of Finance* 63(4), 1609–1651. Abstract and working-paper summary.
* Cooper, M., Gulen, H., Ion, M. (2024). "The Use of Asset Growth in Empirical Asset Pricing
  Models." *Journal of Financial Economics*. Abstract.
