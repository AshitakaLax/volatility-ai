---
name: markov-state-based-approach-to-regime-aware-allocation
title: Markov-state-based approach to regime-aware allocation
description: >-
  Concept page for ranked-list rows that infer hidden market states (calm, turbulent, crisis)
  with Markov-switching models and condition exposure on the current one. Markov regimes are the
  best-studied form and improved a stock/bond/cash allocation out of sample. Reach for the
  causal Gaussian HMM (C-R3, `rk102_hmm`) as a challenger to the NATR regime trigger; filtered
  states lag turns. Needs daily bars.
kind: concept
rank: 8497
family: Regime-aware allocation
roles: [regime_filter, allocator, forecaster]
inputs: [ohlcv_daily, macro_releases]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, bond_etfs, commodity_etfs]
project_fit: worth_testing
implemented: partial
strategy_ids: [rk102_hmm]
code: [research.strategies.regime_models:GaussianHMM, research.strategies.regime_models:GaussianMixture]
related: [RK102, RK106, C-R3, V17, N5]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Markov-state-based approach to regime-aware allocation

**Concept page** · shared by **5** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #8,497) ·
researched 2026-10-30 · revised 2026-12-03

## At a glance

The member rows carry no executable rule, so this page researches the task with the method: infer hidden
states (calm, turbulent, crisis) with a Markov-switching model and condition exposure on the current one.
Markov-switching regimes are the best-studied form: forecast out of sample, they improved a stock/bond/cash
allocation over static weights (Kritzman, Page & Turkington 2012). It needs daily bars. The causal Gaussian HMM
and mixture are research code (C-R3) and the HMM is selectable as the grid gate `rk102_hmm`; it is not wired as
the regime-exit trigger. Verdict: worth testing as the `lots_to_liquidate` trigger in place of NATR, with the
same liquidation rule; the caveat is that filtered states lag turning points.

## What this page covers

The CSV rates every member *low confidence, reconstructed from the title*; this page researches what the
members share: Markov-state regime allocation.

## The task and its methods

See [Hidden Markov Model Regime Switching](../hidden-markov-model-regime-switching.md) (RK102).

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily bars | `ohlcv_daily` | the HMM (required) | fitted on past data | present | — |
| Macro series | `macro_releases` | macro-state variants | lagged | present | — |

## How it influences the outcome

* **Channel:** whole-book exposure (`regime_filter`); sleeve weights (`allocator`).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| HMM buy gate | `rk102_hmm` | allowed | built, unmeasured |
| HMM regime exit | HMM state as Ultimate's trigger | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `bond_etfs`, `commodity_etfs` | yes | published (Kritzman et al. 2012) | in scope |
| `leveraged_etfs` | mechanism | in scope |

## Evidence

### For

* **Kritzman, Page & Turkington (2012)**, *FAJ* 68(3): out-of-sample regimes beat static allocation.
  (Abstract.)
* **Nystrup et al. (2016)**, *JPM* 42(1). (Abstract.)

### Against, and what it means here

* Filtered states lag; a two-state model rediscovers a volatility threshold.

### What this repository has measured

Nothing on the HMM; NATR is the bar (L1).

## Evaluation

See RK102.

## Influence ranking

Unrated.

## Failure modes

1. **Lag** at turning points.

## Related and equivalent algorithms

* [HMM Regime Switching](../hidden-markov-model-regime-switching.md) (RK102), [Hierarchical HMM](../hierarchical-hidden-markov-model-hhmm-regime-switcher.md)
  (RK106).
* C-R3, V17, N5.

## Open questions

* See RK102.

## References

Full texts could not be opened from the research environment; each item says what was checked. Not
re-searched in the 2026-12-03 revision.

* Kritzman, M., Page, S., Turkington, D. (2012). "Regime Shifts." *Financial Analysts Journal* 68(3).
  Abstract.
* Nystrup, P., et al. (2016). *JPM* 42(1), 103–109. Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 8497 | Markovian Scholarly Regime Switching Allocator Alpha-56 | Koopman operator / Model predictive control / ETF rebalancing | 13602 | 13695 | No |
| 8537 | Markovian Scholarly Regime Switching Allocator Alpha-156 | Koopman operator / Model predictive control / ETF rebalancing | 5810 | 2934 | No |
| 8577 | Markovian Scholarly Regime Switching Allocator Alpha-256 | Koopman operator / Model predictive control / ETF rebalancing | 5814 | 2954 | No |
| 8617 | Markovian Scholarly Regime Switching Allocator Alpha-356 | Koopman operator / Model predictive control / ETF rebalancing | 13607 | 13706 | No |
| 8657 | Markovian Scholarly Regime Switching Allocator Alpha-456 | Koopman operator / Model predictive control / ETF rebalancing | 5823 | 3002 | No |
