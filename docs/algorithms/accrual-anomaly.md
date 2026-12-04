---
name: accrual-anomaly
title: Accrual Anomaly
description: >-
  Favour firms whose earnings are backed by cash (low accruals) over those with large
  non-cash accounting adjustments (Sloan 1996). The classic forensic-accounting anomaly and
  the classic case of decay after publication: hedge returns are no longer reliably positive.
  Reach for it only as a long-only "avoid high accruals" screen in a separate stock book, and
  as a reminder of post-publication decay. Needs point-in-time statements and a stock universe.
kind: algorithm
id: RK50
rank: 50
family: Equity factor / accounting quality
roles: [allocator]
inputs: [stock_universe, fundamentals, multi_asset_closes]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:low_accruals]
code: [research.strategies.allocator_library:low_accruals, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:accruals]
related: [RK11, RK12, RK51]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Accrual Anomaly

**Ledger ID RK50** · rank 50 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Earnings made of accruals (non-cash accounting adjustments) persist less than earnings backed by
cash, and investors did not price the difference: firms with the lowest accruals outperformed those
with the highest (Sloan 1996). It is also the classic case of an anomaly that disappeared once
published and traded: Green, Hand & Soliman (2011) find the hedge returns decayed and no longer
reliably positive. It needs point-in-time statements and a stock universe, neither in the
repository; it is built as the long-only `low_accruals` allocator (backtest only), unmeasured.
Verdict: reference only; its value here is as an example of post-publication decay, the risk every
entry in this catalog carries.

## The rule

### As published (Sloan 1996)

```
accruals = (change in non-cash current assets - change in current liabilities
            excluding short-term debt and taxes payable - depreciation) / average total assets
            (cash-flow-statement version: net income - cash flow from operations)
annually, after statements: long the lowest-accrual decile, short the highest
```

The formula is the standard balance-sheet definition as recalled, not re-checked against Sloan's
text. Here: `allocator_library.low_accruals` holds the lowest 20% by `factors.accruals`.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Cash-flow accruals | net income − operating cash flow | later practice |
| Quality composites | accruals as one input | RK11 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Stock universe | `stock_universe` | the cross-section (required) | members as of each date | missing | ask the user (roadmap §5) |
| Balance sheet and cash flow | `fundamentals` | accruals (required) | filing date | file only | `--data fundamentals=FILE` (ask the user) |
| Daily closes | `multi_asset_closes` | returns | after the close | present for ETFs only | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) in a stock book. No link to the grid.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only low-accrual basket | `python -m tools.portfolio_book --allocator low_accruals --data fundamentals=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | historically; decayed | published (Sloan 1996; Green et al. 2011) | in scope; data missing |

## Evidence

### For

* **Sloan (1996)**, *The Accounting Review* 71(3): long the most negative accruals and short the
  most positive earns abnormal returns; investors misjudge the persistence of earnings components.
  (As described in reviews; not opened.)

### Against, and what it means here

* **Green, Hand & Soliman (2011)**, *Management Science* 57(5): hedge returns decayed and are no
  longer reliably positive, much of it explained by hedge-fund capital trading extreme-accrual
  firms. (Abstract.) Other work dates the disappearance to about 2002.
* Accounting schema changes and publication lags (the CSV's caveat).

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; blocked on data and not a priority.

## Influence ranking

Unrated.

## Failure modes

1. **Arbitraged away** after publication.
2. **Look-ahead** from statements dated before filing.

## Related and equivalent algorithms

* [Quality Minus Junk](quality-minus-junk-qmj.md) (RK11) and [Quality / Profitability](quality-profitability-factor.md)
  (RK12): composites that include accrual-like measures.
* [Asset Growth Anomaly](asset-growth-anomaly.md) (RK51): another balance-sheet anomaly.

## Open questions

* None for this project.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Sloan, R. G. (1996). "Do Stock Prices Fully Reflect Information in Accruals and Cash Flows about
  Future Earnings?" *The Accounting Review* 71(3), 289–315. Described in reviews; not opened.
* Green, J., Hand, J. R. M., Soliman, M. T. (2011). "Going, Going, Gone? The Apparent Demise of the
  Accruals Anomaly." *Management Science* 57(5), 797–816. <https://doi.org/10.1287/mnsc.1110.1320>.
  Abstract.
