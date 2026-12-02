---
name: conditional-wasserstein-gan-gp-yield-curve-synthesizer
title: Conditional Wasserstein GAN-GP Yield Curve Synthesizer
description: >-
  Generate yield-curve scenarios conditioned on the current curve with a Wasserstein GAN
  with gradient penalty. A comparison on historical US yield curves found historical
  simulation, GARCH and a conditional Wasserstein GAN the best performers, so the GAN
  matched simple methods rather than beating them.
kind: algorithm
id: RK383
rank: 383
family: Generative Machine Learning / Fixed Income
roles: [forecaster]
inputs: [rates_curve, macro_releases]
timeframe: daily
asset_classes: [bond_etfs]
project_fit: out_of_scope
implemented: research
strategy_ids: []
code: [research.catalog.generative:ConditionalWGANGP]
related: [RK226, RK349]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Conditional Wasserstein GAN-GP Yield Curve Synthesizer

**Ledger ID RK383** · rank 383 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-28

| | |
|---|---|
| Family | Generative Machine Learning / Fixed Income |
| Potential effectiveness rank | 383 (1 = strongest) |
| AI implementability rank | 334 (1 = easiest) |
| Retail advantage rank | 273 (1 = strongest) |
| Fit with this project | ⛔ (rates scenarios; no use here) |
| Implemented in volatility-ai | **Research code** in `research.catalog.generative`: `ConditionalWGANGP`; tested on synthetic data, not wired into the engine. |
| Related ledger entries | RK226, RK349 |

## In one paragraph

Generate yield-curve scenarios conditioned on the current curve with a
Wasserstein GAN with gradient penalty. A comparison on historical US
yield curves found historical simulation, GARCH and a conditional
Wasserstein GAN the best performers, so the GAN matched simple methods
rather than beating them. The CSV's reference, arXiv 2003.02345, could
not be identified.

## Evidence

* **Gulrajani et al. (2017), "Improved Training of Wasserstein GANs":**
  the gradient penalty. (Standard reference.)
* **Guo (2024, arXiv 2401.10370):** deep generative models for
  conditional time series on historical USD yield curves and GARCH/CIR
  simulations; historical simulation, GARCH and conditional WGAN are the
  top performers. (Abstract.)

## Against, and failure modes

* Matches historical simulation at much higher cost.

## Fit with volatility-ai

Rates scenarios have no direct use for this book.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Gulrajani, I., et al. (2017). "Improved Training of Wasserstein GANs."
  NeurIPS.
* Guo, S. (2024). <https://arxiv.org/abs/2401.10370>. Abstract.
