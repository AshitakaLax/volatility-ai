---
name: model-for-etf-rotation
title: Model for ETF rotation
description: >-
  Concept page for ranked-list rows titled "model for ETF rotation", which name no method; this
  page judges the task: rank an ETF universe by momentum, trend or risk and rotate on a schedule,
  with a defensive asset and a cost model. Rotation with an absolute-momentum or moving-average
  filter is the practitioner standard with long records of lower drawdowns. Built several ways
  (X3, X2, RK3 dual momentum, Faber TAA, the portfolio book's allocators), none measured. Needs
  daily closes of the universe.
kind: concept
rank: 8435
family: ETF rotation
roles: [allocator, regime_filter]
inputs: [multi_asset_closes, risk_free_rate]
timeframe: monthly
asset_classes: [index_etfs, sector_etfs, bond_etfs, commodity_etfs, leveraged_etfs]
project_fit: worth_testing
implemented: "yes"
strategy_ids: [book:cross_sectional_momentum, book:state_filtered_momentum]
code: [tools/rotation.py, research.strategies.tactical_allocation:faber_targets, research.strategies.allocators:cross_sectional_momentum]
related: [X3, X2, RK3, RK17, RK7, RK19, C-E2, A5]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Model for ETF rotation

**Concept page** · shared by **5** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #8,435) ·
researched 2026-10-30 · revised 2026-12-03

## At a glance

The title names no method beyond "model", so this page judges the task: rank a defined ETF universe by
momentum, trend or risk and rotate on a fixed schedule, with a defensive asset and a cost model. Rotation with
an absolute-momentum or moving-average filter is the practitioner standard, with long published records of
lower drawdowns at similar returns (Faber 2007, RK17; Antonacci's dual momentum, RK3). It needs daily closes of
the universe and a T-bill series, present for the core ETFs. It is built several ways, all unmeasured:
`tools/rotation.py` (X3 relative strength, X2 defensive rotation, HRP), Faber TAA (C-E2), and the portfolio
book's allocators (`cross_sectional_momentum`, `state_filtered_momentum`, …). Verdict: worth testing; the
caveats are universe and rebalance-day dependence, and lag at turns. (The migrated metadata listed
order-book, tick and options inputs; none applies.)

## What this page covers

The CSV rates every member *low confidence, reconstructed from the title*; the member names ("Optimal Scholarly
ETF Rotation Engine Ver-53" and similar) carry no rule, and with no method named this page researches the task.

## The task and its methods

See [Dual Momentum](../dual-momentum-absolute-relative.md) (RK3), [Cross-Sectional Momentum](../cross-sectional-momentum.md)
(RK7), [Sector Momentum](../sector-momentum-rotation.md) (RK19) and the [10-Month MA filter](../10-month-moving-average-risk-filter.md)
(RK17) for the concrete rules.

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes of the universe | `multi_asset_closes` | rankings (required) | rebalance on past closes | present for core ETFs | Yahoo registry for more (ask first) |
| T-bill rate | `risk_free_rate` | absolute-momentum hurdle | lag a day | present | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) with an absolute filter (`regime_filter`).
* **With the grid:** a rotation sleeve sits beside the TQQQ grid; in X3 each switch liquidates a sleeve.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Relative-strength rotation of grid sleeves | `python -m tools.rotation --mode relative_strength` (X3) | allowed | built, unmeasured |
| Defensive rotation | `--mode defensive` (X2) | allowed | built, unmeasured |
| Portfolio-book rotation | `python -m tools.portfolio_book --allocator cross_sectional_momentum` | allowed; backtest only (roadmap §1) | built, unmeasured |
| Faber TAA | `tactical_allocation.faber_targets` (C-E2) | allowed | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `bond_etfs`, `commodity_etfs` | yes | published (Faber 2007; Antonacci) | in scope |
| `sector_etfs` | yes | published (RK19) | in scope |
| `leveraged_etfs` | via the index's ranking (L15) | mechanism | in scope |

## Evidence

### For

* **Faber (2007)**: 10-month MA filter across asset classes; comparable returns, much lower volatility and
  drawdown (RK17). (Summaries.)
* **Antonacci (2012/2017)**: dual momentum (RK3). (Summary.)

### Against, and what it means here

* Universe and rebalance-day dependence; many variants fitted on the same decades.
* Lag at turns; whipsaw in sideways markets.

### What this repository has measured

Nothing on rotation.

## Evaluation

Not evaluated; see RK3's and RK7's pre-registered `allocator` screens.

## Influence ranking

Unrated.

## Failure modes

1. **Specification luck** in a small universe.
2. **Switch costs** on grid sleeves.

## Related and equivalent algorithms

* [Dual Momentum](../dual-momentum-absolute-relative.md) (RK3), [10-Month MA](../10-month-moving-average-risk-filter.md)
  (RK17), [Cross-Sectional Momentum](../cross-sectional-momentum.md) (RK7), [Sector Momentum](../sector-momentum-rotation.md)
  (RK19).
* X2, X3, C-E2, A5.

## Open questions

* Grid-in-the-leader (X3) or hold-the-leader (portfolio book)?

## References

Full texts could not be opened from the research environment; each item says what was checked. Not
re-searched in the 2026-12-03 revision.

* Faber, M. T. (2007). "A Quantitative Approach to Tactical Asset Allocation." *Journal of Wealth
  Management*. Summaries; see RK17.
* Antonacci, G. (2017). "Risk Premia Harvesting Through Dual Momentum." See RK3.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 8435 | Optimal Scholarly ETF Rotation Engine Ver-53 | Quantum computing / Adiabatic evolution / Stock index rebalancing | 13750 | 12781 | No |
| 8440 | Ensemble Scholarly ETF Rotation Engine Ver-73 | Quantum computing / Adiabatic evolution / Stock index rebalancing | 7758 | 5935 | No |
| 8464 | Optimal Scholarly ETF Rotation Engine Ver-153 | Quantum computing / Adiabatic evolution / Stock index rebalancing | 7761 | 7569 | No |
| 8469 | Ensemble Scholarly ETF Rotation Engine Ver-173 | Quantum computing / Adiabatic evolution / Stock index rebalancing | 13752 | 12783 | No |
| 13834 | Generative Scholarly ETF Rotation Engine MK-56 | Koopman operator / Model predictive control / ETF execution | 13167 | 13686 | No |
