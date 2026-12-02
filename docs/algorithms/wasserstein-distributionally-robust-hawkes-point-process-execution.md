---
name: wasserstein-distributionally-robust-hawkes-point-process-execution
title: Wasserstein Distributionally Robust Hawkes Point Process Execution
description: >-
  Optimise execution against the worst Hawkes order-flow model within a Wasserstein
  ball. Robust execution with model uncertainty has a literature, and Wasserstein
  robustness has portfolio results (RK225); I found no Wasserstein-robust execution
  study, and the CSV's reference, arXiv 1908.01234, is a biomedical-engineering paper on
  an electromagnetic bioreactor, unrelated to trading.
kind: algorithm
id: RK371
rank: 371
family: Robust statistics / Point processes / Optimal execution
roles: [execution]
inputs: [order_book_l2, trades_tick]
timeframe: tick
asset_classes: [index_etfs]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.point_processes:robust_hawkes_schedule]
related: [RK367, RK370]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Wasserstein Distributionally Robust Hawkes Point Process Execution

**Ledger ID RK371** · rank 371 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-28

| | |
|---|---|
| Family | Robust statistics / Point processes / Optimal execution |
| Potential effectiveness rank | 371 (1 = strongest) |
| AI implementability rank | 989 (1 = easiest) |
| Retail advantage rank | 10,339 (1 = strongest) |
| Fit with this project | ⛔ (no evidence) |
| Implemented in volatility-ai | **Research code** in `research.catalog.point_processes`: `robust_hawkes_schedule`; tested on synthetic data, not wired into the engine. |
| Related ledger entries | RK367, RK370 |

## In one paragraph

Optimise execution against the worst Hawkes order-flow model within a
Wasserstein ball. Robust execution with model uncertainty has a
literature, and Wasserstein robustness has portfolio results (RK225); I
found no Wasserstein-robust execution study, and the CSV's reference,
arXiv 1908.01234, is a biomedical-engineering paper on an
electromagnetic bioreactor, unrelated to trading.

## Evidence

* **Almgren & Chriss (2001), "Optimal execution of portfolio
  transactions," *Journal of Risk* 3(2), 5–39:** with linear impact, the
  mean-variance optimal liquidation path is x_j = X sinh(κ(T − t_j)) /
  sinh(κT); with zero risk aversion it is a straight line, TWAP. The
  efficient frontier trades expected cost against timing risk. (The
  CSV's reference; standard.)
* **Blanchet, Chen & Zhou (2022):** Wasserstein-robust mean-variance
  portfolios (see RK225).
* **No Wasserstein-robust execution study found.**

## Against, and failure modes

* The ambiguity radius drives the schedule; a robust schedule mostly
  trades faster, as a higher risk aversion would.

## Fit with volatility-ai

The grid's orders are small against TQQQ's daily volume, price-triggered
and single-venue; there is no parent order to schedule and no impact
worth modelling.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Almgren, R., Chriss, N. (2001). "Optimal execution of portfolio
  transactions." *Journal of Risk* 3(2), 5–39. Standard reference.
