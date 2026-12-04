---
name: multi-timeframe-trend-agreement
title: Multi-Timeframe Trend Agreement
description: >-
  Hold only while short-, medium- and long-horizon trend signals agree (Elder's Triple Screen;
  e.g. 1-, 3- and 12-month momentum all positive). Reach for it as a slow long-or-cash regime
  or grid gate (`rk78_mtf_trend`, `catalog_exposure:multi_timeframe`); the literature averages
  horizons rather than requiring agreement, and no study of the all-agree form exists. Each
  confirmation adds lag, and direction regimes measured poorly here. Needs daily closes.
kind: algorithm
id: RK78
rank: 78
family: Trend / multi-horizon
roles: [regime_filter, entry_gate, signal]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, futures, fx, commodity_etfs, bond_etfs]
project_fit: candidate
implemented: "yes"
strategy_ids: [rk78_mtf_trend, catalog_exposure:multi_timeframe]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:MultiTimeframeTrendGate, research.catalog.technical_ml:multi_timeframe_trend]
related: [RK1, RK2, RK64, RK62]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Multi-Timeframe Trend Agreement

**Ledger ID RK78** · rank 78 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Hold a directional position only when short-, medium- and long-horizon trend signals agree (Elder's
"Triple Screen" is the practitioner form). It trades less and enters later than any single signal. The
academic literature usually *averages* horizons rather than requiring agreement: Hurst, Ooi & Pedersen
(2017) combine 1-, 3- and 12-month TSMOM, profitable in every decade since 1880; no study of the
all-must-agree form was found. It needs only daily closes. Built and unmeasured as the grid gate
`rk78_mtf_trend` (`MultiTimeframeTrendGate`, horizons 21/63/252) and as
`catalog_exposure:multi_timeframe` (`mode: agree` or `average`). Verdict: candidate with low
expectations: direction regimes lose to the volatility regime here (L1), and agreement makes them
slower.

## The rule

### As practised (Elder 1993) and published (Hurst et al. 2017)

```
signals: s_short, s_medium, s_long in {+1, -1}   # e.g. 1-, 3-, 12-month TSMOM, or weekly/daily/intraday
agreement form: position = +1 only when all three are +1 (long-or-cash); exit when any turns -1
averaging form (the literature's): weight = mean(s_short, s_medium, s_long)
no unfinished higher-timeframe bar may inform a lower-timeframe decision
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Averaging | the share of horizons positive | Hurst et al. 2017; `mode: average` |
| Triple Screen | weekly trend, daily oscillator, intraday entry | Elder 1993 |
| Ribbon | many averages stacked | RK64 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | each horizon's sign (required) | completed sessions; act next session | present | — |
| The market's closes | `benchmark_closes` | signals from QQQ for TQQQ (optional, L15) | as above | present | — |

## How it influences the outcome

* **Channel:** whole-book exposure (`regime_filter`) or buy permission (`entry_gate`).
* **Return / drawdown:** out earlier than a 12-month rule (the short horizon breaks first), in later
  (all must agree).
* **With the grid:** a gate never sells; as an exposure book "off" is a signal exit.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk78_mtf_trend`, `signal_params: "horizons=21,63,252"` | allowed | built, unmeasured |
| Exposure book | `catalog_exposure`, `catalog_signal: multi_timeframe`, `catalog_params: "mode=average"` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `futures`, `fx` | yes (averaging form) | published (Hurst et al. 2017) | out of scope |
| `index_etfs`, `bond_etfs`, `commodity_etfs` | yes (averaging form) | published (index, bond, commodity futures in Hurst et al.) | in scope |
| `leveraged_etfs` | poorly as a regime, by analogy | measured for direction regimes (L1) | in scope |

## Evidence

### For

* **Hurst, Ooi & Pedersen (2017)**, *JPM* 44(1): combined 1-, 3- and 12-month TSMOM profitable in every
  decade since 1880. (Abstract and summaries; combination weights not verified.)
* **Elder (1993)**: Triple Screen, first in *Futures* magazine, April 1986. (Secondary sources.)

### Against, and what it means here

* **No study of the agreement form.**
* Higher-timeframe leakage is the usual bug (the CSV's caveat); every confirmation adds lag.

### What this repository has measured

Nothing on this rule. Direction regimes on the TQQQ grid: L1.

## Evaluation

Not evaluated yet; data present. Pre-register `exposure` mode, agree and average forms, horizons
21/63/252, on the core spread, TQQQ from QQQ too; compare with RK1's single 252-session signal.

## Influence ranking

Unrated.

## Failure modes

1. **Late re-entry** after a bottom.
2. **Leakage** of unfinished higher-timeframe bars.

## Related and equivalent algorithms

* [Time-Series Momentum](time-series-momentum-tsmom.md) (RK1) and [Vol-Scaled Trend](volatility-scaled-trend-following.md)
  (RK2): one horizon.
* [Triple EMA Ribbon](triple-ema-moving-average-ribbon.md) (RK64), [Dual MA Crossover](dual-moving-average-crossover.md)
  (RK62).

## Open questions

* Does the averaging form flip less than the single 12-month signal?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Hurst, B., Ooi, Y. H., Pedersen, L. H. (2017). "A Century of Evidence on Trend-Following
  Investing." *Journal of Portfolio Management* 44(1), 15–29. Abstract and summaries.
* Elder, A. (1993). *Trading for a Living*. Wiley. Secondary descriptions.
* This repository: `research/strategies/signal_library.py`, `research/catalog/technical_ml.py`,
  [ultimate-algorithm.md](../research/ultimate-algorithm.md) (L1).
