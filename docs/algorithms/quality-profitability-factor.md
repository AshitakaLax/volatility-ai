---
name: quality-profitability-factor
title: Quality / Profitability Factor
description: >-
  Rank firms by operating profitability (Fama-French RMW) or a related quality measure and
  hold the most profitable; profitable firms earn more despite higher valuations. Reach for
  it as a long-only stock-selection allocator in a separate book, or as a partner to value.
  Lags speculative markets; needs release-date-aware fundamentals and a stock universe,
  neither held here.
kind: algorithm
id: RK12
rank: 12
family: Equity factor / quality
roles: [allocator]
inputs: [stock_universe, fundamentals, multi_asset_closes]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:operating_profitability]
code: [research.strategies.allocator_library:operating_profitability, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:operating_profitability, research.catalog.factors:quantile_weights]
related: [RK13, RK11, RK9, RK48, RK5]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Quality / Profitability Factor

**Ledger ID RK12** · rank 12 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Rank firms by profitability (operating profitability, gross profits, ROE/ROA), margins and
balance-sheet strength, and favour the strongest. It is the broad family of which gross
profitability (RK13), RMW in the five-factor model (RK9) and QMJ's profitability leg (RK11)
are specific definitions. Profitable firms earn higher returns despite higher valuations,
which makes the factor a natural partner to value. It needs a stock universe and
point-in-time statements, neither in the repository; it is built as the long-only
`operating_profitability` allocator (top 20%, equal weight, backtest only), unmeasured.
Verdict: candidate, as a separate book unrelated to the TQQQ grid; the caveat is that
accounting definitions differ across industries and restatements leak the future.

## The rule

### As published (Fama & French 2015; Novy-Marx 2013)

```
annually (after statements are public) or monthly with lagged data:
    score = operating profitability = (revenue - COGS - SG&A - interest) / book equity   # FF RMW
         or gross profits / total assets                                             # Novy-Marx
long the top 30% (academic: short the bottom 30%), within size groups
```

Here: `allocator_library.operating_profitability(closes, fundamentals, q=0.2)` ranks on
(revenue − COGS − SG&A − interest) / book equity from the latest values published on or before
the decision date, and holds the top 20% equal weight.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Gross profitability | GP / total assets | Novy-Marx 2013 (RK13) |
| Cash-based profitability | removes accruals | Ball et al. 2016 (not re-checked) |
| QMJ | adds growth, safety, payout | Asness et al. 2019 (RK11) |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Stock universe | `stock_universe` | the cross-section (required) | members as of each date | missing | ask the user (roadmap §5) |
| Statements | `fundamentals` | the score (required) | publication date | file only | `--data fundamentals=FILE` (ask the user) |
| Daily closes | `multi_asset_closes` | holding returns | after the close | present for ETFs only | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) in a stock book.
* **Return / drawdown:** a long-only tilt toward profitable firms; holds up in quality-led markets
  and lags speculative rallies.
* **With the grid:** none; a separate book.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only stock basket | `python -m tools.portfolio_book --allocator operating_profitability --data fundamentals=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |
| Attribution | the RMW loading of a book (RK9) | n/a | needs `factor_returns` |
| Long/short RMW | — | excluded | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe` | yes | published (Novy-Marx 2013; Fama & French 2015) | in scope; data missing |
| `individual_stocks` | as members | published | in scope |

## Evidence

### For

* **Novy-Marx (2013)**: gross profits-to-assets predicts the cross-section about as well as
  book-to-market; profitable firms earn more despite higher valuations; controlling for
  profitability improves value, especially among large, liquid stocks; 1962–2010. (Abstract.)
* **Fama & French (2015)**: RMW is one of the five factors; with it and CMA, HML is redundant in
  their US sample. (Abstract.)

### Against, and what it means here

* Restatements, stale statements and industry comparability (the CSV's caveat): margins mean
  different things in software and retail.
* Long flat periods in speculative markets. *For this project:* those are the grid's best years.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; blocked on `stock_universe` and `fundamentals` (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Look-ahead** from restated or early-dated statements.
2. **Industry concentration** without industry controls.
3. **Speculative rallies** where unprofitable firms lead.

## Related and equivalent algorithms

* [Gross Profitability Factor](gross-profitability-factor.md) (RK13): variant definition.
* [Quality Minus Junk](quality-minus-junk-qmj.md) (RK11): broader quality composite.
* [Fama–French Five-Factor](fama-french-five-factor-model-portfolio.md) (RK9): RMW.
* [Book-to-Market Value](book-to-market-value.md) (RK48): the partner it hedges.

## Open questions

* What is the RMW loading of TQQQ and of the grid books (RK9 attribution)?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Novy-Marx, R. (2013). "The Other Side of Value: The Gross Profitability Premium." *Journal
  of Financial Economics* 108(1), 1–28. Abstract.
* Fama, E. F., French, K. R. (2015). "A Five-Factor Asset Pricing Model." *Journal of
  Financial Economics* 116(1), 1–22. Abstract.
* Kenneth R. French data library (the CSV's reference).
