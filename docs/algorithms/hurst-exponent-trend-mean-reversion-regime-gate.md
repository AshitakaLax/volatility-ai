---
name: hurst-exponent-trend-mean-reversion-regime-gate
title: Hurst-Exponent Trend / Mean-Reversion Regime Gate
description: >-
  Estimate the Hurst exponent on a rolling window and allow trend signals while it is above 0.5,
  mean-reversion signals while below. Built as a grid gate (`rk103_hurst_regime`) and as
  diagnostics (Hurst, variance ratio, DFA), but on a few hundred bars the estimate's error is as
  large as its distance from 0.5, and the only trading study is a student paper. Reach for it as
  a persistence diagnostic, not a switch. Needs daily or minute closes.
kind: algorithm
id: RK103
rank: 103
family: Regime / fractal
roles: [regime_filter, entry_gate, forecaster]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, fx, crypto]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk103_hurst_regime]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:HurstRegimeGate, research.strategies.mean_reversion:hurst_exponent, research.strategies.mean_reversion:variance_ratio]
related: [C-MR4, RK297, RK75, RK102]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Hurst-Exponent Trend / Mean-Reversion Regime Gate

**Ledger ID RK103** · rank 103 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Estimate the Hurst exponent on a rolling window and allow trend signals when it is above 0.5 and
mean-reversion signals when below. The idea is sound in principle, but Hurst estimates on a few hundred
bars have standard errors comparable to the distance from 0.5, and the only trading study found is a
student working paper (Chang, Lizardi & Shah 2022). It needs only closes. It is built as the grid gate
`rk103_hurst_regime` (`HurstRegimeGate`), unmeasured, and as diagnostics (`mean_reversion.hurst_exponent`,
`variance_ratio`, C-MR4; `information.hurst_dfa`). Verdict: reference only; useful as a diagnostic of
whether TQQQ is behaving like the mean-reverting market the grid assumes, not as a gate.

## The rule

### As practised

```
H_t = Hurst exponent of the last W returns (R/S, DFA or variance-ratio estimator)
H_t > 0.5 + band: trending -> allow trend entries / pause the grid
H_t < 0.5 - band: mean-reverting -> allow the grid's buys
in the band: no change
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Hurst-adaptive bands | band width from H | RK297 |
| Variance ratio | VR(k) instead of H | Lo & MacKinlay (C-MR4) |
| Q-learning switch | learned switching | Chang et al. 2022 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Closes | `ohlcv_daily` | the estimator (required) | trailing window of completed bars | present | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`) or regime (`regime_filter`); as a diagnostic, a
  `forecaster` of persistence.
* **With the grid:** pausing the grid in "trending" windows; a noisy estimate flips it at random.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk103_hurst_regime` | allowed | built, unmeasured |
| Persistence diagnostic | `mean_reversion.hurst_exponent`, `variance_ratio`; `tools/screen_instruments.py` | n/a | built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any liquid market | as a diagnostic | mechanism | estimator noise is the limit everywhere |

## Evidence

### For

* **Chang, Lizardi & Shah (2022)**, arXiv 2205.11122: switching momentum and mean reversion on H gave
  higher returns at higher risk; a student paper without stated sample, costs or out-of-sample design.
  (Abstract.)

### Against, and what it means here

* Thresholds are arbitrary; long memory in returns is weak once short-range dependence is allowed for
  (Lo 1991, not re-checked).
* Short-window estimates are too noisy to switch on.

### What this repository has measured

Nothing on the gate.

## Evaluation

Not evaluated; if screened, `exposure` mode with decision = 1 while H(252) < 0.5, against its null; expect
negligible.

## Influence ranking

Unrated.

## Failure modes

1. **Estimator noise** flips the gate randomly.
2. **Arbitrary bands.**

## Related and equivalent algorithms

* [Fractional Hurst-Driven Adaptive Bandwidth](fractional-hurst-driven-adaptive-bandwidth-mean-reversion.md)
  (RK297): the same estimate setting band width.
* [OU Spread Trading](ornstein-uhlenbeck-spread-trading.md) (RK75): half-life diagnostics.
* [HMM Regime Switching](hidden-markov-model-regime-switching.md) (RK102): a regime model with lower
  variance.

## Open questions

* None that the estimator's noise does not answer.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Chang, Lizardi, Shah (2022). "Optimizing Returns Using the Hurst Exponent and Q Learning on Momentum
  and Mean Reversion Strategies." <https://arxiv.org/abs/2205.11122>. Abstract.
* The CSV's references are NautilusTrader's documentation and repository.
