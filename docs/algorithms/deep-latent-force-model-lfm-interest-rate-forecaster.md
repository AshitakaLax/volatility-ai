---
name: deep-latent-force-model-lfm-interest-rate-forecaster
title: Deep Latent Force Model (LFM) Interest Rate Forecaster
description: >-
  Latent force models put Gaussian-process priors on the unobserved drivers of a
  differential-equation model; here they would drive a term-structure model's latent
  macro factors. The method comes from machine learning (Álvarez, Luengo and Lawrence);
  I found no interest-rate application.
kind: algorithm
id: RK224
rank: 224
family: Gaussian processes / Differential equations / Fixed income
roles: [forecaster]
inputs: [rates_curve, macro_releases]
timeframe: daily
asset_classes: [bond_etfs]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.carry_rates:LatentForceGP]
related: [RK226, RK287]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Deep Latent Force Model (LFM) Interest Rate Forecaster

**Ledger ID RK224** · rank 224 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27

| | |
|---|---|
| Family | Gaussian processes / Differential equations / Fixed income |
| Potential effectiveness rank | 224 (1 = strongest) |
| AI implementability rank | 161 (1 = easiest) |
| Retail advantage rank | 86 (1 = strongest) |
| Fit with this project | ⛔ (rates forecasting; no evidence) |
| Implemented in volatility-ai | **Research code** in `research.catalog.carry_rates`: `LatentForceGP`; tested on synthetic data, not wired into the engine. |
| Related ledger entries | RK226, RK287 |

## In one paragraph

Latent force models put Gaussian-process priors on the unobserved
drivers of a differential-equation model; here they would drive a
term-structure model's latent macro factors. The method comes from
machine learning (Álvarez, Luengo and Lawrence); I found no
interest-rate application. The CSV's reference, arXiv 1802.04321, could
not be identified.

## Evidence

* **Álvarez, Luengo & Lawrence (2009), "Latent force models," AISTATS:**
  the method. (Standard reference; not re-checked here.)
* **No interest-rate study found.**

## Against, and failure modes

* A structural prior adds assumptions; yield-curve forecasting rarely
  beats simple benchmarks (see RK226).

## Fit with volatility-ai

Rates forecasting has no direct use for this book. Not a candidate.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Álvarez, M., Luengo, D., Lawrence, N. D. (2009). "Latent Force
  Models." AISTATS. Not re-checked.
