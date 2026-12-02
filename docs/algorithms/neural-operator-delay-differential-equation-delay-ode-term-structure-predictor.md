---
name: neural-operator-delay-differential-equation-delay-ode-term-structure-predictor
title: Neural Operator Delay Differential Equation (Delay-ODE) Term Structure Predictor
description: >-
  Combine neural delay-differential equations with Fourier neural operators to model
  time-lagged propagation across the term structure. I found no study of this for
  interest rates.
kind: algorithm
id: RK287
rank: 287
family: Neural operators / Delay differential equations / Fixed income
roles: [forecaster]
inputs: [rates_curve, macro_releases, trained_model]
timeframe: event
asset_classes: [bond_etfs, index_etfs, commodity_etfs]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.carry_rates:NeuralDelayCurve]
related: [RK224, RK226, RK289]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Neural Operator Delay Differential Equation (Delay-ODE) Term Structure Predictor

**Ledger ID RK287** · rank 287 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27

| | |
|---|---|
| Family | Neural operators / Delay differential equations / Fixed income |
| Potential effectiveness rank | 287 (1 = strongest) |
| AI implementability rank | 310 (1 = easiest) |
| Retail advantage rank | 87 (1 = strongest) |
| Fit with this project | ⛔ (rates forecasting; no evidence) |
| Implemented in volatility-ai | **Research code** in `research.catalog.carry_rates`: `NeuralDelayCurve`; tested on synthetic data, not wired into the engine. |
| Related ledger entries | RK224, RK226, RK289 |

## In one paragraph

Combine neural delay-differential equations with Fourier neural
operators to model time-lagged propagation across the term structure. I
found no study of this for interest rates. The CSV's reference, arXiv
2106.09876, is a general graph anomaly-detection paper ("Anomaly
Detection in Dynamic Graphs via Transformer"), not a finance one.

## Evidence

* **Li et al. (2021), Fourier neural operators, ICLR:** the operator
  class. (Not re-checked.)
* **No term-structure study found.**

## Against, and failure modes

* Heavy model for a low-dimensional, slowly moving curve; simple
  benchmarks are hard to beat (RK226).

## Fit with volatility-ai

Rates forecasting has no direct use for this book.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Li, Z., et al. (2021). Fourier Neural Operator. ICLR. Not re-checked.
