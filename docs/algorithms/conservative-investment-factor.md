---
name: conservative-investment-factor
title: Conservative Investment Factor
description: >-
  Favour firms that grow total assets slowly over aggressive investors: the CMA factor of the
  five-factor model and the q-model's investment factor, both built on asset growth. Reach
  for it as a long-only, size-neutral stock allocator in a separate book that diversifies
  away from high-investment technology firms. Its pricing power depends on how asset growth
  is constructed; needs point-in-time balance sheets and a stock universe, neither held here.
kind: algorithm
id: RK15
rank: 15
family: Equity factor / investment
roles: [allocator]
inputs: [stock_universe, fundamentals, multi_asset_closes]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:conservative_investment]
code: [research.strategies.allocator_library:conservative_investment, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:asset_growth, research.catalog.factors:two_by_three_factor]
related: [RK51, RK9, RK12, RK35]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Conservative Investment Factor

**Ledger ID RK15** · rank 15 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Favour firms that grow their assets slowly and avoid firms expanding aggressively. It is the
CMA factor of the five-factor model and the investment factor of the q-factor model, both
built on the asset-growth effect (RK51). The q-theory story: firms invest heavily when their
cost of capital is low, so heavy investment signals low expected returns. It needs
point-in-time balance sheets and a stock universe, neither in the repository; it is built as
the long-only, size-neutral `conservative_investment` allocator (lowest 30% asset growth within
each size half, backtest only), unmeasured. Verdict: candidate, as a separate book that leans
away from the Nasdaq-100's high-investment firms; the caveat is Cooper, Gulen & Ion (2024):
the factors' power depends on the asset-growth construction.

## The rule

### As published (Fama & French 2015; Hou, Xue & Zhang 2015)

```
investment = (total assets_t - total assets_t-1) / total assets_t-1     # annual, lagged to publication
long the lowest-investment 30% (conservative), short the highest 30% (aggressive), within size groups
```

Here: `allocator_library.conservative_investment(closes, fundamentals, q=0.3)` splits the
universe at the median market cap and holds the lowest-growth 30% of each half, the halves
weighted equally; long-only.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Asset-growth anomaly | lowest-growth quintile, no size split | Cooper, Gulen & Schill 2008 (RK51) |
| Inventory and receivables growth | the components that carry most of the information | Cooper, Gulen & Ion 2024 |
| Net issuance | financing rather than investment | Pontiff & Woodgate 2008 (RK35) |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Stock universe | `stock_universe` | the cross-section (required) | members as of each date | missing | ask the user (roadmap §5) |
| Total assets, market cap | `fundamentals` | asset growth and the size split (required) | filing date | file only | `--data fundamentals=FILE` (ask the user) |
| Daily closes | `multi_asset_closes` | holding returns | after the close | present for ETFs only | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) in a stock book.
* **Return / drawdown:** a tilt away from aggressive investors; lags in growth-led markets.
* **With the grid:** none; a separate book that diversifies a TQQQ-heavy account.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only stock basket | `python -m tools.portfolio_book --allocator conservative_investment --data fundamentals=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |
| Attribution | a book's CMA loading (RK9) | n/a | needs `factor_returns` |
| Long/short CMA | — | excluded | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe` | yes | published (Fama & French 2015; Cooper, Gulen & Schill 2008) | in scope; data missing |
| `individual_stocks` | as members | published | in scope |

## Evidence

### For

* **Fama & French (2015)**: CMA is one of the five factors; with RMW it absorbs HML's average
  return in the US sample. (Abstract.)
* **Hou, Xue & Zhang (2015)**: a q-model with investment and profitability summarises much of
  the cross-section. (Abstract.)
* **Cooper, Gulen & Schill (2008)**: asset growth predicts abnormal returns, including among
  large stocks, beyond book-to-market, size, prior returns and accruals. (Abstract.)

### Against, and what it means here

* **Cooper, Gulen & Ion (2024)**: rebuilt with traditional or intangibles-inclusive investment
  measures, both models lose much of their pricing power; most of the information sits in
  inventory and receivables growth. (Abstract.) *For this project:* the allocator uses total-
  asset growth, the construction the critique questions.
* Acquisitions inflate asset growth mechanically; conservative firms lagged in growth-led
  markets.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; blocked on `stock_universe` and `fundamentals` (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Acquisition noise** in asset growth.
2. **Growth-led markets** (2017–2021) where aggressive investors lead.
3. **Look-ahead** from balance sheets dated before filing.

## Related and equivalent algorithms

* [Asset Growth Anomaly](asset-growth-anomaly.md) (RK51): equivalent signal, without the size
  split.
* [Fama–French Five-Factor](fama-french-five-factor-model-portfolio.md) (RK9): CMA.
* [Net Stock Issuance](net-stock-issuance-anomaly.md) (RK35): related financing signal.

## Open questions

* What is the TQQQ grid's CMA loading (RK9)? Likely negative, given the index's holdings.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Fama, E. F., French, K. R. (2015). "A Five-Factor Asset Pricing Model." *Journal of
  Financial Economics* 116(1), 1–22. <https://doi.org/10.1016/j.jfineco.2014.10.010> (the
  CSV's reference). Abstract.
* Hou, K., Xue, C., Zhang, L. (2015). "Digesting Anomalies: An Investment Approach." *Review
  of Financial Studies* 28(3), 650–705. Abstract.
* Cooper, M. J., Gulen, H., Schill, M. J. (2008). "Asset Growth and the Cross-Section of Stock
  Returns." *Journal of Finance* 63(4), 1609–1651. Abstract.
* Cooper, M., Gulen, H., Ion, M. (2024). "The Use of Asset Growth in Empirical Asset Pricing
  Models." *Journal of Financial Economics*. Abstract.
