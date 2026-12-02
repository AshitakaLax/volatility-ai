---
name: neural-rough-path-signature-hawkes-point-process-forecaster
title: Neural Rough Path Signature Hawkes Point Process Forecaster
description: >-
  Summarise the order-flow path with its signature (iterated integrals from rough path
  theory) and use the features to forecast Hawkes event intensities. Signature features
  of the order book have improved mid-price forecasts in one study; I found no
  signature-Hawkes forecaster, and the CSV's reference, arXiv 2102.05678, is an
  astrophysics paper on supernova dust laws, unrelated to trading.
kind: algorithm
id: RK342
rank: 342
family: Rough path theory / Point processes / Microstructure
roles: [forecaster]
inputs: [order_book_l2, quotes_l1, trades_tick, trained_model]
timeframe: tick
asset_classes: [stock_universe]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.point_processes:path_signature_features, research.catalog.point_processes:signature_hawkes_forecast]
related: [RK328, RK248]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Neural Rough Path Signature Hawkes Point Process Forecaster

**Ledger ID RK342** · rank 342 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-28

| | |
|---|---|
| Family | Rough path theory / Point processes / Microstructure |
| Potential effectiveness rank | 342 (1 = strongest) |
| AI implementability rank | 990 (1 = easiest) |
| Retail advantage rank | 10,448 (1 = strongest) |
| Fit with this project | ⛔ (no evidence) |
| Implemented in volatility-ai | **Research code** in `research.catalog.point_processes`: `path_signature_features`, `signature_hawkes_forecast`; tested on synthetic data, not wired into the engine. |
| Related ledger entries | RK328, RK248 |

## In one paragraph

Summarise the order-flow path with its signature (iterated integrals
from rough path theory) and use the features to forecast Hawkes event
intensities. Signature features of the order book have improved
mid-price forecasts in one study; I found no signature-Hawkes
forecaster, and the CSV's reference, arXiv 2102.05678, is an
astrophysics paper on supernova dust laws, unrelated to trading.

## Evidence

* **Sidogi et al. (2023), "A Signature Transform of Limit Order Book
  Data for Stock Price Prediction," *IEEE Access*:** signature features
  of the order book make a DNN's mean-mid-price forecasts more accurate
  and cheaper than raw order-book inputs. Forecast error, not trading.
  (Abstract.)
* **Bacry, Mastromatteo & Muzy (2015), "Hawkes processes in finance"
  (arXiv 1502.04592):** review of Hawkes models for volatility, market
  stability, contagion, execution and order-book dynamics (see RK248).

## Against, and failure modes

* Signature dimension grows quickly with depth and channels; event data
  required.

## Fit with volatility-ai

The warehouse holds minute bars only; no historical quotes, trades or
depth. An order-book model, forecaster or simulator has nothing to train
on or test against here, and the grid's decisions are made on one-minute
bars.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Sidogi et al. (2023). "A Signature Transform of Limit Order Book Data
  for Stock Price Prediction." *IEEE Access*. Abstract.
* Bacry, E., Mastromatteo, I., Muzy, J.-F. (2015). "Hawkes processes in
  finance." *Market Microstructure and Liquidity*.
  <https://arxiv.org/abs/1502.04592>. Abstract.
