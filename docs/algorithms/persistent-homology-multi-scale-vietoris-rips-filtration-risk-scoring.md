---
name: persistent-homology-multi-scale-vietoris-rips-filtration-risk-scoring
title: Persistent Homology Multi-Scale Vietoris-Rips Filtration Risk Scoring
description: >-
  Turn multi-scale Vietoris–Rips filtrations of rolling correlation matrices into a
  single fragility score. The core evidence is Gidea and Katz (2018): landscape norms of
  four US indices' returns grew before the dot-com and Lehman crashes.
kind: algorithm
id: RK268
rank: 268
family: Topological data analysis / Risk management
roles: [entry_gate, risk_overlay]
inputs: [multi_asset_closes, ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, bond_etfs, commodity_etfs]
project_fit: candidate
implemented: "yes"
strategy_ids: [rk268_tda_rips]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:RipsScoreGate, research.catalog.topology:multiscale_rips_score, research.catalog.topology:rips_persistence]
related: [RK254, RK255, RK262, RK269]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Persistent Homology Multi-Scale Vietoris-Rips Filtration Risk Scoring

**Ledger ID RK268** · rank 268 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27

| | |
|---|---|
| Family | Topological data analysis / Risk management |
| Potential effectiveness rank | 268 (1 = strongest) |
| AI implementability rank | 123 (1 = easiest) |
| Retail advantage rank | 204 (1 = strongest) |
| Fit with this project | ⏳ as a regime input (crash early warning) |
| Implemented in volatility-ai | **Yes.** Its own strategy id, `rk268_tda_rips`, selectable for backtests: `LibrarySizing` (`research/strategies/library_sizing.py`) with `signal=tda_rips`, component `RipsScoreGate`. Tune it with `signal_params`. Unmeasured. Before this change: **Research code** in `research.catalog.topology`: `multiscale_rips_score`, `rips_persistence`; tested on synthetic data, not wired into the engine. |
| Related ledger entries | RK254, RK255, RK262, RK269 |

## In one paragraph

Turn multi-scale Vietoris–Rips filtrations of rolling correlation
matrices into a single fragility score. The core evidence is Gidea and
Katz (2018): landscape norms of four US indices' returns grew before the
dot-com and Lehman crashes. That is two events, in sample. The CSV's
reference (arXiv 1904.04044) is a set of pure-mathematics lecture notes
on persistence ("Topological Persistence in Geometry and Analysis"), not
a finance study.

## Evidence

* **Gidea & Katz (2018), "Topological data analysis of financial time
  series: Landscapes of crashes," *Physica A* 491, 820–834:**
  sliding-window point clouds of daily log-returns of the S&P 500, DJIA,
  Nasdaq and Russell 2000; the Lp-norms of persistence landscapes grow
  before the primary peak of a crash, and their low-frequency spectral
  density rises for about 250 trading days before the March 2000 dot-com
  peak and the Lehman bankruptcy. Two crashes, in sample, no
  out-of-sample test in the abstract. (Abstract.)

## Against, and failure modes

* Two crashes are not a test; window, embedding and threshold choices
  are free parameters.
* Topological features of returns move with volatility and correlation,
  which simpler measures already track.

## Fit with volatility-ai

As a crash early-warning input to the regime it would fit (it never
trades by itself). The evidence is two crashes, in sample; the NATR
regime already reacts to rising volatility within days.

## How to test it here

Compute persistence-landscape Lp-norms on a trailing window of daily
QQQ, SPY, IWM and DIA returns (giotto-tda or ripser), causally, and
check whether their rise leads the NATR regime's turbulent flag in 2000,
2008, 2020 and 2022, with the threshold fixed before looking.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Gidea, M., Katz, Y. (2018). *Physica A* 491, 820–834.
  <https://arxiv.org/abs/1703.04385>. Abstract.
* The CSV's references: giotto-tda; arXiv 1904.04044 (persistence
  lecture notes; not finance).
