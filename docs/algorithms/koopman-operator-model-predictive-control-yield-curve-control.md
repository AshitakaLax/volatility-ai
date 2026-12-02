---
name: koopman-operator-model-predictive-control-yield-curve-control
title: Koopman Operator Model Predictive Control Yield Curve Control
description: >-
  Linearise yield-curve dynamics with a Koopman dictionary and plan bond positions with
  MPC. The Koopman/MPC entries in the list have no trading evidence (RK201, RK206); the
  nearest finance paper tuned its DMD windows in sample.
kind: algorithm
id: RK417
rank: 417
family: Operator theory / Model predictive control / Fixed income
roles: [forecaster]
inputs: [rates_curve, macro_releases]
timeframe: daily
asset_classes: [bond_etfs, index_etfs, commodity_etfs]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.koopman:koopman_curve_control]
related: [RK226, RK323]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Koopman Operator Model Predictive Control Yield Curve Control

**Ledger ID RK417** · rank 417 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-29

| | |
|---|---|
| Family | Operator theory / Model predictive control / Fixed income |
| Potential effectiveness rank | 417 (1 = strongest) |
| AI implementability rank | 272 (1 = easiest) |
| Retail advantage rank | 214 (1 = strongest) |
| Fit with this project | ⛔ (no evidence) |
| Implemented in volatility-ai | **Research code** in `research.catalog.koopman`: `koopman_curve_control`; tested on synthetic data, not wired into the engine. |
| Related ledger entries | RK226, RK323 |

## In one paragraph

Linearise yield-curve dynamics with a Koopman dictionary and plan bond
positions with MPC. The Koopman/MPC entries in the list have no trading
evidence (RK201, RK206); the nearest finance paper tuned its DMD windows
in sample. The CSV's reference, arXiv 2004.05678, is a
mathematical-physics paper ("Stable polynomials and crystalline
measures"), unrelated to trading.

## Evidence

* **Mann & Kutz (2016), *Quantitative Finance* 16(11):** DMD trading
  whose windows were tuned on in-sample "hot spots"; the nearest finance
  evidence for Koopman methods (see RK219). (Abstract.)
* **No study found** of this application.

## Against, and failure modes

* A finite Koopman dictionary linearises only approximately; MPC on weak
  forecasts optimises noise.

## Fit with volatility-ai

Rates trading has no direct use for this book.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Mann, J., Kutz, J. N. (2016). *Quantitative Finance* 16(11),
  1643–1655. <https://arxiv.org/abs/1508.04487>. Abstract.
