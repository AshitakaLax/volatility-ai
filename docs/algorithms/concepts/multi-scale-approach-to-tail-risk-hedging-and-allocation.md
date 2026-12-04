---
name: multi-scale-approach-to-tail-risk-hedging-and-allocation
title: Multi-scale approach to tail-risk hedging and allocation
description: >-
  Concept page for ranked-list rows that estimate stress over several horizons and de-risk.
  The multi-scale tool with the best record is HAR-RV, forecasting volatility from its daily,
  weekly and monthly averages; a wavelet VaR budget (`catalog_exposure:wavelet_var`) is the
  built multi-scale form. Reach for HAR as the volatility input to the existing targeting and
  regime rules in place of trailing volatility. Not built; more horizons mean more weights to
  overfit. Needs daily or minute returns.
kind: concept
rank: 1623
family: Tail-risk hedging and allocation
roles: [forecaster, risk_overlay, sizer]
inputs: [ohlcv_daily, ohlcv_intraday, realized_volatility]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, bond_etfs, commodity_etfs, individual_stocks]
project_fit: worth_testing
implemented: partial
strategy_ids: [catalog_exposure:wavelet_var]
code: []
related: [RK22, RK195, RK130, V18, N5, V11]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Multi-scale approach to tail-risk hedging and allocation

**Concept page** · shared by **2** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #1,623) ·
researched 2026-10-30 · revised 2026-12-03

## At a glance

The member rows carry no executable rule, so this page researches the task with the method: estimate stress or
extreme-loss risk from signals measured over several horizons and cut downside. The multi-scale tool with the
best record is HAR-RV (Corsi 2009), which forecasts volatility from its daily, weekly and monthly averages and
reproduces long memory with a plain regression. It needs daily returns, ideally realised volatility from minute
bars (present for TQQQ, QQQ, SPY, IWM). HAR is not built; the built multi-scale form is
`catalog_exposure:wavelet_var` (exposure = min(1, VaR budget / VaR) from Haar wavelet variances), unmeasured.
Verdict: worth testing HAR as the volatility input to S4's targeting and the NATR regime; the caveat is the
project's own: stepping out or scaling down is the tail answer here, so a forecaster must beat trailing
volatility to matter.

## What this page covers

The CSV rates every member *low confidence, reconstructed from the title*; this page researches what the
members share: multi-horizon tail-risk estimation.

## The task and its methods

```text
HAR-RV: RV_(t+1) = b0 + b_d RV_t + b_w mean(RV_(t-4..t)) + b_m mean(RV_(t-21..t)) + e
use: sigma_hat = sqrt(RV forecast) in place of trailing realised volatility (S4, NATR)
wavelet (built): VaR from per-scale Haar variances; exposure = min(1, var_budget / VaR)
```

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily returns | `ohlcv_daily` | RV proxy (required) | trailing | present | — |
| Minute bars | `ohlcv_intraday` | true realised volatility (optional) | completed sessions | present (TQQQ QQQ SPY IWM) | — |
| Realized volatility | `realized_volatility` | the inputs | trailing | present | — |

## How it influences the outcome

* **Channel:** a volatility `forecaster` feeding a `sizer` or `risk_overlay`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| HAR forecast in S4 / NATR | replace trailing σ | allowed | not built |
| Wavelet VaR budget book | `catalog_exposure:wavelet_var` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| liquid assets with realised volatility | yes (forecasting) | published (Corsi 2009 and replications) | in scope |

## Evidence

### For

* **Corsi (2009)**, *JFEc* 7(2): HAR-RV reproduces long memory and fat tails and forecasts well out of sample.
  (Abstract.)
* **Hurst et al. (2017)**: trend following in drawdowns. (Abstract.)

### Against, and what it means here

* **Israelov (2019)**: put hedges underperform holding less equity. (Summaries.)
* Overfitted blends; fast crashes outrun daily triggers.

### What this repository has measured

Nothing on HAR or the wavelet budget. S4 with trailing Yang-Zhang volatility is measured (RK22).

## Evaluation

Not evaluated; a screen would run RK22's vol-target form with HAR σ̂ against trailing σ̂ on the core spread.

## Influence ranking

Unrated.

## Failure modes

1. **No gain** over trailing volatility at the grid's horizon.

## Related and equivalent algorithms

* [Volatility Targeting](../volatility-targeting-risk-scaling.md) (RK22), [GARCH](../garch-volatility-forecasting-with-mean-reversion-channel.md)
  (RK195), [EVT Tail-Risk](../extreme-value-theory-evt-dynamic-tail-risk-hedge.md) (RK130).
* V18, N5, V11.

## Open questions

* Does a HAR forecast change S4's or NATR's results on TQQQ?

## References

Full texts could not be opened from the research environment; each item says what was checked. Not
re-searched in the 2026-12-03 revision.

* Corsi, F. (2009). "A Simple Approximate Long-Memory Model of Realized Volatility." *Journal of Financial
  Econometrics* 7(2), 174–196. Abstract.
* Israelov, R. (2019). "Pathetic Protection." *Journal of Alternative Investments*. Summaries.
* Hurst, B., Ooi, Y. H., Pedersen, L. H. (2017). *JPM*. Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 1623 | Multi-Scale Scholarly Tail-Risk Hedge Allocator Ver-62 | Robust statistics / Mean-variance / Index tracking | 2060 | 2863 | No |
| 1647 | Multi-Scale Scholarly Tail-Risk Hedge Allocator Ver-162 | Robust statistics / Mean-variance / Index tracking | 391 | 973 | No |
