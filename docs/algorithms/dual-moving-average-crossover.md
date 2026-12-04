---
name: dual-moving-average-crossover
title: Dual Moving Average Crossover
description: >-
  Long while a fast moving average is above a slow one (50/200 is the golden cross), out
  otherwise. The oldest systematic trend rule and, in general form, equivalent to time-series
  momentum. Reach for it as a long-or-cash regime or grid buy gate (`rk62_ma_cross`), expecting
  it to sit with the other direction regimes, which measured poorly on the TQQQ grid. Early
  evidence was re-tested for data snooping. Needs daily closes.
kind: algorithm
id: RK62
rank: 62
family: Trend / moving average
roles: [regime_filter, entry_gate, signal]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, commodity_etfs, futures, fx, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [rk62_ma_cross]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:MovingAverageCrossGate, research.catalog.je_suis_tm:macd_crossover, research.strategies.tactical_allocation:faber_targets]
related: [RK1, RK17, RK46, RK64, Q1, C-E2]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Dual Moving Average Crossover

**Ledger ID RK62** · rank 62 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Long while a short moving average is above a long one (50/200, the "golden cross"), flat or short
below. It is the oldest systematic trend rule and, in general form, the same family as time-series
momentum (Levine & Pedersen 2016). Brock, Lakonishok & LeBaron's (1992) early support was re-tested
for data snooping by Sullivan, Timmermann & White (1999). It needs only daily closes. It is built as
the grid buy gate `rk62_ma_cross` (`MovingAverageCrossGate`), unmeasured; Faber TAA's 20/200 and
quant-trading's crossover are research code. Verdict: candidate, expected to behave like MACD (an
EMA crossover), which as a causal regime on the TQQQ grid measured CAGR/max DD 0.12–0.26 against
NATR's 1.30–1.40 (L1); the test is cheap and would close the question.

## The rule

### As practised (Brock et al. 1992)

```
fast = SMA(close, n_fast); slow = SMA(close, n_slow)      # e.g. 50 / 200, or 20 / 200
risk-on while fast > slow; act at the next session
```

Here: `MovingAverageCrossGate` blocks the grid's new lots while the fast average is below the slow
one on completed sessions.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Price vs one SMA | the fast "average" is the close | RK17 |
| EMA crossover / MACD | exponential averages | RK46 |
| Ribbon | many averages stacked | RK64 |
| Faber TAA | 20/200 per asset | C-E2 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | the averages (required) | after the close; act next session | present | — |
| The market's closes | `benchmark_closes` | the cross on QQQ for TQQQ (optional, L15) | as above | present | — |

## How it influences the outcome

* **Channel:** whole-book exposure (`regime_filter`) or buy permission (`entry_gate`).
* **Return / drawdown:** late out, late in; whipsaw around the cross.
* **With the grid:** as a gate it only pauses buying; as a regime exit each "out" liquidates lots.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk62_ma_cross`, `signal_params: "fast=50,slow=200"` | allowed | built, unmeasured |
| Buy policy in composition | `composed`, `buy: rk62_ma_cross` | allowed | built, unmeasured |
| Regime for the grid | a `dual_sma` entry in `trend_regimes.TREND_METHODS` | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | historically | published (Dow, Brock et al. 1992) | in scope |
| `leveraged_etfs` | poorly as a grid regime (by analogy) | measured for MACD (L1) | in scope |
| `commodity_etfs`, `futures`, `fx` | yes | published (Szakmary et al. 2010 for dual MA in futures) | futures/fx out of scope |
| `individual_stocks` | weak | mechanism | in scope |

## Evidence

### For

* **Brock, Lakonishok & LeBaron (1992)**: 26 moving-average and range-break rules on ~90 years of the
  Dow all beat cash. (As described by Sullivan et al.)
* **Szakmary, Shen & Sharma (2010)**: dual-MA rules positive net of costs in most commodity futures.
  (Abstract; see RK43.)

### Against, and what it means here

* **Sullivan, Timmermann & White (1999)**: re-tested the rule universe with White's Reality Check on
  100 years of the Dow. (Abstract; whether the original significance survives out of sample is not
  stated in the abstract.)
* Lag, whipsaw, free windows (the CSV's caveat: the Zipline example is "instructional").

### What this repository has measured

Not this rule. MACD gating the TQQQ grid, causal: 0.12–0.26 CAGR/max DD vs 1.30–1.40 for NATR (L1).

## Evaluation

Not evaluated yet; data present. Pre-register `exposure` mode, 50/200 (published), 20/200, 10/50, on
the core spread, TQQQ from QQQ's averages too; engine: `rk62_ma_cross` against `signal: off`.

## Influence ranking

Unrated.

## Failure modes

1. **Whipsaw** at the cross in sideways markets.
2. **Late** at both turns.

## Related and equivalent algorithms

* [Time-Series Momentum](time-series-momentum-tsmom.md) (RK1): equivalent family.
* [10-Month MA Risk Filter](10-month-moving-average-risk-filter.md) (RK17),
  [MACD](macd-signal-line-crossover.md) (RK46), [Triple EMA Ribbon](triple-ema-moving-average-ribbon.md)
  (RK64): variants.
* Q1, C-E2.

## Open questions

* Does it differ from MACD as a regime once both are causal?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Brock, W., Lakonishok, J., LeBaron, B. (1992). "Simple Technical Trading Rules and the Stochastic
  Properties of Stock Returns." *Journal of Finance* 47(5), 1731–1764. As summarised by Sullivan et
  al.
* Sullivan, R., Timmermann, A., White, H. (1999). "Data-Snooping, Technical Trading Rule
  Performance, and the Bootstrap." *Journal of Finance* 54(5), 1647–1691. Abstract.
* Levine, A., Pedersen, L. H. (2016). "Which Trend Is Your Friend?" *Financial Analysts Journal*
  72(3), 51–66. Abstract.
* The CSV's own references: zipline, vectorbt.
