---
name: fractional-hurst-driven-adaptive-bandwidth-mean-reversion
title: Fractional Hurst-Driven Adaptive Bandwidth Mean Reversion
description: >-
  Scale Bollinger or Keltner band widths by a rolling Hurst exponent: narrow bands when the
  series is anti-persistent (H < 0.5), wide when it trends (H > 0.5). Maps onto an adaptive grid
  step and is built as a gate (`rk297_hurst_bands`), but rolling Hurst estimates are noisy, long
  memory in returns is weak once short-range dependence is allowed for, and no study of the rule
  exists. Check that rolling H varies meaningfully on TQQQ first. Needs closes.
kind: algorithm
id: RK297
rank: 297
family: Mean reversion / fractal
roles: [entry_gate, entry_level]
inputs: [ohlcv_daily, realized_volatility]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, fx]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk297_hurst_bands]
code: [research.strategies.signal_gates:HurstBandGate, research.strategies.signal_gated_sizing:SignalGatedSizing, research.strategies.mean_reversion:hurst_exponent]
related: [RK103, RK161, RK147, C-MR4, C-G3]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Fractional Hurst-Driven Adaptive Bandwidth Mean Reversion

**Ledger ID RK297** · rank 297 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Scale Bollinger or Keltner band widths by a rolling Hurst exponent, estimated with wavelets: narrow bands
(trade reversion more eagerly) when H is below 0.5, wide bands when H is above 0.5. It is intuitive for a
mean-reversion book, but rolling Hurst estimates are noisy, Lo (1991) finds little long memory in stock
returns once short-range dependence is allowed for, and no study of the rule was found. It needs closes and a
volatility estimate. It is built as the grid gate `rk297_hurst_bands` (`HurstBandGate`,
`hurst_gate=adaptive_band`), unmeasured. Verdict: reference only; the C-MR4 diagnostics should first show
that rolling H varies meaningfully on TQQQ before any lever is built on it.

## The rule

```text
H_t = Hurst estimate on a trailing window (wavelet or lagged-difference estimator)
band width_t = k x sigma_t x f(H_t), with f increasing in H (e.g. f = 2H)
gate here: grid buys allowed only below mid - band width_t
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Hurst regime gate | switch, not scale | RK103 |
| Fixed Bollinger bands | constant k | RK161, RK147 |
| Volatility-scaled step | σ only | C-G3 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Closes | `ohlcv_daily` | H and bands (required) | trailing window | present | — |
| Volatility | `realized_volatility` | σ | trailing | present | — |

## How it influences the outcome

* **Channel:** buy permission and buy level (`entry_gate`, `entry_level`).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Hurst-scaled band gate | `strategy_id: rk297_hurst_bands` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any series | no evidence | mechanism | in scope |

## Evidence

### For

* None for the rule.

### Against, and what it means here

* **Lo (1991)**, *Econometrica* 59(5): little long memory once short-range dependence is accounted for.
  (Not re-checked.)
* Rolling estimates on short windows are dominated by noise.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; check rolling H's variability on TQQQ (C-MR4) before screening.

## Influence ranking

Unrated.

## Failure modes

1. **Estimator noise** moving the bands randomly.

## Related and equivalent algorithms

* [Hurst Regime Gate](hurst-exponent-trend-mean-reversion-regime-gate.md) (RK103),
  [Bollinger Reversion](bollinger-band-mean-reversion.md) (RK161), [Z-Score Reversion](moving-average-z-score-reversion.md)
  (RK147).
* C-MR4, C-G3.

## Open questions

* Does rolling H on TQQQ vary beyond its estimation error?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Lo, A. W. (1991). "Long-Term Memory in Stock Market Prices." *Econometrica* 59(5). Not re-checked.
* This repository: `research/strategies/mean_reversion.py`, ledger C-MR4.
