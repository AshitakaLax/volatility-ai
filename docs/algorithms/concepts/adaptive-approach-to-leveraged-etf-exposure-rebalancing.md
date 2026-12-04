---
name: adaptive-approach-to-leveraged-etf-exposure-rebalancing
title: Adaptive approach to leveraged ETF exposure rebalancing
description: >-
  Concept page for ranked-list rows that adapt a leveraged ETF's target exposure to recent data.
  Adapting leverage to volatility is the evidence-backed version: decay grows with realised
  variance, and volatility-managed equity exposure showed higher Sharpe ratios and milder left
  tails. The project runs it as volatility-targeted grid lots (S4, measured on TQQQ) and as the
  NATR regime. Re-fitted parameters chase the recent past unless tested out of sample. Needs
  daily bars.
kind: concept
rank: 8500
family: Leveraged ETF exposure rebalancing
roles: [sizer, regime_filter]
inputs: [ohlcv_daily, benchmark_closes, realized_volatility]
timeframe: daily
asset_classes: [leveraged_etfs, index_etfs]
project_fit: in_use
implemented: "yes"
strategy_ids: [hf_entry_gated, ultimate]
code: [research.strategies.gated_local_reference_sizing:GatedLocalReferenceSizing, research.strategies.natr_regime:calm_by_date, tools/leverage_stepdown.py]
related: [RK22, RK2, RK54, V18, N7, V16]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Adaptive approach to leveraged ETF exposure rebalancing

**Concept page** · shared by **5** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #8,500) ·
researched 2026-10-30 · revised 2026-12-03

## At a glance

The member rows carry no executable rule, so this page researches the task with the method: hold a target
exposure through a leveraged ETF with parameters or thresholds that adapt to recent data. Adapting leverage to
volatility is the evidence-backed version: decay grows with realised variance (Avellaneda & Zhang 2010), and
volatility-managed equity exposure has shown higher Sharpe ratios (Moreira & Muir 2017) and milder left tails
(Harvey et al. 2018). It needs daily bars. The project runs it: volatility-targeted grid lots (S4; on TQQQ the
correction-optimal target 0.45 gave 25.81% CAGR at 44.38% max DD against the control's 25.02% / 44.88%,
RK22) and the NATR regime with its adaptive threshold (Ultimate). Verdict: in use; re-fitted parameters chase
the recent past unless the adaptation is tested out of sample.

## What this page covers

The CSV rates every member *low confidence, reconstructed from the title*; this page researches what the
members share: adaptive leverage.

## The task and its methods

See [Model for leveraged ETF exposure rebalancing](model-for-leveraged-etf-exposure-rebalancing.md) and
[Volatility Targeting](../volatility-targeting-risk-scaling.md) (RK22).

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily bars | `ohlcv_daily` | σ̂ and NATR (required) | completed sessions | present | — |
| The index's bars | `benchmark_closes` | QQQ-based signals (L15) | as above | present | — |
| Realized volatility | `realized_volatility` | σ̂ | trailing | present | — |

## How it influences the outcome

* **Channel:** size (`sizer`) and exposure (`regime_filter`).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Volatility-targeted lots | `hf_entry_gated` `vol_target` | allowed | in use, measured |
| NATR regime | the Ultimate family | allowed | in use |
| Step-down harness | `tools/leverage_stepdown.py` (N7) | allowed | built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | yes | published and measured | in scope |
| `index_etfs` | signal source; V18 on RSP | measured | in scope |

## Evidence

### For

* **Avellaneda & Zhang (2010)**: decay from realised variance. (Abstract.)
* **Moreira & Muir (2017)**: 4.9% annual alpha on the market. (Abstract.)
* **Harvey et al. (2018)**: higher Sharpe, milder tails. (Abstract.)

### Against, and what it means here

* **Cederburg et al. (2020)**: real-time volatility management often fails (RK22).
* Decay is path-dependent.

### What this repository has measured

* S4 on TQQQ (RK22); V18 on RSP; Ultimate.

## Evaluation

Engine-measured; see RK22.

## Influence ranking

Unrated.

## Failure modes

1. **Chasing** recent volatility.

## Related and equivalent algorithms

* [Volatility Targeting](../volatility-targeting-risk-scaling.md) (RK22), [Vol-Scaled Trend](../volatility-scaled-trend-following.md)
  (RK2), [Volatility-Managed Factors](../volatility-managed-factor-portfolio.md) (RK54).
* V16, N7, V18.

## Open questions

* See RK22.

## References

Full texts could not be opened from the research environment; each item says what was checked. Not
re-searched in the 2026-12-03 revision.

* Avellaneda, M., Zhang, S. (2010). *SIAM Journal on Financial Mathematics* 1, 586–603. Abstract.
* Moreira, A., Muir, T. (2017). "Volatility-Managed Portfolios." *Journal of Finance* 72(4), 1611–1644.
  Abstract.
* Harvey, C. R., et al. (2018). "The Impact of Volatility Targeting." *JPM* 45(1), 14–33. Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 8500 | Adaptive Scholarly Leveraged ETF Rebalancer Alpha-63 | Topological data analysis / Persistent homology / Stock pairs | 2084 | 9372 | No |
| 8540 | Adaptive Scholarly Leveraged ETF Rebalancer Alpha-163 | Topological data analysis / Persistent homology / Stock pairs | 2095 | 7436 | No |
| 8580 | Adaptive Scholarly Leveraged ETF Rebalancer Alpha-263 | Topological data analysis / Persistent homology / Stock pairs | 11274 | 13110 | No |
| 8620 | Adaptive Scholarly Leveraged ETF Rebalancer Alpha-363 | Topological data analysis / Persistent homology / Stock pairs | 2114 | 9378 | No |
| 8660 | Adaptive Scholarly Leveraged ETF Rebalancer Alpha-463 | Topological data analysis / Persistent homology / Stock pairs | 2125 | 7441 | No |
