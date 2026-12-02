---
name: spiking-neural-network-snn-event-driven-microstructure-scalper
title: Spiking Neural Network (SNN) Event-Driven Microstructure Scalper
description: >-
  Feed limit-order-book events to a spiking neural network, whose leaky
  integrate-and-fire neurons respond to event streams natively and can run on low-power
  neuromorphic hardware, and scalp the predicted next move.
kind: algorithm
id: RK407
rank: 407
family: Neuromorphic AI / Event-based trading
roles: [signal]
inputs: [order_book_l2, quotes_l1, trades_tick, trained_model]
timeframe: tick
asset_classes: [crypto]
project_fit: out_of_scope
implemented: research
strategy_ids: []
code: [research.catalog.neural_models:SpikingScalper, research.catalog.neural_models:delta_spike_encode]
related: [RK258, RK306]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Spiking Neural Network (SNN) Event-Driven Microstructure Scalper

**Ledger ID RK407** · rank 407 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-29

| | |
|---|---|
| Family | Neuromorphic AI / Event-based trading |
| Potential effectiveness rank | 407 (1 = strongest) |
| AI implementability rank | 3,188 (1 = easiest) |
| Retail advantage rank | 10,332 (1 = strongest) |
| Fit with this project | ⛔ (tick-level scalping; one unreviewed backtest) |
| Implemented in volatility-ai | **Research code** in `research.catalog.neural_models`: `SpikingScalper`, `delta_spike_encode`; tested on synthetic data, not wired into the engine. |
| Related ledger entries | RK258, RK306 |

## In one paragraph

Feed limit-order-book events to a spiking neural network, whose leaky
integrate-and-fire neurons respond to event streams natively and can run
on low-power neuromorphic hardware, and scalp the predicted next move. A
late-2025 preprint converts high-frequency stock data into spike trains
and reports a 76.8% cumulative return in a simple backtest for its best
spiking model, against 42.5% for a supervised baseline. That is one
unreviewed result without costs. The CSV's reference, arXiv 2109.12894,
could not be identified.

## Evidence

* **"Predicting Price Movements in High-Frequency Financial Data with
  Spiking Neural Networks" (arXiv 2512.05868, 2025):** STDP-trained and
  inhibitory-competition SNNs on spike-encoded stock data; tuned on a
  custom penalised spike-accuracy objective; 76.8% cumulative return in
  simple backtesting against 42.5% for backpropagation. (Abstract.)
* **Sirignano (2016) and DeepLOB (Zhang, Zohren & Roberts):**
  conventional deep networks are the order-book forecasting benchmark;
  no SNN comparison with them found. (Abstracts.)

## Against, and failure modes

* Custom objective tuned on the test period; simple backtest without
  costs or queue simulation.

## Fit with volatility-ai

The warehouse holds minute bars only; no historical quotes, trades or
depth. Tick scalping is out of scope.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Predicting Price Movements in High-Frequency Financial Data with
  Spiking Neural Networks (2025). <https://arxiv.org/abs/2512.05868>.
  Abstract.
* Zhang, Z., Zohren, S., Roberts, S. "DeepLOB."
  <https://arxiv.org/abs/1808.03668>. Abstract.
