---
name: dynamical-systems-geometric-approach-to-factor-risk-parity-allocation
title: Dynamical-systems/geometric approach to factor risk-parity allocation
description: >-
  Equalise factor risk with dynamical-systems or differential-geometric models of the
  factor covariance. Factor risk parity itself is established (Roncalli and Weisang); I
  found no study applying this method to it.
kind: concept
rank: 432
family: Factor risk-parity allocation
roles: [allocator]
inputs: [macro_releases, multi_asset_closes, ohlcv_daily, positioning]
timeframe: daily
asset_classes: [stock_universe, index_etfs, bond_etfs, commodity_etfs, individual_stocks, sector_etfs]
project_fit: not_useful
implemented: research
strategy_ids: []
code: []
related: [RK61, A5, RK60]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Dynamical-systems/geometric approach to factor risk-parity allocation

**Concept page** · shared by **11** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(2 of them in ranks 426–700; best-ranked member #432) ·
researched 2026-10-29

| | |
|---|---|
| Task | Factor risk-parity allocation |
| Method | Dynamical-systems / geometric methods |
| Fit with this project | ⛔ (no evidence) |
| Implemented in volatility-ai | **Research code** in `research.catalog.concepts`: `geodesic_factor_risk_parity`; tested on synthetic data, not wired into the engine. Related code already here: No factor risk parity; HRP is built (`hrp.hrp_weights`, A5) and minimum variance is research code (Q13). |
| Evidence | Unable to find more details (no study of this method on this task) |
| Related ledger entries | RK61, A5, RK60 |

## What this page covers

The CSV rates every member *Low confidence — reconstructed from the
algorithm title; executable rules and source support are not
established.* The member names (for example "Hamiltonian Scholarly
Factor Risk Parity Framework Ref-385") combine a method word,
"Scholarly", a task and a serial number, and the rows' references are
software libraries or papers the CSV's own review calls unrelated. There
is no specific algorithm behind each name to research, so this page
researches what the members share: the task, done with the method.

## In one paragraph

Equalise factor risk with dynamical-systems or differential-geometric
models of the factor covariance. Factor risk parity itself is
established (Roncalli and Weisang); I found no study applying this
method to it.

## The CSV's description

Proposed dynamical-systems/geometric approach to factor risk-parity
allocation: Estimate factor volatility and dependence, then choose
portfolio weights so risk contributions align with a target risk budget.
This is a concept-level interpretation of the title, not a complete
trading specification: the exact model inputs/target, calibration,
entry/exit or rebalance rules, and position sizing are not fully defined
here.

## Evidence

* **Roncalli & Weisang (2016), "Risk parity portfolios with risk
  factors," *Quantitative Finance* 16(3), 377–388:** decompose portfolio
  risk into factor contributions and equalise those instead of asset
  contributions; applied to a pension fund's strategic allocation. Later
  work notes the factor version can lack a unique solution and is
  unstable as asset-factor loadings drift. (Abstract and citing papers.)
* **Meucci (2009), "Managing diversification," *Risk*:** the effective
  number of uncorrelated bets as a diversification measure, the basis of
  factor risk budgeting. (Standard reference; not re-checked here.)
* **Asness, Frazzini & Pedersen (2012), "Leverage aversion and risk
  parity," *Financial Analysts Journal*:** risk parity's historical edge
  relies on leverage (see RK61). (Standard reference.)

## Against, and failure modes

* Factor risk parity needs a factor model whose loadings drift;
  solutions can be non-unique.
* Unlevered risk parity is a low-volatility bond-heavy portfolio; its
  historical edge came with leverage (RK61).

## Fit with volatility-ai

An allocator for a multi-asset book; the engine trades one symbol and
the allocator in ledger §11 is not built. HRP (A5) is the built
allocator, and equal-risk-contribution is not (RK61). Factor risk parity
adds a factor model on top, which a book of a few ETFs does not need.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Roncalli, T., Weisang, G. (2016). "Risk parity portfolios with risk
  factors." *Quantitative Finance* 16(3), 377–388. Abstract.
* Meucci, A. (2009). "Managing diversification." *Risk*. Not re-checked.
* Asness, C., Frazzini, A., Pedersen, L. H. (2012). *Financial Analysts
  Journal* 68(1). Standard reference.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 432 | Hamiltonian Scholarly Factor Risk Parity Framework Ref-385 | Rough path theory / Tensor signatures / Stock trend forecasting | 2152 | 3105 | No |
| 438 | Hamiltonian Scholarly Factor Risk Parity Framework Ref-865 | Rough path theory / Tensor signatures / Stock trend forecasting | 2184 | 3222 | No |
| 884 | Hamiltonian Scholarly Factor Risk Parity Framework Ref-97 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 5829 | 11299 | No |
| 894 | Hamiltonian Scholarly Factor Risk Parity Framework Ref-577 | Wavelet transforms / Multi-resolution filtering / Statistical arbitrage stocks | 5854 | 11320 | No |
| 1723 | Hamiltonian Scholarly Factor Risk Parity Framework Ref-1 | Graph attention / Sector contagion / Stock baskets | 702 | 1006 | No |
| 1778 | Hamiltonian Scholarly Factor Risk Parity Framework Ref-481 | Graph attention / Sector contagion / Stock baskets | 718 | 1041 | No |
| 1833 | Hamiltonian Scholarly Factor Risk Parity Framework Ref-961 | Graph attention / Sector contagion / Stock baskets | 734 | 1076 | No |
| 3803 | Hamiltonian Scholarly Factor Risk Parity Framework Ref-193 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 7787 | 5969 | No |
| 3822 | Hamiltonian Scholarly Factor Risk Parity Framework Ref-289 | Geometric deep learning / Riemannian metrics / Stock risk parity | 8258 | 3081 | No |
| 3889 | Hamiltonian Scholarly Factor Risk Parity Framework Ref-673 | Quantum annealing / QUBO combinatorial / Stock index rebalancing | 7804 | 5989 | No |
| 3908 | Hamiltonian Scholarly Factor Risk Parity Framework Ref-769 | Geometric deep learning / Riemannian metrics / Stock risk parity | 8299 | 3198 | No |
