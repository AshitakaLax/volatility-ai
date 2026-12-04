---
name: bayesian-online-changepoint-regime-gate
title: Bayesian Online Changepoint Regime Gate
description: >-
  Keep an exact online posterior over the time since the last change in the return process
  (Adams & MacKay) and pause buying, or trigger the regime exit, when a change is likely. Reach
  for it as a cheap, causal challenger to the NATR volatility regime. No trading study exists,
  the hazard rate and observation model set how often it fires, and a variance changepoint is
  close to what NATR already detects. Not built. Needs daily or minute returns.
kind: algorithm
id: RK104
rank: 104
family: Regime / changepoint
roles: [regime_filter, entry_gate, forecaster]
inputs: [ohlcv_daily, ohlcv_intraday]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, fx, crypto]
project_fit: worth_testing
implemented: "no"
strategy_ids: []
code: []
related: [RK102, RK106, N5, V17]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Bayesian Online Changepoint Regime Gate

**Ledger ID RK104** · rank 104 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Adams & MacKay's (2007) online changepoint detector keeps a posterior over the time since the last change
in the data-generating process; a strategy pauses or adapts when that posterior says a change is likely.
The algorithm is exact, causal and cheap, which suits a live loop that starts every session cold. No
trading study of a changepoint-gated strategy was found; the nearest finance work forecasts volume and
order flow. It needs only returns (daily or minute bars, present). No code exists. It is listed as an open
regime lead in `docs/research/README.md`. Verdict: worth testing in one walk-forward comparison with NATR;
the caveat is that a changepoint in variance is close to what the NATR regime already detects, so it must
add something to justify itself.

## The rule

### As published (Adams & MacKay 2007)

```
run length r_t = time since the last changepoint
P(r_t | x_1..t) by message passing: growth (r_t = r_{t-1} + 1) or reset (r_t = 0) with hazard H
predictive under each run length from a conjugate model (e.g. Normal-inverse-gamma on returns)
gate: P(r_t < k | data) > threshold -> pause new lots / trigger the regime exit; act next bar
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Autoregressive BOCPD | AR observation model | Tsaknaki, Lillo & Mazzarisi 2024 |
| Variance-only model | changepoints in σ only | mechanism |
| HMM | recurring, not novel, states | RK102 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily returns | `ohlcv_daily` | the observation series (required) | completed bars | present | — |
| Minute returns | `ohlcv_intraday` | an intraday variant | completed bars | present (TQQQ QQQ SPY IWM) | — |

## How it influences the outcome

* **Channel:** buy permission or whole-book exposure; the run-length posterior is a `forecaster`.
* **With the grid:** as a gate it never sells; as Ultimate's regime trigger it would decide liquidations.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | a `changepoint` gate in `signal_library.py` → `rk104_changepoint` | allowed | not built |
| Regime-exit trigger | a changepoint regime beside NATR in `trend_regimes` / Ultimate | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any return series | as a detector | published (method; Dow Jones example) | trading value unknown |

## Evidence

### For

* **Adams & MacKay (2007)**, arXiv 0710.3742: exact online run-length inference; examples include the Dow.
  (Abstract.)
* **Tsaknaki, Lillo & Mazzarisi (2024)**, arXiv 2407.16376: autoregressive extension applied to volume and
  order flow. (Abstract.)

### Against, and what it means here

* **No trading study found.**
* Hazard rate and observation model are free; overlaps the NATR regime.

### What this repository has measured

Nothing; no code.

## Evaluation

Not evaluated; blocked on code, not data. Pre-register once built: `exposure` mode, decision = 1 unless
P(r_t < 5) > 0.5, hazard 1/250, Normal-inverse-gamma on daily returns, on the core spread, against the
NATR flag.

## Influence ranking

Unrated.

## Failure modes

1. **Hazard mis-set** fires too often or never.
2. **Redundant with NATR.**

## Related and equivalent algorithms

* [HMM Regime Switching](hidden-markov-model-regime-switching.md) (RK102) and
  [Hierarchical HMM](hierarchical-hidden-markov-model-hhmm-regime-switcher.md) (RK106): recurring-state
  regime models.
* N5 / V17 (NATR regime): what it must beat.

## Open questions

* Does a changepoint trigger exit earlier than NATR without more whipsaws?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Adams, R. P., MacKay, D. J. C. (2007). "Bayesian Online Changepoint Detection."
  <https://arxiv.org/abs/0710.3742>. Abstract.
* Tsaknaki, I.-Y., Lillo, F., Mazzarisi, P. (2024). "Bayesian Autoregressive Online Change-Point
  Detection." <https://arxiv.org/abs/2407.16376>. Abstract.
* The CSV's references: QuantConnect's research repository and a GitHub stat-arb project.
