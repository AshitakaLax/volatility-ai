---
name: cross-sectional-factor-momentum-rotation
title: Cross-Sectional Factor Momentum Rotation
description: >-
  Rank a fixed set of factor portfolios or factor ETFs (momentum, quality, value, low
  volatility, size) by trailing return and tilt toward the leaders. Reach for it as a
  long-only allocator over factor ETFs in a separate book. Evidence is mixed: factor returns
  are autocorrelated, but only a quarter of factors continue strongly, and long-only factor
  ETFs are mostly market beta, so the spread to rotate is small. Needs daily closes of the
  factor ETFs.
kind: algorithm
id: RK65
rank: 65
family: Trend / factor momentum
roles: [allocator]
inputs: [multi_asset_closes, factor_returns]
timeframe: monthly
asset_classes: [index_etfs, sector_etfs, stock_universe]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:factor_momentum]
code: [research.strategies.allocator_library:factor_momentum, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:factor_momentum]
related: [RK7, RK19, RK6, RK5, X3]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Cross-Sectional Factor Momentum Rotation

**Ledger ID RK65** · rank 65 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Rank a fixed set of factor portfolios by trailing return and tilt toward the leaders. The evidence is
mixed: Ehsani & Linnainmaa (2022) and Gupta & Kelly (2019) find factor returns positively
autocorrelated, and Arnott et al. (2023) find factor momentum subsumes industry momentum; Fan et al.
(2022) find strong continuation in only 22–27% of factors and no gain over holding them long-only. It
needs daily closes of factor ETFs (MTUM, QUAL, VLUE, USMV, SIZE; not ingested) or published factor
returns (`factor_returns`, missing). It is built as the `factor_momentum` allocator (top 2 by 12-month
return, backtest only), unmeasured; one of the CSV's rows added with references and no backtest.
Verdict: candidate, as a separate book; the caveat is that long-only factor ETFs are mostly market beta.

## The rule

### As published (Ehsani & Linnainmaa 2022; Arnott, Kalesnik & Linnainmaa 2023)

```
universe: K long-only factor ETFs (e.g. MTUM, QUAL, VLUE, USMV, SIZE) or factor-return series (research only)
monthly: rank by trailing 1-, 6- or 12-month return; hold the top k equal-weight (or inverse-vol)
benchmarks: equal-weight all K; the static mix; the market
```

Here: `allocator_library.factor_momentum(closes, lookback=12, top=2)` over the universe's monthly
returns.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Time-series factor momentum | each factor long while its own trailing return > 0 | Gupta & Kelly 2019 |
| Industry momentum | industries instead of factors | RK19 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Factor ETF closes | `multi_asset_closes` | the ranking (required, ETF form) | month-end; act next session | not ingested (MTUM QUAL VLUE USMV SIZE) | Yahoo registry (ask first) |
| Factor returns | `factor_returns` | research on academic factors | known at month end | missing | Ken French / AQR (ask the user) |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`). No link to the grid.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Factor-ETF rotation | `python -m tools.portfolio_book --allocator factor_momentum --universe MTUM QUAL VLUE USMV SIZE` | allowed; backtest only (roadmap §1) | built, unmeasured; ETFs not ingested |
| Via X3 | `tools/rotation.py --mode relative_strength --universe MTUM QUAL VLUE USMV SIZE` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe` (academic factors) | mixed | published (Ehsani & Linnainmaa; Gupta & Kelly; Fan et al.) | long/short out of scope |
| `index_etfs` (factor ETFs) | unknown | mechanism (small long-only spreads) | in scope |
| `sector_etfs` | related | published (Arnott et al. 2023) | in scope |

## Evidence

### For

* **Ehsani & Linnainmaa (2022)**, *Journal of Finance* 77(3): most factors autocorrelated, about 6 bp a
  month after a losing year and 51 bp after a winning one; factor momentum subsumes most stock
  momentum. (Abstract.)
* **Gupta & Kelly (2019)**, *JPM* 45(3): across 65 factors, time-series factor momentum earns a combined
  Sharpe of about 0.84. (Abstract and summaries.)
* **Arnott, Kalesnik & Linnainmaa (2023)**, *RFS* 36(8): cross-sectional factor momentum subsumes
  industry momentum. (Abstract; the CSV's reference.)

### Against, and what it means here

* **Fan, Li, Liao & Liu (2022)**, *Financial Review* 57(3): weak at the factor level; 22–27% of factors
  continue strongly; strategies do not beat long-only factors. (Abstract; the CSV's reference.)
* Long-only factor ETFs are mostly market beta; choice of factors and lookback drive results.
* The CSV's third reference (JBF 2024, an international study) was not opened.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; the factor ETFs are not ingested (not asked in this pass). Pre-register `allocator` mode
over the five ETFs, lookbacks 12 and 1 months, against equal weight and HRP.

## Influence ranking

Unrated.

## Failure modes

1. **Small spreads** between long-only factor ETFs.
2. **Short ETF histories** (most from 2013).

## Related and equivalent algorithms

* [Cross-Sectional Momentum](cross-sectional-momentum.md) (RK7) and [Sector Momentum](sector-momentum-rotation.md)
  (RK19): the same rule on other universes.
* [12-1 Momentum](12-1-momentum-skip-month.md) (RK6), [Value-Momentum](value-momentum-composite.md) (RK5).

## Open questions

* Does it beat equal-weighting the five factor ETFs?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Ehsani, S., Linnainmaa, J. T. (2022). "Factor Momentum and the Momentum Factor." *Journal of Finance*
  77(3), 1877–1919. Abstract.
* Gupta, T., Kelly, B. (2019). "Factor Momentum Everywhere." *Journal of Portfolio Management* 45(3),
  13–36. Abstract and summaries.
* Arnott, R. D., Kalesnik, V., Linnainmaa, J. T. (2023). "Factor Momentum." *Review of Financial
  Studies* 36(8), 3034–3070. Abstract (the CSV's reference).
* Fan, M., Li, Y., Liao, M., Liu, J. (2022). "A Reexamination of Factor Momentum: How Strong Is It?"
  *Financial Review* 57(3), 585–615. Abstract (the CSV's reference).
