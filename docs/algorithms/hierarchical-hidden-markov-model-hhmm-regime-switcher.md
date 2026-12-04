---
name: hierarchical-hidden-markov-model-hhmm-regime-switcher
title: Hierarchical Hidden Markov Model (HHMM) Regime Switcher
description: >-
  A two-layer hidden Markov model: bull or bear on top, high or low volatility within each.
  Reach for it only after the flat HMM (RK102) earns its place: the top level could gate the
  regime exit and the lower level the lot size (`rk106_hhmm`). It separates long trends from
  short swings on the DAX and S&P 500 but has no trading results, twice the parameters, and few
  bull/bear switches to judge it on. Needs daily bars.
kind: algorithm
id: RK106
rank: 106
family: Regime / statistical
roles: [regime_filter, entry_gate, forecaster]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: candidate
implemented: "yes"
strategy_ids: [rk106_hhmm]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:HmmRegimeGate, research.strategies.regime_models:GaussianHMM]
related: [RK102, RK104, N5]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Hierarchical Hidden Markov Model (HHMM) Regime Switcher

**Ledger ID RK106** · rank 106 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

A two-layer HMM: the top level classifies bull and bear markets, a sub-level high and low volatility
within each. Oelschläger & Adam (2023) show the hierarchy separates long trends from short swings on the
DAX and S&P 500 better than a flat HMM; they report state detection, not trading returns. It needs daily
bars. It is built as the grid gate `rk106_hhmm` (`HmmRegimeGate` with `signal=hhmm` over
`regime_models.GaussianHMM`), unmeasured. Verdict: candidate, second in line after RK102; the caveat is
twice the parameters on the same short history, and a top level that changes so rarely that few
out-of-sample switches exist to judge it.

## The rule

### As published (Oelschläger & Adam 2023)

```
coarse chain: S_t in {bull, bear} on monthly-scale observations
fine chain:   s_t in {low vol, high vol} within the current coarse state, on daily returns
filter both causally; gate the regime exit on the coarse state, lot size on the fine state
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Flat HMM | one layer | RK102 |
| Changepoint | novel rather than recurring states | RK104 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily bars | `ohlcv_daily` | both layers (required) | completed sessions | present | — |

## How it influences the outcome

* **Channel:** regime (`regime_filter`) and buy permission (`entry_gate`); states are `forecaster`
  outputs.
* **With the grid:** the coarse bear state as a re-entry permission resembles Ultimate's bear filter (L12).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk106_hhmm` | allowed | built, unmeasured |
| Coarse state as a re-entry permission | Ultimate's bear filter replaced by the HHMM bear state | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | state detection, yes | published (DAX, S&P 500) | trading value unknown |
| `leveraged_etfs` | mechanism | in scope; take states from QQQ (L15) |

## Evidence

### For

* **Oelschläger & Adam (2023)**, *Statistical Modelling* (arXiv 2007.14874): a hierarchical HMM identifies
  bearish and bullish phases of the DAX and S&P 500 with distinct return and volatility; R package fHMM.
  (Abstract.)

### Against, and what it means here

* No trading results; twice the parameters; few top-level switches.
* Tayal's Waterloo thesis on dynamic Bayesian networks was seen only in outline.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; screen after RK102, with the same protocol, to see whether the hierarchy adds anything.

## Influence ranking

Unrated.

## Failure modes

1. **Overfitting** a hierarchy on one decade.
2. **Rare top-level switches** leave the evaluation underpowered.

## Related and equivalent algorithms

* [HMM Regime Switching](hidden-markov-model-regime-switching.md) (RK102): the flat model.
* [Bayesian Online Changepoint](bayesian-online-changepoint-regime-gate.md) (RK104).
* N5 (NATR regime).

## Open questions

* Does the coarse bear state beat Ultimate's 50%-of-high bear filter outside 2022?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Oelschläger, L., Adam, T. (2023). "Detecting bearish and bullish markets in financial time series using
  hierarchical hidden Markov models." *Statistical Modelling*. <https://arxiv.org/abs/2007.14874>.
  Abstract.
* Tayal, A. "Regime Switching and Technical Trading with Dynamic Bayesian Networks in High-Frequency
  Stock Markets." University of Waterloo thesis. Outline only.
