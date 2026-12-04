---
name: model-for-leveraged-etf-exposure-rebalancing
title: Model for leveraged ETF exposure rebalancing
description: >-
  Concept page for ranked-list rows titled "model for leveraged ETF exposure rebalancing"; this
  page judges the task: hold a target exposure through a leveraged ETF as the daily reset and
  the return path pull realised leverage away from target. The decay is understood (realised
  variance explains most of it), and leverage held only in calm markets keeps most of the
  upside. This is the project's home ground: volatility targeting, the TQQQ/QQQ step-down and
  the NATR regime already vary exposure. Needs daily or minute bars.
kind: concept
rank: 8427
family: Leveraged ETF exposure rebalancing
roles: [sizer, regime_filter]
inputs: [ohlcv_daily, benchmark_closes, portfolio_state]
timeframe: daily
asset_classes: [leveraged_etfs, index_etfs]
project_fit: in_use
implemented: "yes"
strategy_ids: [hf_entry_gated, ultimate]
code: [tools/leverage_stepdown.py, research.strategies.gated_local_reference_sizing:GatedLocalReferenceSizing, research.strategies.trend_regimes:sma_risk_on]
related: [RK22, RK2, RK17, V16, N7, V18, C-MS6]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Model for leveraged ETF exposure rebalancing

**Concept page** · shared by **4** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #8,427) ·
researched 2026-10-30 · revised 2026-12-03

## At a glance

The title names no method beyond "model", so this page judges the task: hold a target exposure through a
leveraged ETF, rebalancing as the daily reset and the path of returns pull realised leverage away from target,
net of costs. The decay that drives the task is understood: realised variance of the underlying explains most
of the gap between a leveraged ETF and a static leveraged position (Avellaneda & Zhang 2010), and leverage
held only in calm trends keeps most of the upside (Gayed & Bilello 2016). It needs daily bars (QQQ for the
signal). This is the project's home ground, in use three ways: volatility targeting on grid lots (S4, measured
on TQQQ, RK22), the TQQQ/QQQ leverage step-down (N7, `tools/leverage_stepdown.py`) and the NATR regime that
decides when TQQQ is held at all (Ultimate). Verdict: in use; decay is a property of the path, so a
target-exposure rule chooses how much leverage to hold, it does not remove the decay. (The migrated metadata
listed order-book, tick and options inputs; none applies.)

## What this page covers

The CSV rates every member *low confidence, reconstructed from the title*; with no method named, this page
researches the task.

## The task and its methods

```text
log(F_T/F_0) = L log(S_T/S_0) - L(L-1)/2 int sigma^2 dt       # Avellaneda & Zhang; TQQQ: 3 sigma^2 a year
exposure levers here: lots x sigma_target / sigma_hat (S4); hold TQQQ or QQQ by regime (N7); in or out by NATR (Ultimate)
```

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily bars | `ohlcv_daily` | σ and regimes (required) | completed sessions | present | — |
| The index's bars | `benchmark_closes` | QQQ-based signals (L15) | as above | present | — |
| The book's lots | `portfolio_state` | rebalancing | at each decision | present | — |

## How it influences the outcome

* **Channel:** size (`sizer`) and whole-book exposure (`regime_filter`).
* **With the grid:** every sale still passes the no-loss guard; a target-exposure rule and a lot-harvesting
  grid pull in different directions.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Volatility-targeted lots | `hf_entry_gated` `vol_target` (S4) | allowed | in use, measured |
| TQQQ/QQQ step-down | `python -m tools.leverage_stepdown --regime natr` (N7) | allowed | built, measured as a harness |
| NATR regime | the Ultimate family | allowed | in use |
| SMA leverage switch | `--regime sma` (V16) | allowed | built; measured with lookahead |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | yes | published (Avellaneda & Zhang 2010); measured (S4, Ultimate) | in scope |
| `index_etfs` | as the signal source | L15 | in scope |

## Evidence

### For

* **Avellaneda & Zhang (2010)**, *SIAM J. Financial Math.* 1: realised variance drives the gap; fees and
  funding predictable. (Abstract and author slides.)
* **Cheng & Madhavan (2009)**: daily rebalancing creates end-of-day flows in the day's direction (C-MS6).
  (Paper; cited in the ledger.)
* **Gayed & Bilello (2016)**: leverage above the 200-day average, T-bills below. (Summary.)

### Against, and what it means here

* Decay is path-dependent, not forecastable away.

### What this repository has measured

* S4 on TQQQ (RK22); Ultimate's NATR regime (29.7% CAGR at 13.7% max DD); V16's SMA switch with lookahead.

## Evaluation

Engine-measured; see RK22 and the Ultimate study.

## Influence ranking

Unrated (the project's own lever set).

## Failure modes

1. **Volatile sideways markets** erode leverage regardless.

## Related and equivalent algorithms

* [Volatility Targeting](../volatility-targeting-risk-scaling.md) (RK22), [Vol-Scaled Trend](../volatility-scaled-trend-following.md)
  (RK2), [10-Month MA](../10-month-moving-average-risk-filter.md) (RK17).
* V16, N7, V18, C-MS6.

## Open questions

* See [docs/research/README.md](../../research/README.md).

## References

Full texts could not be opened from the research environment; each item says what was checked. Not
re-searched in the 2026-12-03 revision.

* Avellaneda, M., Zhang, S. (2010). "Path-Dependence of Leveraged ETF Returns." *SIAM Journal on Financial
  Mathematics* 1, 586–603. Abstract and author slides.
* Cheng, M., Madhavan, A. (2009). "The Dynamics of Leveraged and Inverse ETFs." *Journal of Investment
  Management*. Cited in the ledger.
* Gayed, M., Bilello, C. (2016). "Leverage for the Long Run." Summary in
  [correction-strategies.md](../../research/correction-strategies.md).

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 8427 | Optimal Scholarly Leveraged ETF Rebalancer Ver-28 | Point processes / Recurrent neural networks / Stock volatility | 5380 | 7431 | No |
| 8433 | Ensemble Scholarly Leveraged ETF Rebalancer Ver-48 | Point processes / Recurrent neural networks / Stock volatility | 5381 | 9367 | No |
| 8456 | Optimal Scholarly Leveraged ETF Rebalancer Ver-128 | Point processes / Recurrent neural networks / Stock volatility | 13571 | 13104 | No |
| 8462 | Ensemble Scholarly Leveraged ETF Rebalancer Ver-148 | Point processes / Recurrent neural networks / Stock volatility | 5387 | 7433 | No |
