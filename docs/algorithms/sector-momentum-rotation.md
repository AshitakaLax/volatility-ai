---
name: sector-momentum-rotation
title: Sector Momentum Rotation
description: >-
  Monthly, rank the sector ETFs by trailing 6- or 12-month return and hold the strongest one
  to three, optionally behind a market trend filter. Reach for it as a cheap long-only
  rotation allocator (industry momentum survives size, value and stock-momentum controls),
  or to choose which sector a grid sleeve runs in. Concentrated and tracking-error heavy; two
  sector funds are recent. Needs daily closes of the sector ETFs.
kind: algorithm
id: RK19
rank: 19
family: Trend / momentum (rotation)
roles: [allocator, signal]
inputs: [multi_asset_closes]
timeframe: monthly
asset_classes: [sector_etfs, index_etfs]
project_fit: worth_testing
implemented: "yes"
strategy_ids: [book:cross_sectional_momentum]
code: [research.strategies.allocators:cross_sectional_momentum, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, tools/rotation.py]
related: [RK7, RK6, RK65, RK3, RK10, X3]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Sector Momentum Rotation

**Ledger ID RK19** · rank 19 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Rank the eleven sector ETFs by trailing return and hold the strongest one or few, rebalancing
monthly. It is the retail form of industry momentum, which Moskowitz & Grinblatt (1999) found
accounts for much of individual-stock momentum; the CSV ranks it first of 14,225 for retail
advantage (cheap ETFs, a monthly trade, no shorting). It needs daily closes of the sector
ETFs. Built twice, both unmeasured: the portfolio-book allocator
`cross_sectional_momentum --preset sectors` (top 3, 12-1 months) and X3's top-1 rotation of
grid sleeves. Verdict: worth testing; the caveat is concentration: one or two sectors can sit
far from the index for years, and Arnott, Kalesnik & Linnainmaa (2023) argue the effect is
factor momentum in disguise.

## The rule

### As published (Moskowitz & Grinblatt 1999; practitioner form)

```
universe: the 11 SPDR sector ETFs (XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY)
monthly: score = trailing 6- or 12-month total return (optionally skip the last month)
hold the top 1–3, equal weight; optional market filter (cash when the market is below its 10-month SMA)
```

Here: `allocators.cross_sectional_momentum(closes, lookback=252, skip=21, k=3)` with the
`SECTOR_ETFS` preset; X3 holds the single best by `--rs-days` (default 63) with cash when even
the best is negative.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Market-state filter | cash while the market trend is down | RK10, RK17 |
| Factor momentum | rank factor portfolios instead | Arnott et al. 2023; RK65 |
| Dual momentum | an absolute hurdle on the leader | RK3 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes of the sector ETFs | `multi_asset_closes` | the score (required) | known after the close; act next session | partial: check which sector ETFs are ingested | Yahoo registry or `tools/build_warehouse.py --ingest` (ask first) |
| The market's closes | `benchmark_closes` | the optional market filter | as above | present (SPY) | — |

XLC (2018) and XLRE (2015) are recent; fix the universe by date to avoid survivorship.

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`).
* **Return / drawdown:** follows sector leadership with a lag; concentrated bets can sit far from
  the index (XLK in 2000–02, XLE in 2014–15).
* **With the grid:** in X3 each held ETF runs the champion grid scaled by its range, and every
  rotation out liquidates that sleeve through the regime exit.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Sector rotation book | `python -m tools.portfolio_book --allocator cross_sectional_momentum --preset sectors --rebalance monthly` | allowed; backtest only (roadmap §1) | built, unmeasured |
| Grid in the leading sector | `python -m tools.rotation --mode relative_strength --rs-days 126 --universe XLB XLE ...` | allowed (regime exits) | built, never run |
| With a market filter | `--allocator state_filtered_momentum --market SPY --preset sectors` (RK10) | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `sector_etfs` | yes | published (industry momentum, Moskowitz & Grinblatt 1999) | in scope |
| `index_etfs` | partly | published for country indices (AMP 2013, RK7) | in scope |

## Evidence

### For

* **Moskowitz & Grinblatt (1999)**: industry momentum is profitable after controls for size,
  book-to-market, stock momentum, dispersion and microstructure; controlled for it, stock
  momentum is much weaker. (Abstract.)

### Against, and what it means here

* **Arnott, Kalesnik & Linnainmaa (2023)**: momentum in industry-neutral factors explains
  industry momentum, not the reverse. (Abstract.) *For this project:* the sector form may be a
  noisy proxy for RK65.
* **Concentration and tracking error**; **short lookbacks whipsaw** (the published effect is
  6–12 months).

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet. Pre-register `allocator` mode on the nine long-lived sector ETFs (XLB XLE
XLF XLI XLK XLP XLU XLV XLY) plus SPY as the baseline, lookbacks 252/21 (published), 126/21,
k = 1 and 3; ask before fetching any not ingested.

## Influence ranking

Unrated.

## Failure modes

1. **One-sector bets** in a top-1 form.
2. **Changing universe** (XLC, XLRE) biasing a long backtest.
3. **Rebounds after panics**, as all momentum.

## Related and equivalent algorithms

* [Cross-Sectional Momentum](cross-sectional-momentum.md) (RK7): the same rule, general
  universe.
* [Cross-Sectional Factor Momentum Rotation](cross-sectional-factor-momentum-rotation.md)
  (RK65): the explanation Arnott et al. offer.
* [State-Filtered Momentum](state-filtered-momentum.md) (RK10): with a market filter.
* [Dual Momentum](dual-momentum-absolute-relative.md) (RK3), X3.

## Open questions

* Grid-in-the-leader (X3) or hold-the-leader (portfolio book): which serves the objective?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Moskowitz, T., Grinblatt, M. (1999). "Do Industries Explain Momentum?" *Journal of Finance*
  54(4), 1249–1290. Abstract.
* Arnott, R. D., Kalesnik, V., Linnainmaa, J. T. (2023). "Factor Momentum." *Review of
  Financial Studies* 36(8), 3034–3070. <https://doi.org/10.1093/rfs/hhad006>. Abstract.
