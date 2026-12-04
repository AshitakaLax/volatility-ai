---
name: cointegration-based-pairs-trading
title: Cointegration-Based Pairs Trading
description: >-
  Find two prices whose linear combination is stationary (Engle-Granger), then buy the spread
  when it is unusually low and sell it when unusually high. Out of scope as published (the
  short leg is essential); the long-only form buys the cheap leg as a mean-reversion signal,
  and its relative-value logic survives as ETF rotation. Net returns are thin after costs and
  cointegration breaks in sell-offs. Needs daily closes of both legs.
kind: algorithm
id: RK37
rank: 37
family: Mean reversion / statistical arbitrage
roles: [relative_value, signal]
inputs: [multi_asset_closes]
timeframe: daily
asset_classes: [individual_stocks, stock_universe, sector_etfs, index_etfs, futures, fx]
project_fit: out_of_scope
implemented: research
strategy_ids: []
code: [research.catalog.je_suis_tm:pair_trading_signals, research.strategies.pairs:engle_granger]
related: [Q2, X3, RK33, RK73, RK75]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Cointegration-Based Pairs Trading

**Ledger ID RK37** · rank 37 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Find two prices whose linear combination is stationary (Engle–Granger: regress one on the other,
test the residual for a unit root), then buy the spread when it is unusually low and sell it when
unusually high. Across US equities 1962–2014 the cointegration method earned 85 bp a month before
costs and 33 bp after, and did best in turbulent markets (Rad, Low & Faff 2016). It needs daily
closes of both legs. The short leg is essential, so the published form is out of scope; the
Engle–Granger test, the spread signals (Q2) and a long-only spread signal are research code.
Verdict: out of scope as published; the caveat for any long-only shadow is that without the hedge
it is just a mean-reversion buy on one leg, carrying that leg's market risk.

## The rule

### As published (Engle & Granger 1987; Gatev-style practice)

```
y = a + b x + e (rolling formation window); ADF on e below its critical value -> cointegrated
z = e / std(e); long y / short b x at z < -k, reverse at z > k, exit at 0; drop the pair if cointegration fails
long-only form (this repository): buy the cheap leg at z < -entry, exit at z > exit
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Distance method | smallest sum of squared normalised-price differences | Gatev et al. 2006; Rad et al. 2016 |
| Copula method | dependence via a copula | Rad et al. 2016 |
| Kalman hedge ratio | time-varying b | RK73 |
| OU spread | trade an OU-fitted spread | RK75 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Closes of both legs | `multi_asset_closes` | the regression and z (required) | after the close; act next session | present for ETFs | — |
| Borrow availability | `shorting_data` | the short leg as published | — | missing; out of scope | — |

## How it influences the outcome

* **Channel:** a spread (`relative_value`); long-only, a buy `signal` on the cheap leg.
* **Return / drawdown:** market-neutral as published; long-only, it adds the leg's beta.
* **With the grid:** none built.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Pairs trade | `je_suis_tm.pair_trading_signals`, `pairs.engle_granger` | excluded: short leg | research code |
| Long-only cheap-leg signal | `pairs.spread_long_signal` | allowed | research code |
| Relative-strength rotation | X3, `tools/rotation.py` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `individual_stocks`, `stock_universe` | yes | published (US equities 1962–2014) | short leg out of scope |
| `sector_etfs`, `index_etfs` | partly | mechanism (cointegrated ETF pairs exist) | short leg out of scope |
| `futures`, `fx` | yes | practitioner | out of scope |

## Evidence

### For

* **Engle & Granger (1987)**, *Econometrica* 55(2): the two-step test.
* **Rad, Low & Faff (2016)**, *Quantitative Finance* 16(10): distance, cointegration and copula
  methods earn 91, 85 and 43 bp a month before costs and 38, 33 and 5 bp after; all have
  significant alphas; cointegration is best in turbulent markets. (Abstract.)
* **Krauss (2017)**: survey. (Abstract.)

### Against, and what it means here

* Cointegration breaks; correlations converge in sell-offs.
* Net returns are thin after costs.
* *For this project:* without the short leg there is no spread trade.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated: out of scope as published. A long-only screen of the cheap-leg signal would be a
mean-reversion screen (see RK147), not this rule.

## Influence ranking

Unrated.

## Failure modes

1. **Broken cointegration** after a structural change.
2. **Sell-off convergence** of both legs.

## Related and equivalent algorithms

* [Kalman Filter Dynamic Hedge Pairs](kalman-filter-dynamic-hedge-pairs.md) (RK73) and
  [Ornstein-Uhlenbeck Spread Trading](ornstein-uhlenbeck-spread-trading.md) (RK75): variants.
* [Market-Neutral Residual Mean Reversion](market-neutral-residual-mean-reversion.md) (RK33):
  factor residuals instead of a pair.
* Q2 (quant-trading's pair trading), X3 (rotation).

## Open questions

* None until a short leg is allowed (roadmap §11).

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Engle, R. F., Granger, C. W. J. (1987). "Co-integration and Error Correction." *Econometrica*
  55(2), 251–276. Not re-checked.
* Rad, H., Low, R. K. Y., Faff, R. (2016). *Quantitative Finance* 16(10), 1541–1558. Abstract.
* Krauss, C. (2017). *Journal of Economic Surveys* 31(2), 513–545. Abstract.
* This repository: ledger Q2, X3; `research/catalog/je_suis_tm.py`; `research/strategies/pairs.py`.
