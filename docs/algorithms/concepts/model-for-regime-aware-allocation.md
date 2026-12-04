---
name: model-for-regime-aware-allocation
title: Model for regime-aware allocation
description: >-
  Concept page for ranked-list rows that infer the market's state from prices, volatility or
  macro data and vary exposure by regime. Regime-switching allocation has academic support, and
  it is this project's central line: the causal NATR volatility regime with a regime exit is the
  Ultimate family's core (Calmar 1.30–1.40 gating the TQQQ grid; Ultimate 29.7% CAGR at 13.7%
  max DD). A new regime model earns a place only by beating NATR on causal signals. Needs daily
  bars.
kind: concept
rank: 588
family: Regime-aware allocation
roles: [regime_filter, allocator, forecaster]
inputs: [ohlcv_daily, benchmark_closes, macro_releases]
timeframe: daily
asset_classes: [leveraged_etfs, index_etfs, bond_etfs, commodity_etfs]
project_fit: in_use
implemented: "yes"
strategy_ids: [ultimate, daily_ultimate, forecast_harvest]
code: [research.catalog.concepts:regime_allocation, research.strategies.natr_regime:calm_by_date]
related: [V17, N5, N6, C-R3, RK102, RK104, RK41]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Model for regime-aware allocation

**Concept page** · shared by **12** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(1 of them in ranks 426–700; best-ranked member #588) ·
researched 2026-10-29 · revised 2026-12-03

## At a glance

The title names no method beyond "model", so this page judges the task: infer the market's state from prices,
volatility or macro data and vary exposure by regime. Regime-switching allocation has academic support
(Nystrup et al. 2016; Ang & Bekaert 2002), and it is the project's central research line. The causal NATR
regime (NATR against its trailing 100-session median, N5) gating the TQQQ grid reached Calmar 1.30–1.40, where
direction regimes reached −0.09 to 0.63 (L1); with a bear filter and capitulation reversal lots it is
Ultimate (29.7% CAGR at 13.7% max DD), and every grid book since builds on it. It needs daily bars (QQQ for the
regime, L15). `concepts.regime_allocation` (an HMM-driven allocation) is research code. Verdict: in use; a new
regime model earns a place only by beating NATR on causal signals. The early V17 figure (38.64% CAGR at
26.68% max DD) carried a one-day lookahead.

## What this page covers

The CSV rates every member *low confidence, reconstructed from the title*; with no method named, this page
researches the task.

## The task and its methods

```text
NATR regime (in use): calm while NATR(10) < its trailing 100-session median, decided on completed sessions
regime exit: on the flip to turbulent, calm lots are sold an hour into the session (lots_to_liquidate + allow_signal_exit)
HMM allocation (research): concepts.regime_allocation
```

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily bars | `ohlcv_daily` | NATR (required) | completed sessions | present | — |
| The market's bars | `benchmark_closes` | the regime from QQQ (L15) | as above | present | — |
| Macro series | `macro_releases` | macro regimes (optional) | lagged by publication | present | — |

## How it influences the outcome

* **Channel:** whole-book exposure (`regime_filter`); across sleeves, `allocator`.
* **With the grid:** the regime is the drawdown control: gating the buying keeps a 3× fund's drawdown near 30%
  rather than 80% (README lessons).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| NATR regime with regime exit | `ultimate`, `daily_ultimate`, `forecast_harvest`, `daily_harvest_dd` | allowed | in use, measured, deployed |
| Regime step-down harness | `python -m tools.leverage_stepdown --regime natr` | allowed | built, measured |
| Regime sleeves | N6 | allowed | built |
| HMM-driven allocation | `concepts.regime_allocation` | allowed | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | yes | measured (Ultimate; L16: the design pays at leverage) | in scope |
| `index_etfs` | halves return and drawdown together | measured (L16) | in scope |
| `bond_etfs`, `commodity_etfs` | yes for allocation | published (Nystrup et al. 2016) | in scope |

## Evidence

### For

* **Nystrup, Hansson, Madsen & Lindström (2016)**, *JPM* 42(1): regime-based allocation can beat static
  weights; later work reports reduced drawdowns. (Abstract.)
* **Ang & Bekaert (2002)**, *RFS* 15(4): regime-switching correlations and volatilities change optimal
  allocations. (Not re-checked.)

### Against, and what it means here

* Regime labels are clear only after the fact; causal signals lag; whipsaws cost (L7).

### What this repository has measured

* NATR vs direction regimes on the TQQQ grid (L1); Ultimate and its lessons L1–L16
  ([ultimate-algorithm.md](../../research/ultimate-algorithm.md)).

## Evaluation

Engine-measured (the studies). New regime models are screened against the NATR flag (see RK102, RK104).

## Influence ranking

Unrated (the baseline).

## Failure modes

1. **Flip costs** (L7, L14).
2. **Calm re-entry inside a bear** (L8, L12).

## Related and equivalent algorithms

* [HMM Regime Switching](../hidden-markov-model-regime-switching.md) (RK102), [Bayesian Changepoint](../bayesian-online-changepoint-regime-gate.md)
  (RK104), [Inflation-Regime Rotation](../inflation-regime-asset-rotation.md) (RK41).
* V17, N5, N6, C-R3.

## Open questions

* See [docs/research/README.md](../../research/README.md), "Where something different could come from" (Regime row).

## References

Full texts could not be opened from the research environment; each item says what was checked. Not
re-searched in the 2026-12-03 revision.

* Nystrup, P., Hansson, B. W., Madsen, H., Lindström, E. (2016). *Journal of Portfolio Management* 42(1),
  103–109. Abstract.
* Ang, A., Bekaert, G. (2002). "International asset allocation with regime shifts." *Review of Financial
  Studies* 15(4). Not re-checked.
* This repository: `research/strategies/natr_regime.py`, `research/strategies/ultimate_sizing.py`.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 588 | Manifold-Valued Scholarly Macro Regime Switcher MK-54 | Vine copulas / Regularization / Multi-factor equity allocation | 4584 | 2763 | No |
| 6107 | Convolutional Scholarly Macro Regime Switcher Ver-17 | Wavelets / Fractional cointegration / Statistical arbitrage stocks | 9263 | 6489 | No |
| 6113 | Cross-Sectional Scholarly Macro Regime Switcher Ver-57 | Wavelets / Fractional cointegration / Statistical arbitrage stocks | 996 | 1819 | No |
| 6117 | Dynamic Scholarly Macro Regime Switcher Ver-77 | Wavelets / Fractional cointegration / Statistical arbitrage stocks | 9265 | 6491 | No |
| 6122 | Convolutional Scholarly Macro Regime Switcher Ver-117 | Wavelets / Fractional cointegration / Statistical arbitrage stocks | 998 | 1821 | No |
| 6128 | Cross-Sectional Scholarly Macro Regime Switcher Ver-157 | Wavelets / Fractional cointegration / Statistical arbitrage stocks | 10859 | 11285 | No |
| 6132 | Dynamic Scholarly Macro Regime Switcher Ver-177 | Wavelets / Fractional cointegration / Statistical arbitrage stocks | 1000 | 1824 | No |
| 8481 | Wasserstein Scholarly Regime Switching Allocator Alpha-16 | Koopman operator / Model predictive control / ETF rebalancing | 5804 | 2901 | No |
| 8521 | Wasserstein Scholarly Regime Switching Allocator Alpha-116 | Koopman operator / Model predictive control / ETF rebalancing | 13603 | 13697 | No |
| 8561 | Wasserstein Scholarly Regime Switching Allocator Alpha-216 | Koopman operator / Model predictive control / ETF rebalancing | 5813 | 2946 | No |
| 8601 | Wasserstein Scholarly Regime Switching Allocator Alpha-316 | Koopman operator / Model predictive control / ETF rebalancing | 5817 | 2969 | No |
| 8641 | Wasserstein Scholarly Regime Switching Allocator Alpha-416 | Koopman operator / Model predictive control / ETF rebalancing | 13608 | 13708 | No |
