---
name: physics-informed-neural-network-pinn-burgers-volatility-model
title: Physics-Informed Neural Network (PINN) Burgers Volatility Model
description: >-
  Model volatility as the solution of the Burgers equation and fit it with a
  physics-informed network trained on the equation's residual. PINNs are established,
  and the Burgers equation is one of their textbook examples; I found no reason or study
  for volatility to follow it.
kind: algorithm
id: RK374
rank: 374
family: Physics-Informed Deep Learning / Derivatives
roles: [signal]
inputs: [quotes_l1, options_chain, benchmark_closes, realized_volatility, trained_model]
timeframe: daily
asset_classes: [options]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.derivatives:fit_pinn, research.catalog.derivatives:burgers_residual]
related: [RK302, RK350]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Physics-Informed Neural Network (PINN) Burgers Volatility Model

**Ledger ID RK374** · rank 374 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-28

| | |
|---|---|
| Family | Physics-Informed Deep Learning / Derivatives |
| Potential effectiveness rank | 374 (1 = strongest) |
| AI implementability rank | 216 (1 = easiest) |
| Retail advantage rank | 270 (1 = strongest) |
| Fit with this project | ⛔ (no evidence) |
| Implemented in volatility-ai | **Research code** in `research.catalog.derivatives`: `fit_pinn`, `burgers_residual`; tested on synthetic data, not wired into the engine. |
| Related ledger entries | RK302, RK350 |

## In one paragraph

Model volatility as the solution of the Burgers equation and fit it with
a physics-informed network trained on the equation's residual. PINNs are
established, and the Burgers equation is one of their textbook examples;
I found no reason or study for volatility to follow it.

## Evidence

* **Raissi, Perdikaris & Karniadakis (2019), physics-informed neural
  networks, *Journal of Computational Physics* 378 (arXiv 1711.10561,
  the CSV's reference for RK374):** networks trained to satisfy a PDE's
  residual; the Burgers and Schrödinger equations are among the paper's
  own examples. (Standard reference.)
* **No volatility study found.**

## Against, and failure modes

* No economic mechanism makes volatility obey the Burgers equation.

## Fit with volatility-ai

No mechanism and no evidence. Not a candidate.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Raissi, M., Perdikaris, P., Karniadakis, G. E. (2019). *Journal of
  Computational Physics* 378. <https://arxiv.org/abs/1711.10561>.
