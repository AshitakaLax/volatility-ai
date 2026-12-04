---
name: hawkes-jump-diffusion-multivariate-event-detection
title: Hawkes-Jump Diffusion Multivariate Event Detection
description: >-
  Model returns as diffusion plus jumps whose arrival rate is a self- and mutually-exciting
  Hawkes process; each jump raises the chance of more, and US jumps raise foreign intensity more
  than the reverse. Reach for the filtered jump intensity as a stress gauge beside the NATR
  regime: built as a grid gate (`rk314_hawkes_jumps`) and an exposure book that is out while
  intensity is elevated (`catalog_exposure:jump_stress`). Daily data has few jumps to fit, and
  intensities lag in a fast crash. Needs daily returns.
kind: algorithm
id: RK314
rank: 314
family: Point processes / jumps
roles: [regime_filter, entry_gate, forecaster]
inputs: [ohlcv_daily, multi_asset_closes]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, fx, futures]
project_fit: candidate
implemented: "yes"
strategy_ids: [rk314_hawkes_jumps, catalog_exposure:jump_stress]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:JumpIntensityGate, research.catalog.point_processes:detect_jumps, research.catalog.point_processes:mutually_exciting_jump_intensity, research.catalog.point_processes:fit_jump_excitation]
related: [RK130, RK254, RK243, N5]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Hawkes-Jump Diffusion Multivariate Event Detection

**Ledger ID RK314** · rank 314 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Model returns as diffusion plus jumps whose arrival rate is a Hawkes process: each jump raises the chance of
more, in the same market and in others. Aït-Sahalia, Cacho-Diaz & Laeven (2015) find self-excitation in the US
and elsewhere and an asymmetric cross-excitation (US jumps raise foreign intensity more than the reverse), and
propose the filtered intensity as a stress gauge, tested out of sample. It needs daily returns (several
markets for the multivariate form). It is built as the grid gate `rk314_hawkes_jumps` (`JumpIntensityGate`)
and as `catalog_exposure:jump_stress` (out while intensity exceeds 3× its baseline; fitted on 440 sessions,
refit every 28 days on the past), unmeasured. Verdict: candidate as a regime input; it must lead NATR's
turbulent flag to add anything, and daily data has few jumps.

## The rule

### As published (Aït-Sahalia, Cacho-Diaz & Laeven 2015)

```text
dX_i = mu_i dt + sigma_i dW_i + Z_i dN_i
lambda_i(t) = lambda_inf_i + sum_j beta_ij * integral exp(-alpha_i (t - s)) dN_j(s)   # mutual excitation
stress gauge: filtered lambda_i(t); exposure book here: out while lambda > multiple x baseline
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Univariate self-exciting | one market | here (`jump_stress`) |
| EVT tail forecast | tail size, not arrival | RK130 |
| TDA stress | topology of returns | RK254 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily returns | `ohlcv_daily` | jump detection and intensity (required) | fitted on sessions before the bucket | present | — |
| Other markets' returns | `multi_asset_closes` | cross-excitation (optional) | as above | present for core ETFs | — |

## How it influences the outcome

* **Channel:** a stress `forecaster` driving exposure (`regime_filter`) or buy permission.
* **With the grid:** pauses buying while jumps cluster; the exposure book sells through a signal exit.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk314_hawkes_jumps` | allowed | built, unmeasured |
| Long-or-cash exposure book | `catalog_exposure`, `catalog_signal: jump_stress` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | yes (stress gauge) | published (Aït-Sahalia et al. 2015, daily indices) | in scope |
| `leveraged_etfs`, `individual_stocks` | mechanism | in scope |
| `fx`, `futures` | Hawkes literature | published (Bacry et al. 2015 review) | out of scope |

## Evidence

### For

* **Aït-Sahalia, Cacho-Diaz & Laeven (2015)**, *JFE* 117(3): self- and cross-excitation; filtered intensities
  as a stress gauge, tested out of sample. (Abstract.)
* **Bacry, Mastromatteo & Muzy (2015)**: review of Hawkes models in finance. (Abstract.)

### Against, and what it means here

* Few jumps to fit on daily data; intensities lag in a fast crash.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet; data present. Pre-register `exposure` mode with `catalog_exposure:jump_stress`'s defaults
on the core spread, and compare its off-days with the NATR flag's.

## Influence ranking

Unrated.

## Failure modes

1. **Lag** after the first jump.
2. **Parameter instability** with few jumps.

## Related and equivalent algorithms

* [EVT Tail-Risk](extreme-value-theory-evt-dynamic-tail-risk-hedge.md) (RK130),
  [TDA Crash Predictor](persistent-homology-topological-data-analysis-tda-crash-predictor.md) (RK254),
  [Anomaly Detection](price-volume-anomaly-detection.md) (RK243).
* N5 (NATR).

## Open questions

* Does the jump intensity lead NATR's turbulent flag?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Aït-Sahalia, Y., Cacho-Diaz, J., Laeven, R. J. A. (2015). "Modeling financial contagion using mutually
  exciting jump processes." *Journal of Financial Economics* 117(3), 585–606. Abstract.
* Bacry, E., Mastromatteo, I., Muzy, J.-F. (2015). "Hawkes processes in finance." *Market Microstructure and
  Liquidity*. <https://arxiv.org/abs/1502.04592>. Abstract.
