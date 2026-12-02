---
name: koopman-operator-model-predictive-control-portfolio-rebalancing
title: Koopman Operator Model Predictive Control Portfolio Rebalancing
description: >-
  Linearise multi-asset dynamics with a Koopman dictionary and plan multi-period
  rebalancing under turnover limits with MPC. The Koopman/MPC entries in the list have
  no trading evidence (RK201, RK206); the nearest finance paper tuned its DMD windows in
  sample.
kind: algorithm
id: RK415
rank: 415
family: Operator theory / Model predictive control / Portfolio rebalancing
roles: [sizer, allocator, forecaster]
inputs: [multi_asset_closes, ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, bond_etfs, commodity_etfs]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.koopman:koopman_mpc_allocation]
related: [RK206, RK409]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Koopman Operator Model Predictive Control Portfolio Rebalancing

**Ledger ID RK415** · rank 415 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-29

| | |
|---|---|
| Family | Operator theory / Model predictive control / Portfolio rebalancing |
| Potential effectiveness rank | 415 (1 = strongest) |
| AI implementability rank | 122 (1 = easiest) |
| Retail advantage rank | 202 (1 = strongest) |
| Fit with this project | ⛔ (no evidence) |
| Implemented in volatility-ai | **Research code** in `research.catalog.koopman`: `koopman_mpc_allocation`; tested on synthetic data, not wired into the engine. |
| Related ledger entries | RK206, RK409 |

## In one paragraph

Linearise multi-asset dynamics with a Koopman dictionary and plan
multi-period rebalancing under turnover limits with MPC. The Koopman/MPC
entries in the list have no trading evidence (RK201, RK206); the nearest
finance paper tuned its DMD windows in sample. The CSV's reference,
arXiv 2004.05678, is a mathematical-physics paper ("Stable polynomials
and crystalline measures"), unrelated to trading.

## Evidence

* **Mann & Kutz (2016), *Quantitative Finance* 16(11):** DMD trading
  whose windows were tuned on in-sample "hot spots"; the nearest finance
  evidence for Koopman methods (see RK219). (Abstract.)
* **No study found** of this application.

## Against, and failure modes

* A finite Koopman dictionary linearises only approximately; MPC on weak
  forecasts optimises noise.

## Fit with volatility-ai

An allocator for a multi-asset book; the engine trades one symbol and
the allocator in ledger §11 is not built. Without published evidence, it
is not a candidate.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Mann, J., Kutz, J. N. (2016). *Quantitative Finance* 16(11),
  1643–1655. <https://arxiv.org/abs/1508.04487>. Abstract.
