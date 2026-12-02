---
name: recurrent-neural-hawkes-point-process-volatility-jump-forecaster
title: Recurrent Neural Hawkes Point Process Volatility Jump Forecaster
description: >-
  Forecast volatility jumps with a neural Hawkes process, a continuous-time LSTM setting
  the intensity of each event type. The model is established in machine learning (Mei
  and Eisner); I found no market application of this kind, and the CSV's reference,
  arXiv 2104.09876, is a heat-pump health-monitoring paper, unrelated to trading.
kind: algorithm
id: RK304
rank: 304
family: Point processes / Recurrent neural networks / Volatility forecasting
roles: [forecaster]
inputs: [order_book_l2, trades_tick, options_chain, realized_volatility, trained_model]
timeframe: tick
asset_classes: [options]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.point_processes:NeuralHawkes, research.catalog.point_processes:neural_hawkes_alert]
related: [RK338, RK280, RK314]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Recurrent Neural Hawkes Point Process Volatility Jump Forecaster

**Ledger ID RK304** · rank 304 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-28

| | |
|---|---|
| Family | Point processes / Recurrent neural networks / Volatility forecasting |
| Potential effectiveness rank | 304 (1 = strongest) |
| AI implementability rank | 5,371 (1 = easiest) |
| Retail advantage rank | 10,657 (1 = strongest) |
| Fit with this project | ⛔ (no evidence) |
| Implemented in volatility-ai | **Research code** in `research.catalog.point_processes`: `NeuralHawkes`, `neural_hawkes_alert`; tested on synthetic data, not wired into the engine. |
| Related ledger entries | RK338, RK280, RK314 |

## In one paragraph

Forecast volatility jumps with a neural Hawkes process, a
continuous-time LSTM setting the intensity of each event type. The model
is established in machine learning (Mei and Eisner); I found no market
application of this kind, and the CSV's reference, arXiv 2104.09876, is
a heat-pump health-monitoring paper, unrelated to trading. Classical
Hawkes models of market events are well studied (RK248).

## Evidence

* **Mei & Eisner (2017), "The Neural Hawkes Process: A Neurally
  Self-Modulating Multivariate Point Process," NeurIPS 30, 6754–6764
  (arXiv 1612.09328):** each event type's intensity is set by a
  continuous-time LSTM over past events; competitive likelihood and
  prediction on real and synthetic event streams, none of them markets.
  (Abstract.)
* **Bacry, Mastromatteo & Muzy (2015), "Hawkes processes in finance"
  (arXiv 1502.04592):** review of Hawkes models for volatility, market
  stability, contagion, execution and order-book dynamics (see RK248).

## Against, and failure modes

* Needs event-level (tick) data; parameters drift across regimes.
* Neural intensities add capacity to a problem whose limit is data, not
  model form.

## Fit with volatility-ai

The warehouse holds minute bars only; no historical quotes, trades or
depth. An order-book model, forecaster or simulator has nothing to train
on or test against here, and the grid's decisions are made on one-minute
bars.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Mei, H., Eisner, J. (2017). "The Neural Hawkes Process." NeurIPS 30.
  <https://arxiv.org/abs/1612.09328>. Abstract.
* Bacry, E., Mastromatteo, I., Muzy, J.-F. (2015). "Hawkes processes in
  finance." *Market Microstructure and Liquidity*.
  <https://arxiv.org/abs/1502.04592>. Abstract.
