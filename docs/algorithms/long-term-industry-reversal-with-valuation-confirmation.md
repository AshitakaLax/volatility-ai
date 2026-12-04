---
name: long-term-industry-reversal-with-valuation-confirmation
title: Long-Term Industry Reversal with Valuation Confirmation
description: >-
  Buy industries that lagged badly over several years, but only where valuations are cheap and
  fundamentals have stopped deteriorating; scale in and hold one to three years. Industry
  long-term reversal is documented (48 US industries, 1963–2013); the valuation filter is the
  CSV's untested proposal. Reach for it as a slow sector-ETF allocator, the opposite of sector
  momentum. Structural decline looks like a cheap loser. Needs sector ETF closes and, for the
  filter, valuations.
kind: algorithm
id: RK90
rank: 90
family: Mean reversion / industry
roles: [allocator]
inputs: [multi_asset_closes, fundamentals]
timeframe: monthly
asset_classes: [sector_etfs, stock_universe]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:industry_reversal]
code: [research.strategies.allocator_library:industry_reversal, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:industry_reversal]
related: [RK19, RK7, RK48, RK215]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Long-Term Industry Reversal with Valuation Confirmation

**Ledger ID RK90** · rank 90 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Buy industries that have lagged badly over several years, but only where valuations are cheap and
fundamentals have stopped deteriorating; diversify and scale in. Industry returns do reverse over the
long term: across 48 US industries from 1963 to 2013, long-horizon losers outperformed winners, with
valuation effects lasting up to ten years (Bornholt, Gharaibeh & Malin 2015). The valuation filter is
the CSV's proposal, not an established result. It needs sector ETF closes (partly ingested) and, for the
filter, valuations (not held). It is built as the `industry_reversal` allocator (bottom quintile by
1,260-session return, optional fundamentals, backtest only), unmeasured. Verdict: candidate, a slow
separate book; the caveat is that sector ETFs begin in 1998, leaving few independent five-year periods.

## The rule

### The CSV's specification (after Bornholt et al. 2015)

```
rank industries (sector ETFs) on 3-5 year relative return; candidates = bottom quintile
confirm: valuation (P/E, P/B) in the cheapest third vs its history; margins/earnings no longer falling
buy in tranches; hold 1-3 years; compare against the pure reversal baseline
```

Here: `allocator_library.industry_reversal(closes, lookback=1260, q=0.2, fundamentals=None)`; without
fundamentals it is the pure reversal baseline.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Pure long-term reversal | no valuation filter | Bornholt et al. 2015 |
| Firm-level, by industry | firms in losing industries | Wu & Mazouz 2016 |
| Short-horizon reversal | weeks, risk-neutralised | RK215 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Sector ETF closes | `multi_asset_closes` | the 5-year ranking (required) | month-end; act next session | partial (check which sector ETFs are ingested) | Yahoo registry (ask first) |
| Valuations | `fundamentals` | the confirmation filter (optional) | publication date | file only | ask the user |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`); none on the grid.
* **Return / drawdown:** long waits; multi-year drawdowns before any reversal.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Sector reversal book | `python -m tools.portfolio_book --allocator industry_reversal --preset sectors` | allowed; backtest only (roadmap §1) | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `sector_etfs` | likely | published for industry portfolios (Bornholt et al. 2015; Wu & Mazouz 2016) | in scope |
| `stock_universe` | yes, by industry | published | data missing |

## Evidence

### For

* **Bornholt, Gharaibeh & Malin (2015)**, *JIFMIM* 38 (the CSV's reference): strong long-term industry
  reversals persisting for years, formation periods up to 132 months. (Abstract; 48 industries,
  1963–2013, per a summary.)
* **Wu & Mazouz (2016)**, *JBF*: UK firms in losing industries beat winning industries over five years.
  (Summary.)

### Against, and what it means here

* Structural decline and disruption look like cheap losers (the CSV's caveat).
* The CSV's second reference (*Journal of Empirical Finance*, 2019) was not identified.
* *For this project:* sector ETFs from 1998 give few independent periods.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet. The pure reversal form can run on the sector ETFs if ingested (ask first), against
equal weight; the screen would have very few independent decisions.

## Influence ranking

Unrated.

## Failure modes

1. **Value traps** in structurally declining industries.
2. **Few independent periods** for statistics.

## Related and equivalent algorithms

* [Sector Momentum Rotation](sector-momentum-rotation.md) (RK19) and [Cross-Sectional Momentum](cross-sectional-momentum.md)
  (RK7): the opposite ranking at shorter horizons.
* [Book-to-Market Value](book-to-market-value.md) (RK48): the valuation idea.
* [Cross-Sectional Reversal](cross-sectional-reversal-with-risk-neutralization.md) (RK215).

## Open questions

* Which valuation source for sector ETFs would the owner accept?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Bornholt, G., Gharaibeh, O., Malin, M. (2015). "Industry long-term return reversal." *Journal of
  International Financial Markets, Institutions and Money* 38, 65–78. Abstract.
* Wu, Y., Mazouz, K. (2016). *Journal of Banking & Finance*. Summary.
* This repository: `tools/rotation.py` (X3).
