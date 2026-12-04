---
name: gross-profitability-factor
title: Gross Profitability Factor
description: >-
  Rank stocks by gross profits (revenue minus cost of goods sold) over total assets and hold
  the most profitable (Novy-Marx). Reach for it as a long-only stock-selection allocator,
  ideally combined with book-to-market, in a separate book. It overlaps what a Nasdaq-100
  holder already owns; needs release-date-aware annual statements, industry controls and a
  stock universe, none held here.
kind: algorithm
id: RK13
rank: 13
family: Equity factor / quality
roles: [allocator]
inputs: [stock_universe, fundamentals, multi_asset_closes]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:gross_profitability]
code: [research.strategies.allocator_library:gross_profitability, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:gross_profitability]
related: [RK12, RK11, RK48, RK9]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Gross Profitability Factor

**Ledger ID RK13** · rank 13 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Rank stocks by gross profits (revenue minus cost of goods sold) divided by total assets, and
buy the most profitable. Novy-Marx's point is that gross profit is the cleanest measure of
economic profitability: it sits above expense lines (R&D, advertising, SG&A) that are really
investment. Profitable firms earn higher returns even though they look expensive, so
profitability and value hedge each other. It needs annual statements with filing dates and a
stock universe, neither in the repository; it is built as the long-only `gross_profitability`
allocator (backtest only), unmeasured. Verdict: candidate, as a separate book; the caveat is
that a TQQQ-heavy project already owns profitable growth firms through the index, so it
diversifies little.

## The rule

### As published (Novy-Marx 2013)

```
GP/A = (revenue - cost of goods sold) / total assets       # latest public annual statement
rank within the universe (excluding financials); long the top tercile or quintile
combine with book-to-market (rank sum) for the "profitable value" strategy
```

Here: `allocator_library.gross_profitability(closes, fundamentals, q=0.2)`: top 20% by GP/A
from values published on or before the decision date, equal weight.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Profitable value | rank sum of GP/A and B/M | Novy-Marx 2013 |
| Operating profitability | subtracts SG&A and interest; over book equity | Fama & French 2015 (RK12) |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Stock universe | `stock_universe` | the cross-section (required) | members as of each date | missing | ask the user (roadmap §5) |
| Annual statements | `fundamentals` | GP/A (required) | filing date | file only | `--data fundamentals=FILE` (ask the user) |
| Daily closes | `multi_asset_closes` | holding returns | after the close | present for ETFs only | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) in a stock book.
* **Return / drawdown:** tilts toward profitable firms; correlated with a growth index's holdings.
* **With the grid:** none; a separate book.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only stock basket | `python -m tools.portfolio_book --allocator gross_profitability --data fundamentals=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |
| Profitable value | a rank sum with `book_to_market` | allowed | not built |
| Long/short | — | excluded | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe` | yes | published (Novy-Marx 2013, US 1962–2010) | in scope; data missing |
| `individual_stocks` | as members | published | in scope |

## Evidence

### For

* **Novy-Marx (2013)**, *JFE* 108(1) (NBER w15940): GP/A predicts returns about as well as
  book-to-market; profitable firms outperform despite higher valuations; controlling for
  profitability dramatically improves value, especially among large, liquid stocks. (Abstract.)

### Against, and what it means here

* Needs release-date-aware statements and consistent definitions; COGS classification differs by
  industry.
* *For this project:* the Nasdaq-100 is probably tilted toward high gross profitability (an
  assumption, not checked), so part of TQQQ's history may already be this tilt; RK9's
  attribution would show it.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; blocked on `stock_universe` and `fundamentals` (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Industry effects** masquerading as profitability without industry controls.
2. **Look-ahead** from statements dated before their filing.

## Related and equivalent algorithms

* [Quality / Profitability Factor](quality-profitability-factor.md) (RK12): the family.
* [Quality Minus Junk](quality-minus-junk-qmj.md) (RK11): broader composite.
* [Book-to-Market Value](book-to-market-value.md) (RK48): the partner in "profitable value".

## Open questions

* How strong is the Nasdaq-100's gross-profitability tilt?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Novy-Marx, R. (2013). "The Other Side of Value: The Gross Profitability Premium." *Journal
  of Financial Economics* 108(1), 1–28. NBER w15940 <https://www.nber.org/papers/w15940> (the
  CSV's reference). Abstract.
