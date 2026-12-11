---
candidate: D48
name: multiplicative-component-garch-grid-step
title: Multiplicative Component GARCH Grid Step
description: >-
  Engle and Sokalska's intraday volatility model: next-bar variance is a daily forecast times a
  time-of-day factor times an intraday GARCH term. Here it would set the grid's buy step bar by
  bar, wider at the open and close and in intraday spikes, tighter at midday. Reach for it as the
  forecaster behind the volatility-scaled step (C-G3), where forecasts of spread are the one kind
  that has worked. Needs minute bars and a monthly refit; tested on volatility forecasts, not on a
  grid.
family: Intraday volatility forecasting / grid spacing
roles: [forecaster, entry_level, sizer]
inputs: [ohlcv_intraday, ohlcv_daily]
timeframe: intraday
asset_classes: [leveraged_etfs, index_etfs, individual_stocks]
proposed_fit: candidate
evidence: published
related: [C-G3, RK195, S4, RK22, V7]
aspect: entry
discovered: "2026-12-11"
batch: 2026-12-11-refined-intraday-algorithms-review
status: brief
---
# Multiplicative Component GARCH Grid Step (D48)

Discovery brief for [algo-research](../../../../.claude/skills/algo-research/SKILL.md) ·
ledger entry D48 in [§8D](../../../algorithm_ledger.md#8d-discovery-batches) · batch
[2026-12-11-refined-intraday-algorithms-review](README.md)

## Why it is here

The champion's buy step is fixed (C-G3's note: V7 and S4 scale lot size, not the step), while a
leveraged fund's minute variance is several times larger at the open and close than at midday.
A fixed step therefore buys too densely in the open's noise and too sparsely at midday. The
project's forecasts have shown skill on spread and none on direction ("use a forecast for levels
and spacing, never to bet on the mean"), so a better volatility forecast for the step is the use
the lessons point to. mcGARCH is the standard published model of exactly this intraday shape.
It matters if a step driven by its next-bar forecast beats a fixed step and C-G3's trailing
volatility step on Calmar at the same capital use. It is ruled out if it does no better than a
simple time-of-day multiplier on C-G3's step (the diurnal factor alone), which would make the
GARCH part dead weight.

## The rule as published

Engle & Sokalska (2012), *Journal of Financial Econometrics* 10(1), 54-83. Abstract read; the
equations below are the standard form of the model as the pasted list states it, not checked
against the full text.

```text
r[t,i]   = sqrt(h[t] * s[i] * q[t,i]) * e[t,i],   e ~ i.i.d. (Student-t in the list's form)
h[t]     = daily variance forecast for day t, made at close t-1 (a GARCH or HAR model)
s[i]     = diurnal factor for bar-of-day i: trailing mean of r[d,i]^2 / h[d] over 60 days,
           normalised to average 1 over the session
q[t,i]   = (1 - a - b) + a * (r[t,i-1]^2 / (h[t] s[i-1])) + b * q[t,i-1]   (intraday GARCH(1,1))
           refit monthly on a rolling 60-day window; fallback a = 0.05, b = 0.90

At bar i's close: sigma2[t,i+1] = h[t] * s[i+1] * q[t,i+1]
Here: step[i+1] = clip(step0 * sqrt(sigma2[t,i+1]) / sigma_ref, step_min, step_max)
```

- **Data tested on:** 10-minute returns of more than 2,500 US equities (abstract).
- **Long/short and leverage:** none; a forecasting study.
- **Costs and turnover:** not applicable.
- **Out-of-sample design:** forecast comparison; pooled cross-section estimates beat
  company-by-company estimates (abstract).
- **Headline result:** the product of daily, diurnal and intraday components forecasts intraday
  volatility well; pooling helps, and grouping illiquid stocks helps them (abstract). A 2019
  *Risks* paper (7(1), 10) validates 1-minute intraday VaR and ES with the model (per the list;
  not read).

### Variants

| Variant | What changes | Source |
|---|---|---|
| Diurnal factor only | step x sqrt(s[i]); no intraday GARCH | the model's middle component |
| Robust diurnal factor | weighted standard deviation of jump-filtered returns | Boudt, Croux & Laurent 2011 |
| 5-minute aggregation | fewer zero-return bars | the list |
| Lot scaling | lot x q[t,i+1]^-1/2 (S4's channel within the day) | the list |

## The form the owner's rules allow

A forecaster feeding the buy step (an entry level), with no change to selling: each lot keeps its
own profit-only target. It plugs in where C-G3's `VolatilityScaledStep`
(`research/strategies/grid_spacing.py`) takes its volatility: replace the trailing estimate with
the model's next-bar forecast. The lot-scaling variant is a sizer and belongs beside S4.

## Inputs

| Input | Key | Required? | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| TQQQ 1-minute returns | `ohlcv_intraday` | required | q and s from bars before i+1; parameters refit monthly on past data only | present on the owner's machine (warehouse); absent in this cloud checkout | `python cli.py fetch-data --symbol TQQQ --days N --timeframe 1Min`, then `tools/build_warehouse.py --ingest TQQQ` |
| Daily variance forecast h[t] | `ohlcv_daily` | required | made at close t-1 (Yang-Zhang, GARCH or HAR on daily bars) | present (derived from daily bars); `research/strategies/volatility_estimators.py` has Yang-Zhang | - |

## Evidence

### For

* **Engle & Sokalska (2012)**, *Journal of Financial Econometrics* 10(1): see above.
  [checked: abstract]
* **Boudt, Croux & Laurent (2011)**, *Journal of Empirical Finance* 18(2), 353-367: jumps bias
  the classical periodicity estimates; robust estimators (a weighted standard deviation) fix it,
  and accounting for periodicity improves intraday jump detection. Supports estimating s[i]
  robustly. [checked: abstract]

### Against

* **RK195's page** expects only a small difference between a GARCH forecast and realised
  volatility as a step input; the diurnal factor, not the GARCH term, is the likely source of
  any gain. [checked: full text] (the repository's own page)
* Better volatility forecasts need not become better trading (Cederburg et al. 2020, as cited
  by RK22): a forecast study is not a grid study.

### Red flags and gaps

* No published test of a volatility-forecast-driven grid step was found (two searches).
* TQQQ's 1-minute bars have zero-return bars at midday; the list suggests flooring them.
* A step that tightens at midday buys more lots in calm hours: watch inventory (L2) and cash.

## Closest existing entries

| ID | Relationship | Why |
|---|---|---|
| C-G3 | variant (the consumer) | volatility-scaled step from trailing short-term volatility; D48 supplies a forecast with a time-of-day shape |
| RK195 | variant | a daily GARCH forecast for the step; D48 changes the input to minute bars and adds the diurnal and intraday components |
| S4 / RK22 | distinct | daily volatility targeting of lot size |
| V7 | distinct | lot-size scaling, not the step |

## Evaluation sketch

- **Form:** engine-only (the step changes bar by bar), on the TQQQ grid, causal intrabar fills.
- **Parameters:** published form with a 60-day diurnal window and monthly refit first.
  Alternatives: (a) diurnal factor only; (b) Boudt et al.'s robust diurnal factor; (c) 5-minute
  aggregation.
- **Assets:** TQQQ, QQQ, SPY (their own minute bars).
- **What would count:** a better Calmar than C-G3's trailing step and the fixed step at matched
  average lots per session, with 2022 no worse; and the GARCH term adding to the diurnal-only
  variant, or the study recommends the simpler one.

## Open questions

* Is C-G3's step measured anywhere yet? If not, measure C-G3 first: D48 is only worth it if a
  volatility-scaled step beats the fixed step at all.
* Which h[t]: Yang-Zhang (S4's), a daily GARCH (RK195), or D50's path-dependent forecast?

## References

* Engle, R. F., Sokalska, M. E. (2012). "Forecasting intraday volatility in the US equity
  market. Multiplicative component GARCH." *Journal of Financial Econometrics* 10(1), 54-83.
  https://ideas.repec.org/a/oup/jfinec/v10yi1p54-83.html [checked: abstract]
* Boudt, K., Croux, C., Laurent, S. (2011). "Robust estimation of intraweek periodicity in
  volatility and jump detection." *Journal of Empirical Finance* 18(2), 353-367.
  https://doi.org/10.1016/j.jempfin.2010.11.005 [checked: abstract]
* "Risk Model Validation: An Intraday VaR and ES Approach Using the Multiplicative Component
  GARCH" (2019). *Risks* 7(1), 10. https://www.mdpi.com/2227-9091/7/1/10 [checked: cited only]
