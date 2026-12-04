---
name: donchian-turtle-channel-breakout
title: Donchian / Turtle Channel Breakout
description: >-
  Buy when price breaks above its N-day high and exit when it breaks below its M-day low
  (the Turtles: 20/10 and 55/20), sized in ATR units with pyramiding and a 2N stop. Strong
  record in commodity futures, weaker in equity indices. As published it needs stops and
  shorts (excluded); reach for its scale-in pyramid, rebuilding inventory on strength after
  a regime exit, or for a long-or-cash breakout regime, which would behave like other
  direction regimes here. Needs daily OHLC bars.
kind: algorithm
id: RK43
rank: 43
family: Trend / breakout
roles: [signal, sizer, regime_filter]
inputs: [ohlcv_daily, realized_volatility]
timeframe: daily
asset_classes: [futures, commodity_etfs, fx, index_etfs, leveraged_etfs]
project_fit: candidate
implemented: research
strategy_ids: []
code: [research.catalog.trend_following:turtle_original_trades, research.strategies.position_sizing:TurtlePyramid]
related: [C-G5, RK1, RK17, RK62, RK67, RK68]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Donchian / Turtle Channel Breakout

**Ledger ID RK43** · rank 43 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Buy when price breaks above its N-day high, sell (or short) when it breaks below its M-day low:
Donchian's channel rule, made famous by the Turtle traders (20-day entry, 10-day exit; 55/20 for
the slow system), with ATR-based units and pyramiding. Channel breakouts have one of the better
academic records in commodity futures: positive net of costs in at least 22 of 28 markets over 48
years (Szakmary et al. 2010). It needs daily OHLC bars. As published it is out of scope (the 2N
stop realises losses; the short side matters in futures). The full Turtle trade is research code;
the in-scope part, the scale-in pyramid (C-G5, `TurtlePyramid`), is research code too. Verdict:
candidate for the pyramid; a long-or-cash Donchian regime would be a direction regime, which
measured poorly on the TQQQ grid (L1).

## The rule

### As published (Faith 2003, "The Original Turtle Trading Rules")

```
entry long:  close > highest high of the last 20 days (system 1) or 55 days (system 2)
exit long:   close < lowest low of the last 10 (or 20) days, or a 2N stop below entry (N = 20-day ATR)
size:        units of 1% equity / N; add a unit every +0.5 N, up to 4 units
(short side mirrors it)
```

Here: `trend_following.turtle_original_trades` (letianzj's port; its "10-day low" exit computes
the max of the highs unless `textbook_exit=True`, ledger §8B) and
`position_sizing.TurtlePyramid` (add a lot every +0.5 N after entry, capped).

### Variants

| Variant | What changes | Source |
|---|---|---|
| Long-or-cash channel regime | in after an N-day high, out after an M-day low | not built |
| Scale-in pyramid only | add on strength, no stop | C-G5 |
| Dual Thrust | range-based breakout levels intraday | RK68 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily OHLC | `ohlcv_daily` | channel highs and lows (required) | completed sessions; act next session | present | — |
| ATR (N) | `realized_volatility` | units, pyramid spacing, stops | completed sessions | present (computed) | — |

## How it influences the outcome

* **Channel:** exposure timing (`signal`, `regime_filter`) and position size (`sizer`, the
  pyramid).
* **Return / drawdown:** catches long trends, pays whipsaw between them.
* **With the grid and the no-loss guard:** the pyramid buys on strength after a regime exit
  instead of at the low, so its lots have higher cost bases; the stop is excluded.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Scale-in pyramid after a regime exit | `position_sizing.TurtlePyramid` | allowed | research code (C-G5) |
| Long-or-cash breakout regime | a `donchian` entry in `trend_regimes` | allowed; each "out" liquidates | not built |
| Full Turtle system | `turtle_original_trades` | excluded: stops, shorts | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `futures` | yes | published (Szakmary et al. 2010, 28 commodity futures) | out of scope |
| `commodity_etfs` | partly | mechanism (the underlying futures trend) | in scope; contango drag |
| `fx` | yes | published (Park & Irwin 2007's early studies) | out of scope |
| `index_etfs`, `leveraged_etfs` | weak | mechanism; Park & Irwin find early stock studies negative | in scope |

## Evidence

### For

* **Szakmary, Shen & Sharma (2010)**, *JBF* 34(2): 48 years, 28 commodity futures; every channel
  and dual-MA parameterisation earned positive mean excess returns net of costs in at least 22 of
  28 markets; robust to data-mining adjustments. (Abstract.)
* **Park & Irwin (2007)**: of 95 modern studies, 56 positive, 20 negative, 19 mixed; profits in
  FX and futures, less in stocks; most studies exposed to data snooping. (Abstract.)

### Against, and what it means here

* Long flat periods; the Turtles' edge has faded since the 1980s.
* The stop and the short side are excluded.
* *For this project:* direction regimes measured CAGR/max DD 0.06–0.63 on the TQQQ grid against
  NATR's 1.30–1.40 (L1).

### What this repository has measured

Nothing on this rule.

## Evaluation

Not evaluated yet; data present. Pre-register `exposure` mode, long from a 55-day-high close to a
20-day-low close (system 2), then 20/10, on the core spread; GLD is the asset where the
literature predicts it works.

## Influence ranking

Unrated.

## Failure modes

1. **Whipsaw** in ranges.
2. **Buying highs:** pyramid lots carry the highest cost bases into the next reversal.
3. **Source bug** in the ported exit unless `textbook_exit=True`.

## Related and equivalent algorithms

* [Time-Series Momentum](time-series-momentum-tsmom.md) (RK1), [10-Month MA](10-month-moving-average-risk-filter.md)
  (RK17), [Dual MA Crossover](dual-moving-average-crossover.md) (RK62): the trend family.
* [ATR-Based Position Sizing](atr-based-position-sizing.md) (RK67): the unit sizing.
* [Dual Thrust Breakout](dual-thrust-breakout.md) (RK68): an intraday breakout.
* C-G5 (scale-in pyramid).

## Open questions

* Does scaling in on strength after a regime exit beat Ultimate's calm re-entry?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Szakmary, A. C., Shen, Q., Sharma, S. C. (2010). "Trend-Following Trading Strategies in
  Commodity Futures: A Re-examination." *Journal of Banking & Finance* 34(2), 409–426. Abstract.
* Park, C.-H., Irwin, S. H. (2007). "What Do We Know About the Profitability of Technical
  Analysis?" *Journal of Economic Surveys* 21(4), 786–826. Abstract.
* Faith, C. (2003). "The Original Turtle Trading Rules" (the CSV's reference, via its ATR-sizing
  row). As transcribed in this repository.
* This repository: `research/catalog/trend_following.py`, `research/strategies/position_sizing.py`,
  ledger C-G5.
