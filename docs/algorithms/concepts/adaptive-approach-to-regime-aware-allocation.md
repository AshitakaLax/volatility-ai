---
name: adaptive-approach-to-regime-aware-allocation
title: Adaptive approach to regime-aware allocation
description: >-
  Concept page for ranked-list rows whose regime parameters or thresholds move with recent data.
  The project's core regime is exactly this: NATR measured against its own trailing 100-session
  median, so the threshold adapts to the market (N5), driving the Ultimate family's regime exit.
  In use; re-fitted parameters chase the recent past unless the adaptation is tested out of
  sample. Needs daily bars.
kind: concept
rank: 3652
family: Regime-aware allocation
roles: [regime_filter, allocator]
inputs: [ohlcv_daily, benchmark_closes]
timeframe: daily
asset_classes: [leveraged_etfs, index_etfs, bond_etfs, commodity_etfs]
project_fit: in_use
implemented: "yes"
strategy_ids: [ultimate, daily_ultimate]
code: [research.strategies.natr_regime:calm_by_date]
related: [V17, N5, N6, C-R3, RK102, RK104]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Adaptive approach to regime-aware allocation

**Concept page** · shared by **2** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #3,652) ·
researched 2026-10-30 · revised 2026-12-03

## At a glance

The member rows carry no executable rule, so this page researches the task with the method: infer the market's
state and vary exposure by regime, with thresholds that move with recent data. The project's strongest result
is an adaptive regime of this kind: the volatility threshold is NATR's own trailing median (N5), so it moves
with the market; gating the TQQQ grid it reached Calmar 1.30–1.40 (L1), and it is the core of Ultimate
(29.7% CAGR at 13.7% max DD). Regime switching has out-of-sample support for allocation (Kritzman et al.
2012; Nystrup et al. 2016). It needs daily bars. Verdict: in use; the caveat is that parameters re-fitted
often chase the recent past unless the adaptation itself is tested out of sample.

## What this page covers

The CSV rates every member *low confidence, reconstructed from the title*; this page researches what the
members share: adaptive regimes.

## The task and its methods

```text
calm_t = NATR(10)_t < median(NATR(10) over the trailing 100 sessions)    # natr_regime.calm_by_date, causal
regime exit on the flip to turbulent; debounce (minimum hold) against whipsaw
```

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily bars | `ohlcv_daily` | NATR (required) | completed sessions | present | — |
| The market's bars | `benchmark_closes` | QQQ's regime for TQQQ (L15) | as above | present | — |

## How it influences the outcome

* **Channel:** whole-book exposure (`regime_filter`).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| NATR regime exit | the Ultimate family | allowed | in use, measured |
| HMM / mixture regimes | C-R3 (`rk102_hmm`) | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | yes | measured (Ultimate) | in scope |
| `index_etfs` | halves return and drawdown | measured (L16) | in scope |
| `bond_etfs`, `commodity_etfs` | allocation | published (Kritzman et al. 2012) | in scope |

## Evidence

### For

* **Kritzman, Page & Turkington (2012)**, *FAJ* 68(3): out-of-sample regimes beat static allocation (RK102).
  (Abstract.)
* **Nystrup et al. (2016)**, *JPM* 42(1). (Abstract.)

### Against, and what it means here

* Causal signals lag; whipsaws cost (L7); re-fitting chases the past.

### What this repository has measured

* L1 (Calmar 1.30–1.40 for NATR regimes); Ultimate. The early V17 figures carried a one-day lookahead.

## Evaluation

Engine-measured.

## Influence ranking

Unrated (the baseline).

## Failure modes

1. **Flip costs.**

## Related and equivalent algorithms

* [HMM Regime Switching](../hidden-markov-model-regime-switching.md) (RK102), [Bayesian Changepoint](../bayesian-online-changepoint-regime-gate.md)
  (RK104).
* V17, N5, N6, C-R3.

## Open questions

* See [docs/research/README.md](../../research/README.md), the Regime row of "Where something different could come from".

## References

Full texts could not be opened from the research environment; each item says what was checked. Not
re-searched in the 2026-12-03 revision.

* Kritzman, M., Page, S., Turkington, D. (2012). "Regime Shifts." *Financial Analysts Journal* 68(3).
  Abstract.
* Nystrup, P., Hansson, B. W., Madsen, H., Lindström, E. (2016). *JPM* 42(1), 103–109. Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 3652 | Adaptive Scholarly Macro Regime Switcher MK-9 | Geometric deep learning / Riemannian optimization / Risk parity | 6436 | 2831 | No |
| 3662 | Adaptive Scholarly Macro Regime Switcher MK-69 | Geometric deep learning / Riemannian optimization / Risk parity | 6441 | 2843 | No |
