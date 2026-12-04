---
name: bayesian-structural-time-series-bsts-causal-impact-macro-strategy
title: Bayesian Structural Time Series (BSTS) Causal Impact Macro Strategy
description: >-
  Build a counterfactual for a series from control series with a Bayesian structural
  time-series model (Google's CausalImpact) and measure an event's effect as actual minus
  counterfactual. Built for marketing analytics; no trading study exists. Reach for it as a
  research tool for measuring event effects on TQQQ, or as the built gate (`rk217_causal_impact`)
  that pauses buying after a macro event with a significantly negative effect. Controls are
  rarely unaffected by market shocks. Needs event dates and a control series.
kind: algorithm
id: RK217
rank: 217
family: Bayesian / causal inference
roles: [forecaster, entry_gate]
inputs: [ohlcv_daily, event_calendar, benchmark_closes]
timeframe: event
asset_classes: [index_etfs, leveraged_etfs, individual_stocks]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk217_causal_impact]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:CausalImpactGate, research.catalog.technical_ml:causal_impact]
related: [RK211, RK218]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Bayesian Structural Time Series (BSTS) Causal Impact Macro Strategy

**Ledger ID RK217** · rank 217 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

CausalImpact (Brodersen et al. 2015) builds a counterfactual for a series from control series with a Bayesian
structural time-series model and measures an event's effect as actual minus counterfactual, with credible
intervals. It was built for marketing analytics; no study of it as a trading rule was found. It needs the
fund's closes, event dates and a control series. It is built as the grid gate `rk217_causal_impact`
(`CausalImpactGate`: after an event in `events_path`, buys are blocked for `hold` sessions while the
cumulative effect against a `control_path` counterfactual is significantly negative), unmeasured. Verdict:
reference only; useful as a research tool for event effects, and the caveat is that in markets almost every
control reacts to a macro shock.

## The rule

### As published (Brodersen et al. 2015)

```text
fit y_t = local level + trend + seasonal + beta' x_t (controls unaffected by the event) on the pre-event window
counterfactual after the event = posterior predictive; effect = y - counterfactual (with intervals)
gate here: block buys for `hold` sessions while the 95% upper band of the effect is below zero
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Event-day sizing | size by event volatility, not effect | V6 / RK211 |
| Sparse Bayesian factors | ARD regression | RK218 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Fund closes | `ohlcv_daily` | y (required) | pre-event window, then sessions after | present | — |
| Event dates | `event_calendar` | the events (required) | known in advance | present (FOMC, macro releases); gate reads a CSV | `signal_params "events_path=FILE"` |
| Control series | `benchmark_closes` | the counterfactual (required) | same sessions | present (e.g. SPY, GLD) | `signal_params "control_path=FILE"` |

## How it influences the outcome

* **Channel:** an effect `forecaster`; as a gate, buy permission after events.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Post-event buy gate | `strategy_id: rk217_causal_impact`, `signal_params: "events_path=…,control_path=…"` | allowed | built, unmeasured |
| Event-effect measurement | `technical_ml.causal_impact` | n/a | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any series with valid controls | as a measurement | published (method) | in scope |

## Evidence

### For

* **Brodersen, Gallusser, Koehler, Remy & Scott (2015)**, *AoAS* 9(1): the method, applied to an
  advertising campaign. (Abstract.)

### Against, and what it means here

* **No trading study found.**
* Controls must be unaffected by the event; an effect measured after the fact is not a forecast.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; an event gate's screen is underpowered (few events); treat it as a measurement tool.

## Influence ranking

Unrated.

## Failure modes

1. **Contaminated controls.**
2. **Too few events.**

## Related and equivalent algorithms

* [Macro Surprise / Economic Release](macro-surprise-economic-release-strategy.md) (RK211).
* [Sparse Bayesian Learning Factor Model](sparse-bayesian-learning-dynamic-factor-model.md) (RK218).

## Open questions

* None as a strategy.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Brodersen, K. H., Gallusser, F., Koehler, J., Remy, N., Scott, S. L. (2015). "Inferring causal impact
  using Bayesian structural time-series models." *Annals of Applied Statistics* 9(1), 247–274.
  <https://doi.org/10.1214/14-AOAS788>. Abstract.
* The CSV's references: Google's CausalImpact; PyMC.
