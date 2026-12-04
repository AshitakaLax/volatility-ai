---
name: inflation-regime-asset-rotation
title: Inflation-Regime Asset Rotation
description: >-
  Classify the economy by inflation (level and direction, or surprise) and hold the assets
  that have done well in that state: equities and nominal bonds while inflation falls,
  commodities, TIPS or cash while it rises. Reach for it as a slow macro allocator or as a
  regime for the TQQQ book, since 2022 was an inflation shock. CPI is published late and
  revised (lookahead if ignored), and modern data holds few inflation episodes. Needs CPI from
  FRED with its release lag and the candidate ETFs' closes.
kind: algorithm
id: RK41
rank: 41
family: Macro / regime rotation
roles: [allocator, regime_filter]
inputs: [macro_releases, multi_asset_closes, rates_curve]
timeframe: monthly
asset_classes: [index_etfs, bond_etfs, commodity_etfs, leveraged_etfs, sector_etfs]
project_fit: worth_testing
implemented: "yes"
strategy_ids: [book:inflation_rotation]
code: [research.strategies.allocator_library:inflation_rotation, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.carry_rates:inflation_regimes, research.catalog.carry_rates:regime_rotation]
related: [RK211, RK32, RK1, X2, RK3]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Inflation-Regime Asset Rotation

**Ledger ID RK41** · rank 41 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Classify the economy by inflation (level, change or surprise) and hold the assets that have done
well in that state. The best recent study, 95 years in three countries (Neville et al. 2021),
finds unexpected inflation hurts both stocks and bonds, commodities do well but unevenly, and
trend following is the most reliable dynamic protection. 2022 (TQQQ −79%) was an inflation shock,
so the question is live for this project. It needs CPI with its release lag (present:
`fred_CPIAUCSL.csv`; the warehouse shifts macro series by `lag_days` before its as-of join) and the
candidate ETFs' closes. It is built as the `inflation_rotation` allocator (four regimes, low/high ×
rising/falling, `--data macro=FILE`, backtest only), unmeasured. Verdict: worth testing; the
caveat is that thresholds are fitted to a handful of episodes (the 1970s, 2021–2023).

## The rule

### As published (Neville, Draaisma, Funnell, Harvey & Van Hemert 2021)

```
monthly, on data as published (with release lags):
    inflation state = YoY CPI above/below a threshold, and rising/falling
                      (or: CPI surprise vs consensus; or breakeven inflation trend)
    rising inflation  -> commodities / TIPS / cash; reduce long-duration growth equity
    falling inflation -> equities / nominal bonds
```

Here: `allocator_library.inflation_rotation(closes, macro, high=0.03, top=1)` classifies four
regimes from a `date,value` year-on-year CPI table (dated by publication) and holds the universe
member with the best trailing return in that regime (`carry_rates.inflation_regimes`,
`regime_rotation`).

### Variants

| Variant | What changes | Source |
|---|---|---|
| CPI surprise | actual minus consensus | RK211 (macro surprise) |
| Breakeven trend | 5-year breakeven inflation | market-implied |
| Trend following as the hedge | TSMOM in inflation surges | Neville et al. 2021; RK1 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| CPI | `macro_releases` | the regime (required) | dated by release (about two weeks after the month), first print | present (`fred_CPIAUCSL.csv`, `fred_CPILFESL.csv`) | `tools/fetch_market_inputs.py` |
| Candidate ETF closes | `multi_asset_closes` | holdings (required) | after the close | present for SPY QQQ TLT GLD; TIPS/commodity ETFs via the registry | ask first |
| Breakevens, yields | `rates_curve` | the breakeven variant | daily FRED, lag a day | partial (yields present; breakevens not checked) | FRED |

FRED's CPI is the revised series, not the first print; using it is a mild lookahead to state when
measured.

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`); as a TQQQ regime, whole-book exposure
  (`regime_filter`).
* **Return / drawdown:** a slow switch (a few changes a decade); would have taken the TQQQ book out
  for 2022 only if the rising-inflation state triggered before the drawdown.
* **With the grid:** as a regime exit, each switch liquidates lots; few switches, but late.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Macro rotation book | `python -m tools.portfolio_book --allocator inflation_rotation --data macro=FILE --universe SPY TLT GLD ...` | allowed; backtest only (roadmap §1) | built, unmeasured |
| Regime for the TQQQ grid | an `inflation` entry in `trend_regimes` for `tools/leverage_stepdown.py --regime` | allowed | not built |
| Gate for X2's defensives | inflation state choosing among GLD, TIPS, cash | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `bond_etfs`, `commodity_etfs` | yes | published (Neville et al. 2021, US/UK/Japan, 95 years) | in scope |
| `leveraged_etfs` | partly | mechanism (a slow regime for the 2022 type of bear) | in scope |
| `sector_etfs` | partly | published (energy best in inflation surges) | in scope |

## Evidence

### For

* **Neville et al. (2021)**, *JPM* 47(8): unexpected inflation is bad for bonds and equities,
  worst when local; commodities positive in surges with wide variation (energy best); trend
  following the most reliable dynamic protection; equity factors help somewhat. (Abstract and
  summaries.)

### Against, and what it means here

* **Release lags and revisions** (the CSV's caveat).
* **Few regimes** in modern data; thresholds fit a handful of episodes.
* Sensitivities depend on starting valuations.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; data present. Pre-register `allocator` mode over SPY, TLT, GLD (core) plus cash,
CPI YoY threshold 3% (the default), first-print dating approximated by a 15-day lag; then a TQQQ
`exposure` form holding TQQQ only while inflation is not high-and-rising. Score 2022 and
2016–2020 apart.

## Influence ranking

Unrated.

## Failure modes

1. **Late classification:** CPI confirms a shock months into it.
2. **Overfit thresholds** from one or two episodes.
3. **Revised data** treated as known at the time.

## Related and equivalent algorithms

* [Macro Surprise Economic Release Strategy](macro-surprise-economic-release-strategy.md) (RK211):
  the surprise-based variant.
* [Commodity Futures Roll Yield](commodity-futures-roll-yield.md) (RK32): which commodity vehicle.
* [Time-Series Momentum](time-series-momentum-tsmom.md) (RK1): the dynamic hedge the paper favours.
* X2 (defensive rotation).

## Open questions

* Would the rising-inflation state have flipped before TQQQ's 2022 drawdown, on first-print data?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Neville, H., Draaisma, T., Funnell, B., Harvey, C. R., Van Hemert, O. (2021). "The Best
  Strategies for Inflationary Times." *Journal of Portfolio Management* 47(8), 8–37.
  <https://doi.org/10.3905/jpm.2021.1.274>. Abstract and summaries.
* FRED (the CSV's reference).
* This repository: `research/ml/sources.py`, `engine/warehouse/queries.py` (lagged macro join).
