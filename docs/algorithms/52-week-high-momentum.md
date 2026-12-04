---
name: 52-week-high-momentum
title: 52-Week High Momentum
description: >-
  Rank assets by how close the price is to its own 52-week high and favour the nearest
  (George & Hwang); nearness forecasts better than past returns and does not reverse. Reach
  for its single-asset form here: a buy gate or re-entry filter that pauses the grid while
  the fund is far below its high, which is already the Ultimate bear filter's shape. The
  stock ranking needs a stock universe; the single-fund forms need only daily highs and
  closes.
kind: algorithm
id: RK14
rank: 14
family: Trend / momentum (cross-sectional)
roles: [entry_gate, regime_filter, allocator, signal]
inputs: [ohlcv_daily, stock_universe]
timeframe: daily
asset_classes: [individual_stocks, stock_universe, index_etfs, leveraged_etfs]
project_fit: worth_testing
implemented: "yes"
strategy_ids: [rk14_high52, catalog_exposure:high_52w]
code: [research.strategies.signal_gates:FiftyTwoWeekHighGate, research.strategies.signal_gated_sizing:SignalGatedSizing, research.strategies.ultimate_sizing:UltimateSizing]
related: [RK6, RK7, RK1, RK17, RK23]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# 52-Week High Momentum

**Ledger ID RK14** · rank 14 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Rank stocks by how close the current price is to its own 52-week high and buy the closest
(short the farthest in the academic form). George & Hwang (2004) found nearness predicts
returns better than past returns, explains much of ordinary momentum, and does not reverse
later; the usual explanation is anchoring. The stock ranking needs a universe the repository
lacks. The single-asset form needs only daily highs and closes and is built three ways: the
grid buy gate `rk14_high52` (`hf_signal_gated` `high52_gate=near_high`: no new lots while the
close is below 80% of the 252-session high), the exposure book
`catalog_exposure:high_52w`, and the Ultimate strategy's bear filter (calm re-entry only within
50% of the 250-session high), which lifted Calmar from 1.30 to 1.63–1.75 (L12), mostly in 2022.
Verdict: worth testing on its threshold; the caveat is that its one measured benefit comes from
one episode.

## The rule

### As published (George & Hwang 2004)

```
nearness_i(t) = P_i(t) / max(P_i over the past 52 weeks)       # in (0, 1]
monthly: long the top 30% by nearness, short the bottom 30% (academic form)
hold 6 months in overlapping portfolios
```

### Single-asset forms here

* **Grid gate** (`FiftyTwoWeekHighGate`): blocked while last close / highest high of the last
  252 completed sessions < `threshold` (0.8). Selectable as `rk14_high52` on `hf_entry_gated`
  or as `high52_gate=near_high` on `hf_signal_gated`; off by default.
* **Exposure book** (`catalog_exposure`, `catalog_signal: high_52w`): fully held above
  `threshold` 0.9 (binary), or graded linearly between `floor` 0.7 and the threshold.
* **Ultimate bear filter** (`UltimateSizing`, `bear_dd`, `bear_window=250`): calm re-entry
  only while price is within `bear_dd` of the 250-session high.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Industry 52-week high | nearness of industry portfolios | George & Hwang 2004 |
| International | the same ranking in 20 markets | follow-up work (summary) |
| Drawdown governor | the same quantity as the book's own drawdown | RK23 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily highs and closes | `ohlcv_daily` | nearness (required) | from completed sessions; act next session | present | — |
| The market's bars | `benchmark_closes` | nearness on QQQ for TQQQ (optional, L15) | as above | present | — |
| Stock universe | `stock_universe` | the published ranking | members as of each date | missing | ask the user (roadmap §5) |

## How it influences the outcome

* **Channel:** as a gate (`entry_gate`), whether the grid may add lots; as a filter
  (`regime_filter`), when the exposure book or Ultimate's calm sleeve may re-enter.
* **Return:** misses buying in the early part of a recovery from a deep drawdown.
* **Drawdown:** stops the grid accumulating inventory deep in a bear; a TQQQ bear (−82% in 2022)
  is exactly when a grid's lots need the largest recoveries.
* **With the grid and the no-loss guard:** the gate never sells, so it only shapes inventory; as
  Ultimate's re-entry filter it delays calm re-entry after a regime exit.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Buy gate on the grid | `strategy_id: rk14_high52`, `signal_params: "threshold=0.8,window=252"` | allowed | built, unmeasured |
| Re-entry filter (Ultimate) | `ultimate`, `bear_dd` | allowed | built, measured (L12) |
| Long-or-cash exposure book | `catalog_exposure`, `catalog_signal: high_52w` | allowed (signal exits) | built, unmeasured |
| Stock ranking | — | allowed; needs a universe | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `individual_stocks`, `stock_universe` | yes | published (George & Hwang 2004, US 1963–2001; 18 of 20 markets in follow-ups) | in scope; universe missing |
| `index_etfs` | partly | mechanism (anchoring on index highs); measured as a filter on TQQQ (L12) | in scope |
| `leveraged_etfs` | partly | measured (Ultimate bear filter on TQQQ) | in scope; compute on QQQ per L15 |

## Evidence

### For

* **George & Hwang (2004)**, US stocks 1963–2001: nearness dominates and improves on past
  returns as a forecaster, and its predictions do not reverse. (Abstract.)
* International work reports profits in 18 of 20 markets, significant in 10. (Search-result
  summary.)

### Against, and what it means here

* **Crowding near highs** late in bull markets; momentum-style crashes after panics (Daniel &
  Moskowitz 2016).
* **Sample sensitivity** (the CSV's caveat); overlapping 6-month holdings blur turnover.
* *For this project:* the measured filter's benefit is mostly 2022.

### What this repository has measured

* **Ultimate bear filter** (L12, exp5): calm re-entry within 50% of the 250-session high lifted
  Calmar from 1.30 to 1.63–1.75 and turned 2022 from −10.8% to about flat; found by studying
  2022 ([ultimate-algorithm.md](../research/ultimate-algorithm.md)).
* The `rk14_high52` gate and `catalog_exposure:high_52w` are unmeasured.

## Evaluation

Not evaluated yet; data present. Pre-register: `exposure` mode, decision = 1 while close / 252-
session high ≥ threshold, thresholds 0.8 (the gate's default), 0.9 (the exposure book's) and
0.5 (Ultimate's), on the core spread, TQQQ also from QQQ's nearness. The engine question is the
threshold on the Ultimate bear filter outside 2022.

## Influence ranking

Unrated.

## Failure modes

1. **Fast recoveries:** after a deep fall the fund stays far below its high through the rebound,
   so the gate keeps the grid out of the best buying.
2. **One-episode evidence** for the filter on TQQQ.
3. **Threshold choice** decides whether it is ever shut outside a bear.

## Related and equivalent algorithms

* [12-1 Momentum](12-1-momentum-skip-month.md) (RK6) and
  [Cross-Sectional Momentum](cross-sectional-momentum.md) (RK7): the ranking family.
* [Drawdown-Aware De-Risking Governor](drawdown-aware-de-risking-governor.md) (RK23): the same
  quantity applied to the book rather than the price.
* [10-Month Moving-Average Risk Filter](10-month-moving-average-risk-filter.md) (RK17): another
  slow single-asset filter.

## Open questions

* Does `bear_dd` 0.2 / 0.3 / 0.5 on QQQ's price help outside 2022?
* Does the grid gate at 0.8 cost more harvest in 2020's rebound than it saves in 2022?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* George, T. J., Hwang, C.-Y. (2004). "The 52-Week High and Momentum Investing." *Journal of
  Finance* 59(5), 2145–2176. Abstract (the CSV's reference).
* Daniel, K., Moskowitz, T. (2016). "Momentum Crashes." *Journal of Financial Economics*
  122(2), 221–247. Abstract.
* This repository: `research/strategies/signal_gates.py`,
  `research/strategies/catalog_exposure_sizing.py`,
  [ultimate-algorithm.md](../research/ultimate-algorithm.md) (L12, exp5).
