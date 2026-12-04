---
name: extreme-value-theory-evt-dynamic-tail-risk-hedge
title: Extreme Value Theory (EVT) Dynamic Tail-Risk Hedge
description: >-
  Fit a generalised Pareto distribution to the tail of GARCH-filtered returns, forecast VaR and
  expected shortfall, and hedge with puts when tail risk spikes. The puts are excluded; reach
  for the forecast as an exposure governor beside the NATR regime: lots scaled to an
  expected-shortfall budget (`rk130_evt`, `catalog_exposure:tail_budget`). Tail fits on a decade
  rest on a handful of crashes. Needs daily returns.
kind: algorithm
id: RK130
rank: 130
family: Risk / tail forecasting
roles: [sizer, risk_overlay, forecaster, options_structure]
inputs: [ohlcv_daily, realized_volatility]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, options, individual_stocks, fx, commodity_etfs]
project_fit: worth_testing
implemented: "yes"
strategy_ids: [rk130_evt, catalog_exposure:tail_budget]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:EvtSizer, research.catalog.concepts:pot_var_es, research.catalog.concepts:tail_budget_exposure]
related: [RK195, RK22, RK53, RK314]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Extreme Value Theory (EVT) Dynamic Tail-Risk Hedge

**Ledger ID RK130** · rank 130 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Fit a generalised Pareto distribution to the tail of returns (after GARCH filtering, as McNeil & Frey 2000
do), forecast VaR and expected shortfall, and buy out-of-the-money puts when tail risk spikes. The
forecasting half is well established; the hedge half uses options, which the owner excludes. It needs only
daily returns. The forecast is built as the grid sizer `rk130_evt` (`EvtSizer`) and as
`catalog_exposure:tail_budget` (exposure = min(1, ES budget / ES) from a peaks-over-threshold fit), both
unmeasured. It is listed as an open regime/risk lead in `docs/research/README.md`. Verdict: worth testing
as an exposure governor against NATR; the caveat is that tail fits rest on a few crashes, and a trigger that
fires after a crash starts can only help through the regime exit.

## The rule

### As published (McNeil & Frey 2000)

```
filter returns with GARCH(1,1): z_t = r_t / sigma_t
fit GPD to z beyond a high threshold u (peaks over threshold)
VaR_q, ES_q from the GPD tail, rescaled by the next-day sigma forecast
hedge (as published): buy puts when ES exceeds a level -- excluded here
governor (this project): exposure = min(1, ES_budget / ES_forecast)
```

Here: `concepts.pot_var_es`, `tail_budget_exposure` (`es_budget` 0.03, `window` 500, α 0.99).

### Variants

| Variant | What changes | Source |
|---|---|---|
| Wavelet VaR budget | VaR from Haar wavelet variances | `catalog_exposure:wavelet_var` |
| GARCH bands | volatility forecast without EVT | RK195 |
| Hawkes jump stress | self-exciting jump intensity | RK314 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily returns | `ohlcv_daily` | the GPD fit (required) | trailing window of completed sessions | present | — |
| Conditional volatility | `realized_volatility` | GARCH filtering | trailing | present (computed; `econometrics.garch11_fit`) | — |
| Option chain | `options_chain` | the published hedge | — | missing; out of scope | — |

## How it influences the outcome

* **Channel:** size (`sizer`) or book-level exposure (`risk_overlay`) from a tail `forecaster`; the put
  hedge is an `options_structure` (excluded).
* **Return / drawdown:** cuts exposure when the forecast tail is fat, usually after volatility has already
  risen; similar in effect to volatility targeting.
* **With the grid:** never sells as a sizer; as a regime trigger it would decide liquidations.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid lot sizer | `strategy_id: rk130_evt` | allowed | built, unmeasured |
| Long-or-cash exposure book | `catalog_exposure`, `catalog_signal: tail_budget` | allowed | built, unmeasured |
| Put hedge | — | excluded: options | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `individual_stocks`, `fx`, `commodity_etfs` | forecasting, yes | published (McNeil & Frey 2000 and comparisons) | fx out of scope |
| `leveraged_etfs` | mechanism | in scope |
| `options` | the hedge | published practice | out of scope |

## Evidence

### For

* **McNeil & Frey (2000)**, *JEF* 7(3–4): GARCH-EVT conditional VaR and ES forecasts, with good forecasting
  properties in later comparisons. (Abstract.)

### Against, and what it means here

* Tail fits on a few thousand days rest on a handful of crashes.
* Puts are costly protection; excluded anyway.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; data present. Pre-register `exposure` mode with decision = min(1, 0.03 / ES99) from a
500-session POT fit, on the core spread; compare with RK22's volatility-target form, since the question is
whether EVT adds anything over σ.

## Influence ranking

Unrated.

## Failure modes

1. **Late:** the tail estimate fattens after the crash begins.
2. **Unstable shape parameter** with few exceedances.

## Related and equivalent algorithms

* [GARCH Volatility Forecasting](garch-volatility-forecasting-with-mean-reversion-channel.md) (RK195),
  [Volatility Targeting](volatility-targeting-risk-scaling.md) (RK22),
  [Hawkes Jump Detection](hawkes-jump-diffusion-multivariate-event-detection.md) (RK314): other risk
  governors.
* [CVaR Optimization](cvar-expected-shortfall-optimization.md) (RK53).

## Open questions

* Does an ES budget beat a volatility target on TQQQ?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* McNeil, A. J., Frey, R. (2000). "Estimation of tail-related risk measures for heteroscedastic financial
  time series: an extreme value approach." *Journal of Empirical Finance* 7(3–4), 271–300. Abstract.
