---
name: low-p-e-value-screen
title: Low P/E Value Screen
description: >-
  Buy stocks with the highest earnings yield (lowest P/E), excluding losses and screening for
  leverage and profitability (Basu 1977). Reach for it as a long-only value allocator in a
  separate stock book; it is book-to-market's earnings-based sibling, with the same long dry
  spells, noisier inputs and mixed later replications. Needs point-in-time EPS and a stock
  universe, neither held here.
kind: algorithm
id: RK57
rank: 57
family: Equity factor / value
roles: [allocator]
inputs: [stock_universe, fundamentals, multi_asset_closes]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:low_pe]
code: [research.strategies.allocator_library:low_pe, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:low_pe_screen]
related: [RK48, RK5, RK9]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Low P/E Value Screen

**Ledger ID RK57** · rank 57 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Buy stocks with low price-to-earnings ratios, typically after excluding losses and screening for
leverage and profitability. Basu's 1977 test was one of the first challenges to market efficiency:
low-P/E NYSE portfolios beat high-P/E ones by about six or seven percent a year over roughly
1957–1971; later replications are mixed. It needs point-in-time EPS and a stock universe, neither in
the repository; it is built as the long-only `low_pe` allocator (top 20% by E/P, backtest only),
unmeasured. Verdict: reference only; the caveat is that earnings are noisier and easier to manage
than book value, and P/E is meaningless for losses.

## The rule

### As published (Basu 1977)

```
E/P = trailing 12-month diluted EPS / price          # use E/P, not P/E, so losses sort sensibly
exclude negative and extraordinary earnings; apply leverage/profitability screens
annually: hold the top quintile by E/P, equal weight
```

Here: `allocator_library.low_pe` via `factors.low_pe_screen`.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Book-to-market | book instead of earnings | RK48 |
| Composite value | E/P, CF/P, B/P averaged | RK5 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Stock universe | `stock_universe` | the cross-section (required) | members as of each date | missing | ask the user (roadmap §5) |
| EPS | `fundamentals` | E/P (required) | filing date | file only | `--data fundamentals=FILE` (ask the user) |
| Daily closes | `multi_asset_closes` | price, returns | after the close | present for ETFs only | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) in a stock book. No link to the grid.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only stock basket | `python -m tools.portfolio_book --allocator low_pe --data fundamentals=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | historically; mixed | published (Basu 1977; replications) | in scope; data missing |

## Evidence

### For

* **Basu (1977)**, *Journal of Finance* 32(3): NYSE, about 1957–1971; low-P/E portfolios earned
  roughly 6–7% a year more than high-P/E ones (summaries differ on window and figure). (Summaries.)

### Against, and what it means here

* **Mixed replications:** a Toronto study found no excess return for 1975–1984; Johnson, Fiore &
  Zuber (1989) could not link excess return to low P/E on later data. (Summaries.)
* Noisy, manageable earnings; cheapness is not undervaluation (the CSV's caveat); value's long
  drawdowns (RK48).

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; blocked on data (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Value traps** and one-off earnings.
2. **Value droughts.**

## Related and equivalent algorithms

* [Book-to-Market Value](book-to-market-value.md) (RK48): sibling.
* [Value-Momentum Composite](value-momentum-composite.md) (RK5).
* [Fama–French Five-Factor](fama-french-five-factor-model-portfolio.md) (RK9).

## Open questions

* None until a universe exists.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Basu, S. (1977). "Investment Performance of Common Stocks in Relation to Their Price-Earnings
  Ratios." *Journal of Finance* 32(3), 663–682. Summaries.
* Johnson, R., Fiore, L., Zuber, R. (1989), and a Toronto Stock Exchange replication.
  Search-result summaries only.
