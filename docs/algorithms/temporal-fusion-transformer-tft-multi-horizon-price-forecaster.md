---
name: temporal-fusion-transformer-tft-multi-horizon-price-forecaster
title: Temporal Fusion Transformer (TFT) Multi-Horizon Price Forecaster
description: >-
  Forecast multi-horizon returns and volatility with a Temporal Fusion Transformer. This
  duplicates RK301: the architecture (Lim et al. 2021) is a strong general forecaster,
  but in Qlib's own Chinese-equity benchmark it ranks below LightGBM, and the trading
  studies found are single-stock and before costs.
kind: algorithm
id: RK413
rank: 413
family: Deep learning / Time-series forecasting
roles: [forecaster]
inputs: [macro_releases, trained_model, ohlcv_daily]
timeframe: daily
asset_classes: [futures]
project_fit: out_of_scope
implemented: "yes"
strategy_ids: []
code: [research.ml.tft_sizing:TemporalFusionTransformerSizer, research.ml.tft_training:train, research.catalog.neural_models:TemporalFusionTransformer]
related: [RK301, RK316, C-RJ4]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Temporal Fusion Transformer (TFT) Multi-Horizon Price Forecaster

**Ledger ID RK413** · rank 413 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-29

| | |
|---|---|
| Family | Deep learning / Time-series forecasting |
| Potential effectiveness rank | 413 (1 = strongest) |
| AI implementability rank | 237 (1 = easiest) |
| Retail advantage rank | 238 (1 = strongest) |
| Fit with this project | ⛔ on the evidence (as RK301) · built as the `ml_tft` sizer at the owner's request |
| Implemented in volatility-ai | **Yes, as a sizer.** `ml_tft` (`research/ml/tft_sizing.py`, 2026-11-07): a pytorch-forecasting TFT with R_{t-1}, R_{t-2}, macro surprise and earnings/news sentiment as observed inputs and the FOMC calendar and session clock as known future inputs; its 10/50/90 quantiles become mu and sigma, and each grid buy is max_trade_pct x clip(kelly_scale mu / sigma^2) x a drawdown decay. Trained by `cli.py train` with `config/ml/tft_tqqq.yaml` (requirements-dl.txt). Unmeasured on real bars. Earlier: research code in `research.catalog.neural_models`: `TemporalFusionTransformer`. |
| Related ledger entries | RK301, RK316, C-RJ4 |

## In one paragraph

Forecast multi-horizon returns and volatility with a Temporal Fusion
Transformer. This duplicates RK301: the architecture (Lim et al. 2021)
is a strong general forecaster, but in Qlib's own Chinese-equity
benchmark it ranks below LightGBM, and the trading studies found are
single-stock and before costs.

## Evidence

* **Lim, Arık, Loeff & Pfister (2021), *International Journal of
  Forecasting* 37(4), 1748–1764:** the architecture, evaluated on
  forecasting benchmarks (see RK301). (Abstract.)
* **Qlib benchmark (CSI300, Alpha158):** LightGBM's information
  coefficient is above TFT's (see RK301). (README mirrors.)

## Against, and failure modes

* Forecast accuracy is not trading profit; tuning and leakage.

## Fit with volatility-ai

As RK301: the ML pipeline's problem is signal, not model capacity.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Lim, B., Arık, S. Ö., Loeff, N., Pfister, T. (2021). *International
  Journal of Forecasting* 37(4), 1748–1764.
  <https://arxiv.org/abs/1912.09363>. Abstract.
