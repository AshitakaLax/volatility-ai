---
name: fractional-order-cointegration-vector-error-correction-neural-network
title: Fractional Order Cointegration Vector Error Correction Neural Network
description: >-
  A fractionally cointegrated VAR (FCVAR) with a neural error-correction term,
  allocating across the cointegrated basket. It is the same entry as RK239: FCVAR is
  established econometrics, the neural variant untested.
kind: algorithm
id: RK340
rank: 340
family: Fractional time series / Neural networks / Cointegration
roles: [relative_value]
inputs: [multi_asset_closes, trained_model, ohlcv_daily]
timeframe: daily
asset_classes: [stock_universe]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.stat_arb:NeuralFCVECM, research.catalog.stat_arb:fcvecm_allocation]
related: [RK239, RK392]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Fractional Order Cointegration Vector Error Correction Neural Network

**Ledger ID RK340** · rank 340 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-28

| | |
|---|---|
| Family | Fractional time series / Neural networks / Cointegration |
| Potential effectiveness rank | 340 (1 = strongest) |
| AI implementability rank | 284 (1 = easiest) |
| Retail advantage rank | 232 (1 = strongest) |
| Fit with this project | ⛔ (no evidence; basket trading) |
| Implemented in volatility-ai | **Research code** in `research.catalog.stat_arb`: `NeuralFCVECM`, `fcvecm_allocation`; tested on synthetic data, not wired into the engine. |
| Related ledger entries | RK239, RK392 |

## In one paragraph

A fractionally cointegrated VAR (FCVAR) with a neural error-correction
term, allocating across the cointegrated basket. It is the same entry as
RK239: FCVAR is established econometrics, the neural variant untested.
The CSV's reference, arXiv 1809.02345, could not be identified.

## Evidence

* **Johansen & Nielsen (2012), *Econometrica* 80(6):** likelihood
  inference for the FCVAR (see RK239). (Standard reference.)
* **No study found** of the neural variant.

## Against, and failure modes

* A neural error-correction term on a few series overfits easily.

## Fit with volatility-ai

Basket trading with short weights (see RK36); out of scope.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Johansen, S., Nielsen, M. Ø. (2012). *Econometrica* 80(6). Not
  re-checked.
