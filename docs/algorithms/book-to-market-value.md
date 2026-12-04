---
name: book-to-market-value
title: Book-to-Market Value
description: >-
  Buy stocks with high book equity relative to market value and avoid the expensive (the HML
  value factor). Reach for it as a long-only stock allocator or value ETF in a separate book
  that diversifies the Nasdaq-100's growth tilt. It suffered its worst drawdown on record
  (about −55% to mid-2020), is redundant in the five-factor model, and fell more than growth
  in 2020. Needs point-in-time book equity and a stock universe, neither held here.
kind: algorithm
id: RK48
rank: 48
family: Equity factor / value
roles: [allocator]
inputs: [stock_universe, fundamentals, multi_asset_closes]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks, index_etfs, futures, fx, commodity_etfs, bond_etfs]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:book_to_market]
code: [research.strategies.allocator_library:book_to_market, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:two_by_three_factor, research.catalog.factors:quantile_weights]
related: [RK5, RK9, RK31, RK57, RK13]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Book-to-Market Value

**Ledger ID RK48** · rank 48 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Buy stocks with high book equity relative to market value (cheap), avoid or short the expensive.
HML is one of the founding factors of empirical finance and also the cautionary tale: from 2017 to
mid-2020 it suffered its worst drawdown on record, about −55%, and in the five-factor model it
becomes redundant once profitability and investment are included. It needs point-in-time book
equity and a stock universe, neither in the repository; it is built as the long-only
`book_to_market` allocator (top 30%, backtest only), unmeasured. Verdict: candidate, as a separate
book or a value ETF that leans opposite the Nasdaq-100's growth tilt; the caveat is that as a crisis
hedge it failed in 2020, when value fell more than growth.

## The rule

### As published (Fama & French 1992, 1993)

```
B/M = book equity (last fiscal year, lagged ~6 months) / market equity
June each year: long the top 30% by B/M, short the bottom 30%, within size groups (HML)
long-only form: the top group, or a value index/ETF
```

Here: `allocator_library.book_to_market(closes, fundamentals, q=0.3)`.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Intangibles-adjusted | capitalised R&D added to book | RK31 |
| Earnings yield | E/P instead of B/M | RK57 |
| Value + momentum | blended ranks | RK5 |
| Value everywhere | country indices, bonds, currencies, commodities | AMP 2013 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Stock universe | `stock_universe` | the cross-section (required) | members as of each date | missing | ask the user (roadmap §5) |
| Book equity, market cap | `fundamentals` | B/M (required) | filing date, then ~6-month lag | file only | `--data fundamentals=FILE` (ask the user) |
| Daily closes | `multi_asset_closes` | returns | after the close | present for ETFs only | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) in a stock book.
* **Return / drawdown:** a value tilt with long droughts; sector bias to financials and energy.
* **With the grid:** none; a separate book. RK9's attribution would likely show the grid's HML
  loading strongly negative.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only stock basket | `python -m tools.portfolio_book --allocator book_to_market --data fundamentals=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |
| Value ETF in a separate book | `tools/rotation.py` or the portfolio book with a value ETF | allowed | not run |
| Long/short HML | — | excluded | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | yes | published (Fama & French 1992, 1993) | in scope; data missing |
| `index_etfs`, `bond_etfs`, `commodity_etfs` | partly | published for the underlying markets (AMP 2013) | in scope |
| `futures`, `fx` | yes | published (AMP 2013) | out of scope |

## Evidence

### For

* **Fama & French (1992, 1993)**: size and book-to-market capture much of the cross-section; HML
  formalised in 1993. (Cited by later sources; not opened.)
* **Asness, Moskowitz & Pedersen (2013)**: value premia in eight markets, negatively correlated
  with momentum. (Abstract.)

### Against, and what it means here

* **Fama & French (2015)**: HML redundant once RMW and CMA are added, in the US sample. (Abstract.)
* **2017–2020**: HML drawdown about −55% through June 2020, the largest since 1963 (Arnott et al.
  2021); BlackRock calls it the worst on record since the 1920s; small value −13% against small
  growth's +71% from January 2017 to August 2020 (Alpha Architect). (Summaries.)
* Value traps, sector bias, accounting lags (the CSV's caveat).

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; blocked on `stock_universe` and `fundamentals` (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Value droughts** lasting years.
2. **Value traps:** cheap because failing.
3. **Crisis correlation:** fell more than growth in 2020.

## Related and equivalent algorithms

* [Value-Momentum Composite](value-momentum-composite.md) (RK5), [Low P/E Value Screen](low-p-e-value-screen.md)
  (RK57), [Intangibles-Adjusted Value](intangibles-adjusted-value-and-profitability-factor.md) (RK31).
* [Fama–French Five-Factor](fama-french-five-factor-model-portfolio.md) (RK9): HML.
* [Gross Profitability](gross-profitability-factor.md) (RK13): its natural partner.

## Open questions

* What is the TQQQ grid's HML loading (RK9)?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Fama, E. F., French, K. R. (1992). "The Cross-Section of Expected Stock Returns." *Journal of
  Finance* 47(2), 427–465. Not opened.
* Fama, E. F., French, K. R. (2015). "A Five-Factor Asset Pricing Model." *Journal of Financial
  Economics* 116(1), 1–22. Abstract.
* Arnott, R., Harvey, C. R., Kalesnik, V., Linnainmaa, J. (2021). "Reports of Value's Death May Be
  Greatly Exaggerated." *Financial Analysts Journal* 77(1). Summary.
* BlackRock, "The Sleeping Giant: Value's Dormant not Dead"; Alpha Architect, "Resurrecting the
  value premium". Summaries.
