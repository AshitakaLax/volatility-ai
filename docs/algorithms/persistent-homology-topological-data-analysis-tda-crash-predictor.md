---
name: persistent-homology-topological-data-analysis-tda-crash-predictor
title: Persistent Homology Topological Data Analysis (TDA) Crash Predictor
description: >-
  Build Vietoris-Rips complexes from rolling multi-asset return point clouds and track
  persistence landscapes as a crash warning; landscape norms of four US indices rose before the
  2000 and 2008 crashes, in sample. Reach for it as an early-warning input to the regime, built
  as a grid gate (`rk254_tda_level`). Two crashes are not a test, window and threshold are free
  choices, and topological features largely track volatility and correlation. Needs daily
  closes of several indices.
kind: algorithm
id: RK254
rank: 254
family: Topological data analysis
roles: [regime_filter, entry_gate, forecaster]
inputs: [multi_asset_closes]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, crypto]
project_fit: candidate
implemented: "yes"
strategy_ids: [rk254_tda_level]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:LandscapeGate, research.catalog.topology:landscape_norm_series, research.catalog.topology:stress_alert, research.catalog.topology:tda_exposure]
related: [RK255, RK268, RK269, N5, RK102]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Persistent Homology Topological Data Analysis (TDA) Crash Predictor

**Ledger ID RK254** · rank 254 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Build Vietoris–Rips complexes from rolling multi-asset point clouds and track persistence diagrams as a crash
warning. The core evidence is Gidea & Katz (2018): Lp-norms of persistence landscapes of four US indices'
returns grew before the dot-com and Lehman crashes. That is two events, in sample. It needs daily closes of
several indices (QQQ, SPY, IWM present; DIA via the registry). It is built as the grid gate `rk254_tda_level`
(`LandscapeGate` over `topology.landscape_norm_series`, `stress_alert`, `tda_exposure`), unmeasured. Verdict:
candidate as a regime input; the caveat is that topological features of returns move with volatility and
correlation, which the NATR regime already reacts to within days. The CSV's reference (arXiv 1904.04044) is
pure-mathematics lecture notes, not a finance study.

## The rule

### As published (Gidea & Katz 2018)

```text
point cloud at t: the last w days of (r_SPX, r_DJIA, r_NDX, r_RUT) as points in R^4 (w = 50)
persistence diagram of the Vietoris-Rips filtration -> persistence landscape -> Lp norm L_t
warning: L_t (or its low-frequency spectral density over ~250 days) rising above a threshold
gate here: pause grid buys while the landscape norm is above its trailing percentile
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Landscape variance | variance of the norm | RK255 |
| Multi-scale Rips risk score | several windows | RK268 |
| Betti-0 contagion clustering | connected components | RK269 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes of several indices | `multi_asset_closes` | the point cloud (required) | trailing window of completed sessions | present (QQQ SPY IWM); DIA via registry | ask before fetching |

## How it influences the outcome

* **Channel:** a stress `forecaster` driving buy permission or the regime.
* **With the grid:** pauses buying when the market's return geometry spreads out; never sells as a gate.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk254_tda_level` | allowed | built, unmeasured |
| Regime input | `topology.tda_exposure` | allowed | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | two crashes, in sample | published (Gidea & Katz 2018) | in scope |
| `leveraged_etfs` | via the indices | mechanism | in scope |
| `crypto` | reported in later work | not checked | out of scope |

## Evidence

### For

* **Gidea & Katz (2018)**, *Physica A* 491: landscape Lp-norms grow before crash peaks; their low-frequency
  spectral density rises for about 250 days before March 2000 and Lehman. (Abstract.)

### Against, and what it means here

* Two crashes, in sample; free window, embedding and threshold.
* Overlaps volatility and correlation measures.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; data present. Pre-register `exposure` mode, decision = 1 while the 50-day landscape norm
of (QQQ, SPY, IWM) returns is below its trailing 90th percentile, on the core spread; then check whether its
rise leads the NATR flag in 2008, 2020 and 2022.

## Influence ranking

Unrated.

## Failure modes

1. **Volatility in disguise.**
2. **Threshold mining** on two events.

## Related and equivalent algorithms

* [TDA Landscape Crisis Predictor](persistent-homology-topological-landscape-crisis-predictor.md) (RK255),
  [Multi-Scale Rips Risk Scoring](persistent-homology-multi-scale-vietoris-rips-filtration-risk-scoring.md)
  (RK268), [Betti-0 Contagion Clustering](persistent-homology-betti-0-multiscale-filtration-contagion-clustering.md)
  (RK269): the TDA family.
* N5 (NATR), [HMM Regime](hidden-markov-model-regime-switching.md) (RK102).

## Open questions

* Does the landscape norm lead NATR's turbulent flag in any crash the paper did not study?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Gidea, M., Katz, Y. (2018). "Topological data analysis of financial time series: Landscapes of crashes."
  *Physica A* 491, 820–834. <https://arxiv.org/abs/1703.04385>. Abstract.
* The CSV's references: giotto-tda; arXiv 1904.04044 (persistence lecture notes; not finance).
