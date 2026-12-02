---
name: spiking-graph-convolutional-network-sgcn-contagion-predictor
title: Spiking Graph Convolutional Network (SGCN) Contagion Predictor
description: >-
  Fuse spiking neural networks with graph convolutional networks to model asynchronous
  shock propagation across a network of companies. Spiking networks are neuromorphic
  models built for event-driven hardware; I found no finance study of them for
  contagion, and the CSV's reference (arXiv 2111.05678) could not be identified.
kind: algorithm
id: RK258
rank: 258
family: Neuromorphic AI / Graph neural networks / Risk management
roles: [risk_overlay, forecaster]
inputs: [trades_tick, ohlcv_daily]
timeframe: tick
asset_classes: [bond_etfs]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.neural_models:SpikingGCN, research.catalog.neural_models:SpikingLayer]
related: [RK264, RK262]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Spiking Graph Convolutional Network (SGCN) Contagion Predictor

**Ledger ID RK258** · rank 258 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27

| | |
|---|---|
| Family | Neuromorphic AI / Graph neural networks / Risk management |
| Potential effectiveness rank | 258 (1 = strongest) |
| AI implementability rank | 241 (1 = easiest) |
| Retail advantage rank | 146 (1 = strongest) |
| Fit with this project | ⛔ (no evidence) |
| Implemented in volatility-ai | **Research code** in `research.catalog.neural_models`: `SpikingGCN`, `SpikingLayer`; tested on synthetic data, not wired into the engine. |
| Related ledger entries | RK264, RK262 |

## In one paragraph

Fuse spiking neural networks with graph convolutional networks to model
asynchronous shock propagation across a network of companies. Spiking
networks are neuromorphic models built for event-driven hardware; I
found no finance study of them for contagion, and the CSV's reference
(arXiv 2111.05678) could not be identified.

## Evidence

* **No finance study found** of spiking graph networks.

## Against, and failure modes

* Neuromorphic models are hard to train and lack finance benchmarks.

## Fit with volatility-ai

A contagion model for a multi-asset risk book; no evidence and no use
here.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* The CSV's references: PyTorch Geometric; arXiv 2111.05678 (not
  identified).
