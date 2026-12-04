---
name: multi-scale-approach-to-momentum-trend-forecasting
title: Multi-scale approach to momentum/trend forecasting
description: >-
  Concept page for ranked-list rows that combine trend signals over several horizons. Blending
  horizons has direct evidence (slow and fast momentum blended by cycle beat either out of
  sample; practitioner 13612W averages 1-, 3-, 6- and 12-month returns). Reach for it as a
  smoother long-or-cash overlay: `catalog_exposure:multi_timeframe` (average or agree mode over
  21/63/252 sessions) and `catalog_exposure:spectral_trend` run it, unmeasured. More horizons
  mean more weights to overfit. Needs daily closes.
kind: concept
rank: 1188
family: Momentum / trend forecasting
roles: [signal, regime_filter, forecaster]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, bond_etfs, commodity_etfs, futures, sector_etfs]
project_fit: worth_testing
implemented: "yes"
strategy_ids: [catalog_exposure:multi_timeframe, catalog_exposure:spectral_trend, rk78_mtf_trend]
code: [research.catalog.technical_ml:multi_timeframe_trend]
related: [RK78, RK1, RK2, RK3, V16]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Multi-scale approach to momentum/trend forecasting

**Concept page** · shared by **2** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #1,188) ·
researched 2026-10-30 · revised 2026-12-03

## At a glance

The member rows carry no executable rule, so this page researches the task with the method: combine trend
signals or estimates measured over several horizons. Blending has direct evidence: slow and fast momentum
blended by market cycle beat either alone out of sample (Goulding, Harvey & Mazzoleni 2023), and practitioner
rotation rules average 1-, 3-, 6- and 12-month returns (Keller & Keuning's 13612W). It needs daily closes.
It is built three ways, all unmeasured: `catalog_exposure:multi_timeframe` (signs over 21/63/252 sessions,
`mode: average` for the share positive or `agree`), `rk78_mtf_trend` (the grid gate) and
`catalog_exposure:spectral_trend` (low Fourier modes of the detrended window). Verdict: worth testing as the
documented fix for single-lookback lag; the caveat is that blend weights can be overfitted, and direction
regimes measured poorly on the TQQQ grid (L1).

## What this page covers

The CSV rates every member *low confidence, reconstructed from the title*; this page researches what the
members share: multi-horizon trend forecasting.

## The task and its methods

```text
13612W momentum (Keller): 12 x r_1m + 4 x r_3m + 2 x r_6m + 1 x r_12m (weights the recent months most)
average form: exposure = share of horizons (21, 63, 252 sessions) with a positive return
spectral form: keep the lowest Fourier modes of the detrended window; long while the reconstruction rises
```

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | each horizon (required) | sessions before D | present | — |

## How it influences the outcome

* **Channel:** exposure timing (`signal`, `regime_filter`); the average form grades exposure.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Graded long-or-cash book | `catalog_exposure`, `catalog_signal: multi_timeframe`, `catalog_params: "mode=average"` | allowed | built, unmeasured |
| Grid gate | `rk78_mtf_trend` | allowed | built, unmeasured |
| Spectral trend book | `catalog_exposure:spectral_trend` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `futures`, `index_etfs`, `bond_etfs`, `commodity_etfs` | yes | published (Goulding et al. 2023; Hurst et al. 2017 blend) | futures out of scope |
| `sector_etfs` | yes (rotation) | practitioner (Keller & Keuning) | in scope |
| `leveraged_etfs` | mechanism; L1 caveat | in scope |

## Evidence

### For

* **Goulding, Harvey & Mazzoleni (2023)**, *JFE* 149(3): blending slow and fast momentum by cycle beat either
  out of sample. (Abstract.)
* **Keller & Keuning**, PAA (2016, SSRN 2759734) and VAA (2017, SSRN 3002624): ETF rotation with crash
  protection; 13612W momentum. Practitioner research. (Summaries; SSRN texts not opened.)
* **Hurst, Ooi & Pedersen (2017)**: blended 1/3/12-month TSMOM. (Abstract.)

### Against, and what it means here

* Blend weights can be overfitted.
* **Daniel & Moskowitz (2016)**: momentum crashes. (Abstract.)

### What this repository has measured

Nothing on these forms.

## Evaluation

Not evaluated; data present. Pre-register `exposure` mode for `multi_timeframe` (average and agree) and
13612W on the core spread, against RK1's single 252-session signal, reporting flip counts.

## Influence ranking

Unrated.

## Failure modes

1. **Overfit weights.**
2. **Momentum crashes** in rebounds.

## Related and equivalent algorithms

* [Multi-Timeframe Trend Agreement](../multi-timeframe-trend-agreement.md) (RK78): the built rule.
* [Time-Series Momentum](../time-series-momentum-tsmom.md) (RK1), [Dual Momentum](../dual-momentum-absolute-relative.md) (RK3).

## Open questions

* Does a graded multi-horizon exposure flip less than RK1 for the same drawdown cut?

## References

Full texts could not be opened from the research environment; each item says what was checked. Not
re-searched in the 2026-12-03 revision.

* Goulding, C. L., Harvey, C. R., Mazzoleni, M. G. (2023). "Momentum turning points." *JFE* 149(3), 378–406.
  Abstract.
* Keller, W. J., Keuning, J. W. (2016, 2017). PAA (SSRN 2759734), VAA (SSRN 3002624). Summaries.
* Hurst, B., Ooi, Y. H., Pedersen, L. H. (2017). *JPM*. Abstract.
* Daniel, K., Moskowitz, T. J. (2016). "Momentum crashes." *JFE* 122(2), 221–247. Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 1188 | Multi-Scale Scholarly Equities Momentum Predictor MK-18 | Attention networks / Hawkes point processes / Stock alpha | 5373 | 1811 | No |
| 1189 | Multi-Scale Scholarly Equities Momentum Predictor MK-78 | Attention networks / Hawkes point processes / Stock alpha | 5377 | 1814 | No |
