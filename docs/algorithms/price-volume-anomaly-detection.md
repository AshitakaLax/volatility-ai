---
name: price-volume-anomaly-detection
title: Price/Volume Anomaly Detection
description: >-
  Flag unusual prices, volumes or spreads with statistical bands or unsupervised models and use
  the flags to skip trades or raise alerts. An anomaly is not a prediction: bad ticks,
  corporate actions and scheduled events produce most of them, and no study shows anomaly
  filtering improves returns. Reach for it as a data-quality check on incoming bars; as a grid
  gate (`rk243_anomaly`) it removes the volatile sessions the grid harvests. Needs bars with
  volume.
kind: algorithm
id: RK243
rank: 243
family: Anomaly detection
roles: [entry_gate, risk_overlay, forecaster]
inputs: [ohlcv_intraday, ohlcv_daily]
timeframe: intraday
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, crypto]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk243_anomaly]
code: [research.strategies.signal_gates:AnomalyGate, research.strategies.signal_gated_sizing:SignalGatedSizing, research.catalog.forecasting:ewm_anomalies]
related: [A8, RK247, RK314]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Price/Volume Anomaly Detection

**Ledger ID RK243** · rank 243 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Flag unusual prices, spreads, volumes or order flow with statistical bands or unsupervised models (isolation
forests, autoencoders) and use the flags to skip trades or raise risk alerts. As the CSV says, an anomaly is
not a prediction: bad ticks, corporate actions and scheduled events produce most of them, and no study was
found showing anomaly filtering improves a trading strategy's returns. It needs bars with volume. It is
built as the grid gate `rk243_anomaly` (`AnomalyGate`, `anomaly_gate=price|price_volume` on
`hf_signal_gated`, over EWM z-score bands, A8), unmeasured. Verdict: reference only; useful as a data-quality
check (a bad tick can trigger a grid buy), but as a filter it fights a grid that wants volatile sessions.

## The rule

```text
z_t = (x_t - EWMA_span(x)) / EWMSD_span(x) for price change, volume, spread
flag when |z_t| > z*; skip new entries (or cut size) while flagged
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Isolation forest / autoencoder | unsupervised model | the CSV |
| VPIN | volume-imbalance toxicity | RK247 |
| Hawkes jump intensity | self-exciting jumps | RK314 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Bars with volume | `ohlcv_intraday`, `ohlcv_daily` | z-scores (required) | EWM of past bars | present | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`) or alerts (`risk_overlay`).
* **With the grid:** skipping flagged bars removes some of the grid's best harvesting sessions.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk243_anomaly` | allowed | built, unmeasured |
| Bad-tick check on live bars | the gate's bands as a data-quality monitor | n/a | not wired |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any bar series | as a data-quality check | mechanism | in scope |

## Evidence

### For

* Anomaly-detection surveys in finance concentrate on fraud and data quality. (Search.)

### Against, and what it means here

* **No study** of anomaly filters improving returns; most flags are bad ticks or scheduled events.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; expected negligible or harmful as a gate.

## Influence ranking

Unrated.

## Failure modes

1. **Filtering out the profitable volatility.**

## Related and equivalent algorithms

* [VPIN Flow-Toxicity Filter](vpin-flow-toxicity-filter.md) (RK247),
  [Hawkes Jump Detection](hawkes-jump-diffusion-multivariate-event-detection.md) (RK314).
* A8.

## Open questions

* Would a bad-tick check on live bars have caught any real incident?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* This repository: `research/catalog/forecasting.py` (`ewm_anomalies`), ledger A8.
