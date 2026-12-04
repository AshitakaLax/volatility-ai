---
name: commodity-futures-roll-yield
title: Commodity Futures Roll Yield
description: >-
  Rank commodity futures by the slope of their curve and hold the backwardated ones (positive
  roll yield), avoiding or shorting steep contango; the commodity leg of carry. Out of scope
  as published (futures, shorts); reach for its long-only shadow only when choosing a
  roll-optimised commodity ETF as an inflation hedge, never as a crash hedge. The average
  single commodity earned about zero. Needs futures curves, which the repository lacks.
kind: algorithm
id: RK32
rank: 32
family: Commodity / carry
roles: [allocator, relative_value]
inputs: [futures_curve]
timeframe: monthly
asset_classes: [futures, commodity_etfs]
project_fit: out_of_scope
implemented: research
strategy_ids: []
code: [research.catalog.carry_rates:roll_yield, research.catalog.carry_rates:basis_factor]
related: [RK28, RK41, RK1]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Commodity Futures Roll Yield

**Ledger ID RK32** · rank 32 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Rank commodity futures by the slope of their curve and hold those in backwardation (rolling
into a cheaper contract earns a positive roll yield), avoiding or shorting those in steep
contango. It is the commodity leg of carry; the theory of storage explains it (backwardation
signals scarce inventories, which go with high risk premia). Erb & Harvey's warning applies:
the average individual commodity future earned about nothing; returns came from diversification,
rebalancing and term-structure selection. It needs futures curves, which the repository lacks
and the owner's rules exclude; the roll-yield and basis-factor code is research only. Verdict:
out of scope; the in-scope shadow is a roll-optimised long-only commodity ETF as an inflation
hedge (RK41), which fell with stocks in 2008 and March 2020.

## The rule

### As published (Erb & Harvey 2006; Szymanowska et al. 2014)

```
roll yield_i = log(F_near / F_next) x (12 / months between contracts)
monthly: long the top third by roll yield, short the bottom third; or long-only top third
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Basis factor | one high-minus-low basis portfolio | Szymanowska et al. 2014 |
| Momentum + term structure | double sort | ledger RK8 (out of scope, ledger only) |
| Roll-optimised ETF | the fund chooses the contract with the best roll | product design |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Futures curves | `futures_curve` | roll yield (required) | settlement prices, act next session | missing | a futures data vendor (roadmap §13; out of scope) |
| Commodity ETF closes | `ohlcv_daily` | the long-only shadow | after the close | present (GLD); others via the registry | ask first |

## How it influences the outcome

* **Channel:** cross-asset weights across commodities (`allocator`), long/short as published
  (`relative_value`).
* **With this project:** none; at most the choice of commodity ETF in an inflation sleeve.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long/short futures carry | `carry_rates.roll_yield`, `basis_factor` | excluded: futures, shorts | research code |
| Roll-optimised commodity ETF as an inflation leg | in `inflation_rotation` (RK41)'s universe | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `futures` | yes | published (Erb & Harvey 2006; Gorton et al. 2013; Szymanowska et al. 2014) | out of scope |
| `commodity_etfs` | partly | mechanism (roll-optimised funds embed the choice) | in scope; contango drag on plain futures ETFs |

## Evidence

### For

* **Erb & Harvey (2006)**, *FAJ* 62(2): the average single commodity future's excess return was
  about zero; rebalanced portfolios can be equity-like; term structure has been rewarded.
  (Abstract.)
* **Gorton, Hayashi & Rouwenhorst (2013)**: risk premia track inventories; the basis signals them.
  (Abstract.)
* **Szymanowska et al. (2014)**, *Journal of Finance* 69(1): basis-sorted portfolios earn spot
  premia of 5–14% a year and term premia of 1–3%. (Abstract.)

### Against, and what it means here

* Backwardation alone does not guarantee returns; curve definitions and roll schedules vary.
* Long-only commodity funds lagged for most of 2011–2020. *For this project:* not a TQQQ
  diversifier in crashes.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated: out of scope, and `futures_curve` is missing.

## Influence ranking

Unrated.

## Failure modes

1. **Curve shifts** that flip backwardation to contango in weeks.
2. **Crash correlation:** commodities fell with equities in 2008 and 2020.

## Related and equivalent algorithms

* [Fixed-Income Carry and Roll-Down](fixed-income-carry-and-roll-down.md) (RK28): carry on bonds.
* [Inflation-Regime Asset Rotation](inflation-regime-asset-rotation.md) (RK41): where a commodity
  ETF could sit.
* [Time-Series Momentum](time-series-momentum-tsmom.md) (RK1): commodities' other documented signal.

## Open questions

* None for this project until the rules change (roadmap §13).

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Erb, C. B., Harvey, C. R. (2006). "The Strategic and Tactical Value of Commodity Futures."
  *Financial Analysts Journal* 62(2). NBER w11222. Abstract.
* Gorton, G. B., Hayashi, F., Rouwenhorst, K. G. (2013). *Review of Finance* 17(1), 35–105.
  Abstract.
* Szymanowska, M., de Roon, F., Nijman, T., van den Goorbergh, R. (2014). "An Anatomy of
  Commodity Futures Risk Premia." *Journal of Finance* 69(1), 453–482. Abstract.
* The CSV's own references: QuantConnect strategy library; MOP (2012).
