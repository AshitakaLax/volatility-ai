---
name: wavelet-neural-network-hybrid-intraday-trend-scalper
title: Wavelet-Neural Network Hybrid Intraday Trend Scalper
description: >-
  Decompose intraday prices with a discrete wavelet transform, keep the smooth components, and
  feed them to a small neural network that trades the short-term trend. Many published versions
  transform the whole series at once, letting future bars into past coefficients; wavelet
  denoising generally did not improve forecasts; no causal, cost-inclusive trading test exists.
  An intraday scalper is out of character here; research code only. Needs minute bars.
kind: algorithm
id: RK272
rank: 272
family: Machine learning / signal processing
roles: [signal, forecaster]
inputs: [ohlcv_intraday, trained_model]
timeframe: intraday
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, fx, crypto]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.neural_models:WaveletScalper, research.catalog.neural_models:causal_haar]
related: [RK300, RK290, RK291]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Wavelet-Neural Network Hybrid Intraday Trend Scalper

**Ledger ID RK272** · rank 272 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Decompose intraday prices with a discrete wavelet transform, keep the smooth components, and feed them to a
small neural network that trades the short-term trend. Many published wavelet-plus-network forecasts
transform the whole series at once, which lets future bars into past coefficients; the CSV's caveat names
exactly this. Bašta (2018) found wavelet denoising generally does not improve forecast accuracy, and no
clean, causal, cost-inclusive test of the trading strategy was found. It needs minute bars. It is research
code (`neural_models.WaveletScalper` with a causal Haar transform), not wired. Verdict: not useful; an
intraday scalper fights the grid's hold-to-target lots, and the NATR regime already measures volatility
causally with nothing to fit.

## The rule

```text
on a trailing window only: coefficients = DWT(prices[t-W..t]); denoise (threshold the detail levels)
features = last values of the reconstructed smooth series and levels; NN -> next-bar direction; trade with costs
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Wavelet VaR budget | wavelet variances as risk | `catalog_exposure:wavelet_var` |
| Fractional differentiation | stationary features without wavelets | RK300 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Minute bars | `ohlcv_intraday` | the transform (required) | trailing window only (boundary coefficients least reliable) | present | — |
| A trained network | `trained_model` | the trend call | walk-forward | research code | — |

## How it influences the outcome

* **Channel:** an intraday `signal` from a `forecaster`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Intraday scalper | `neural_models.WaveletScalper` | allowed but out of character | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any intraday series | no causal evidence | none | in scope where long-only |

## Evidence

### For

* None that survives a causal transform.

### Against, and what it means here

* **Bašta (2018)**: denoising generally does not improve forecasts (M3 yearly data). (Abstract.)
* Informal critiques attribute high wavelet-LSTM accuracies to look-ahead from full-sample transforms.
* Boundary effects; intraday costs; overfitting.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; not a candidate.

## Influence ranking

Unrated.

## Failure modes

1. **Look-ahead** from non-causal transforms.
2. **Costs** of scalping.

## Related and equivalent algorithms

* [Fractional Differentiation](fractional-differentiation-feature-pipeline.md) (RK300),
  [Random Forest](random-forest-return-classification.md) (RK290),
  [Gradient-Boosted Trees](gradient-boosted-trees-return-prediction.md) (RK291).

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Bašta, M. (2018). Wavelet denoising and forecast accuracy. *Acta Oeconomica Pragensia*. Abstract.
* The CSV's references: PyWavelets; scikit-learn.
