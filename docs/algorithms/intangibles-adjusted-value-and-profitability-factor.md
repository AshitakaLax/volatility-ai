---
name: intangibles-adjusted-value-and-profitability-factor
title: Intangibles-Adjusted Value and Profitability Factor
description: >-
  Capitalise R&D (and optionally part of SG&A) into intangible capital, add it to book equity,
  adjust profits to match, and rank stocks on the adjusted value and profitability. Reach for
  it as a long-only stock allocator meant to repair value's blind spot for intangible-heavy
  firms. The hybrid itself is untested in print (the papers support the idea), has many free
  capitalisation choices, and needs R&D histories, point-in-time statements and a stock
  universe, none held here.
kind: algorithm
id: RK31
rank: 31
family: Equity factor / value
roles: [allocator]
inputs: [stock_universe, fundamentals, multi_asset_closes]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:intangibles_value]
code: [research.strategies.allocator_library:intangibles_value, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:intangibles_adjusted, research.catalog.factors:intangible_capital]
related: [RK48, RK12, RK5, RK9]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Intangibles-Adjusted Value and Profitability Factor

**Ledger ID RK31** · rank 31 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Book value misses capital that firms build by spending: R&D, brand and organisation.
Capitalise those expenses into an intangible asset, add it to book equity, adjust profitability
to match, then rank stocks on the adjusted value and profitability. The motivation is strong:
value's worst drawdown on record (2017–2020) is partly blamed on book-to-price missing
intangibles. The specific hybrid is one of the CSV's rows with research references and no
backtest; the papers support the idea, not this rule. It needs R&D histories, point-in-time
statements and a stock universe, none in the repository; it is built as the long-only
`intangibles_value` allocator (backtest only), unmeasured. Verdict: candidate; evidence is thin
for the hybrid, and one of its two CSV references remains unidentified.

## The rule

### The CSV's specification

```
intangible capital K_t = (1 - delta) K_{t-1} + R&D_t                  # perpetual inventory; delta e.g. 15% for R&D
(optional, tested separately) + a share of SG&A as organisation capital
adjusted book    = book equity + K
adjusted profits = operating profits + R&D - delta K                  # R&D treated as investment
rank within industry on adjusted B/M and adjusted profitability; long-only diversified basket
```

Every parameter (depreciation rate, which expenses, industry normalisation, rebalance frequency)
must be fixed before testing. Here: `factors.intangible_capital` builds K by perpetual inventory;
`allocator_library.intangibles_value` ranks on the adjusted book-to-market and holds the top 20%.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Total q | market value / (physical + intangible capital) | Peters & Taylor 2017 |
| Intangibles-intensity factor | rank on intangibles intensity itself | *Financial Management* 2025 |
| Plain book-to-market | no adjustment | RK48 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Stock universe | `stock_universe` | the cross-section (required) | members as of each date | missing | ask the user (roadmap §5) |
| R&D, SG&A, book equity, operating profit, market cap | `fundamentals` | K and the adjusted ratios (required) | filing date | file only | `--data fundamentals=FILE` (ask the user) |
| Daily closes | `multi_asset_closes` | holding returns | after the close | present for ETFs only | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) in a stock book.
* **Return / drawdown:** a value tilt that, unlike plain book-to-market, does not automatically
  exclude R&D-heavy technology firms.
* **With the grid:** none; a separate book.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only stock basket | `python -m tools.portfolio_book --allocator intangibles_value --data fundamentals=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | unknown for the hybrid | mechanism; published for intangibles intensity (2025) | in scope; data missing |

## Evidence

### For

* **Peters & Taylor (2017)**, *JFE* 123(2): with intangible capital counted, Tobin's q explains
  physical and intangible investment about equally well. (Abstract.) The capitalisation method
  the rule borrows.
* **Arnott, Harvey, Kalesnik & Linnainmaa (2021)**: value's underperformance is partly an
  outdated book-to-price that misses intangibles. (Summary.)
* **"Revisiting Asset Pricing Models: The Case for an Intangibles Factor," *Financial
  Management* (2025)**: an intangibles-intensity factor predicts returns, adds explanatory power
  to the five-factor and q-factor models and makes the investment factor redundant. (Abstract;
  very probably the CSV's `fima.70001` reference, not confirmed by DOI.)

### Against, and what it means here

* Many free choices (depreciation rates, SG&A share), each a way to overfit.
* Reporting lags; not every firm reports R&D.
* The 2025 factor is intangibles *intensity*, not this hybrid.
* The CSV's second reference (`fima.12505`) is unconfirmed; an owner-supplied answer attributes it
  to Ozdagli & Ryfe, "Asset Manager Commonality and Portfolio Similarity" (a Dallas Fed working
  paper on life insurers), which, if right, has nothing to do with intangibles.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; blocked on `stock_universe` and `fundamentals` (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Parameter overfitting** in the capitalisation.
2. **Missing R&D lines** treated as zero.

## Related and equivalent algorithms

* [Book-to-Market Value](book-to-market-value.md) (RK48): the unadjusted rule.
* [Quality / Profitability Factor](quality-profitability-factor.md) (RK12): the profitability leg.
* [Value-Momentum Composite](value-momentum-composite.md) (RK5).

## Open questions

* What is `fima.12505`?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Peters, R. H., Taylor, L. A. (2017). "Intangible Capital and the Investment-q Relation."
  *Journal of Financial Economics* 123(2), 251–272. Abstract.
* Arnott, R., Harvey, C. R., Kalesnik, V., Linnainmaa, J. (2021). "Reports of Value's Death May
  Be Greatly Exaggerated." *Financial Analysts Journal* 77(1). Summary.
* "Revisiting Asset Pricing Models: The Case for an Intangibles Factor." *Financial Management*
  (2025). <https://onlinelibrary.wiley.com/doi/full/10.1111/fima.70001> (the CSV's reference).
  Abstract via the Erasmus repository listing.
* <https://onlinelibrary.wiley.com/doi/full/10.1111/fima.12505> (the CSV's second reference):
  not confirmed. Possibly Ozdagli, A., Ryfe, D. "Asset Manager Commonality and Portfolio
  Similarity." Federal Reserve Bank of Dallas Working Paper 2515. Abstract.
