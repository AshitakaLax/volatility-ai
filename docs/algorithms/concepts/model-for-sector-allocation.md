---
name: model-for-sector-allocation
title: Model for sector allocation
description: >-
  Concept page for ranked-list rows titled "model for sector allocation"; this page judges the
  task: allocate across sector ETFs by forecast return or risk. The best-documented signal is
  industry momentum, which explains much of stock momentum; long-only it is sector rotation,
  built here as the portfolio-book allocator with the sectors preset and as X3. Unmeasured;
  turnover and concentration are the costs. Needs daily closes of the sector ETFs.
kind: concept
rank: 587
family: Sector allocation
roles: [allocator]
inputs: [multi_asset_closes]
timeframe: monthly
asset_classes: [sector_etfs, index_etfs]
project_fit: worth_testing
implemented: "yes"
strategy_ids: [book:cross_sectional_momentum]
code: [research.catalog.concepts:sector_momentum, research.strategies.allocators:cross_sectional_momentum, tools/rotation.py]
related: [RK19, RK7, RK65, RK3, X3, A5]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Model for sector allocation

**Concept page** · shared by **13** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(2 of them in ranks 426–700; best-ranked member #587) ·
researched 2026-10-29 · revised 2026-12-03

## At a glance

The title names no method beyond "model", so this page judges the task: allocate across sector ETFs by
forecast returns or risk. The best-documented signal is industry momentum: buying past winning industries and
selling losers was highly profitable after controls, and it explains much of individual-stock momentum
(Moskowitz & Grinblatt 1999). Long-only it becomes sector rotation, built as the portfolio-book allocator
`cross_sectional_momentum --preset sectors` (RK19), X3's rotation and `concepts.sector_momentum`, all
unmeasured. It needs daily closes of the sector ETFs. Verdict: worth testing (see RK19); the caveats are
turnover and that long-only keeps only part of the long/short premium.

## What this page covers

The CSV rates every member *low confidence, reconstructed from the title*; with no method named, this page
researches the task.

## The task and its methods

See [Sector Momentum Rotation](../sector-momentum-rotation.md) (RK19).

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Sector ETF closes | `multi_asset_closes` | the ranking (required) | month-end | partial (check ingestion) | Yahoo registry (ask first) |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`); a sleeve beside the grid.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Sector rotation book | `python -m tools.portfolio_book --allocator cross_sectional_momentum --preset sectors` | allowed; backtest only (roadmap §1) | built, unmeasured |
| Grid in the leading sector | X3 | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `sector_etfs` | yes | published (Moskowitz & Grinblatt 1999) | in scope |

## Evidence

### For

* **Moskowitz & Grinblatt (1999)**, *Journal of Finance* 54(4): industry momentum profitable after controls;
  explains much of stock momentum. (Abstract.)

### Against, and what it means here

* Turnover and taxes; long-only keeps part of the premium; Arnott et al. (2023) attribute it to factor
  momentum (RK19).

### What this repository has measured

Nothing.

## Evaluation

See RK19.

## Influence ranking

Unrated.

## Failure modes

1. **Concentration** in one or two sectors.

## Related and equivalent algorithms

* [Sector Momentum Rotation](../sector-momentum-rotation.md) (RK19), [Cross-Sectional Momentum](../cross-sectional-momentum.md)
  (RK7), [Factor Momentum](../cross-sectional-factor-momentum-rotation.md) (RK65), [Dual Momentum](../dual-momentum-absolute-relative.md)
  (RK3).
* X3, A5.

## Open questions

* See RK19.

## References

Full texts could not be opened from the research environment; each item says what was checked. Not
re-searched in the 2026-12-03 revision.

* Moskowitz, T., Grinblatt, M. (1999). "Do Industries Explain Momentum?" *Journal of Finance* 54(4),
  1249–1290. Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 587 | Manifold-Valued Scholarly Sector ETF Allocator MK-14 | Vine copulas / Regularization / Multi-factor equity allocation | 9257 | 7560 | No |
| 589 | Manifold-Valued Scholarly Sector ETF Allocator MK-74 | Vine copulas / Regularization / Multi-factor equity allocation | 9260 | 7562 | No |
| 8428 | Cross-Sectional Scholarly Sector ETF Allocator Ver-32 | Persistence landscapes / Topological data analysis / Equity index | 2057 | 2859 | No |
| 8434 | Dynamic Scholarly Sector ETF Allocator Ver-52 | Persistence landscapes / Topological data analysis / Equity index | 9891 | 12501 | No |
| 8444 | Convolutional Scholarly Sector ETF Allocator Ver-92 | Persistence landscapes / Topological data analysis / Equity index | 2063 | 2871 | No |
| 8457 | Cross-Sectional Scholarly Sector ETF Allocator Ver-132 | Persistence landscapes / Topological data analysis / Equity index | 2070 | 2880 | No |
| 8463 | Dynamic Scholarly Sector ETF Allocator Ver-152 | Persistence landscapes / Topological data analysis / Equity index | 2071 | 2884 | No |
| 8473 | Convolutional Scholarly Sector ETF Allocator Ver-192 | Persistence landscapes / Topological data analysis / Equity index | 2078 | 2895 | No |
| 8490 | Wasserstein Scholarly Sector Allocation Strategy Alpha-41 | Graph neural networks / Sector contagion / Equity baskets | 13903 | 13694 | No |
| 8530 | Wasserstein Scholarly Sector Allocation Strategy Alpha-141 | Graph neural networks / Sector contagion / Equity baskets | 8194 | 2930 | No |
| 8570 | Wasserstein Scholarly Sector Allocation Strategy Alpha-241 | Graph neural networks / Sector contagion / Equity baskets | 8207 | 2950 | No |
| 8610 | Wasserstein Scholarly Sector Allocation Strategy Alpha-341 | Graph neural networks / Sector contagion / Equity baskets | 13909 | 13705 | No |
| 8650 | Wasserstein Scholarly Sector Allocation Strategy Alpha-441 | Graph neural networks / Sector contagion / Equity baskets | 8227 | 2998 | No |
