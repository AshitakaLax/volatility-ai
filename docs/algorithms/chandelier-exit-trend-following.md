---
name: chandelier-exit-trend-following
title: Chandelier Exit Trend Following
description: >-
  A volatility-scaled trailing stop: exit a long when price falls k × ATR (commonly 3 × ATR(22))
  below the highest high since entry. As a stop it realises losses and is excluded; reach for
  it as a profit-only trail on lots already past their target, floored at the target, as a
  sell policy beside the existing trailing and PSAR exits. No published performance study
  exists. Needs daily or intraday OHLC bars.
kind: algorithm
id: RK38
rank: 38
family: Trend / exit
roles: [exit_rule]
inputs: [ohlcv_daily, realized_volatility, portfolio_state]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, futures, commodity_etfs]
project_fit: candidate
implemented: partial
strategy_ids: []
code: [research.optimization.trailing_target:TrailingTargetPolicy, research.strategies.grid_lifecycle:psar_profit_exits]
related: [V10, Q8, RK70, RK44, RK67]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Chandelier Exit Trend Following

**Ledger ID RK38** · rank 38 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

A volatility-scaled trailing stop: for a long position, exit when price falls a multiple of ATR
below the highest high since entry; it "hangs" from the high like a chandelier. Credited to Chuck
LeBeau and popularised by Alexander Elder, it is an exit rule rather than a strategy, and no
published study of its performance was found by two searches. It needs OHLC bars and the lot's
own history. The stop form sells below cost and is excluded; applied only to lots already above
their target, with the trail floored at the target, it is a profit-only exit. The project has two
relatives (V10's `TrailingTargetPolicy`, available as the `trailing` sell policy, and
`grid_lifecycle.psar_profit_exits`) but no ATR chandelier. Verdict: candidate as a sell policy;
the caveat is that trailing exits delay recycling capital, and whether they pay on the grid is
unmeasured.

## The rule

### As practised (LeBeau; Elder 2002)

```
long stop_t = max over the trade (HighestHigh(22) - 3 x ATR(22))     # ratchet: never lowered
exit when close < stop_t
profit-only variant (this project): apply only to a lot whose price is above its profit target;
the stop is then floored at the target, so the exit cannot sell below it
```

The 22 / 3.0 defaults are a modern convention, not confirmed in LeBeau's text.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Percentage trail | a fixed % instead of k × ATR | V10 `trailing` sell policy |
| Parabolic SAR exit | an accelerating stop | Q8, RK70 (`psar_profit_exits`) |
| Supertrend | ATR bands from the median price | RK44 |
| Volatility-scaled target | target scaled by volatility rather than a trail | `vol_scaled_target` sell policy |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| OHLC bars | `ohlcv_daily` (or `ohlcv_intraday`) | highest high, ATR (required) | completed bars | present | — |
| ATR | `realized_volatility` | the trail width | completed bars | present (computed) | — |
| The lot's entry, target, high since entry | `portfolio_state` | the ratchet and the floor | at the decision bar | present | — |

## How it influences the outcome

* **Channel:** exit timing (`exit_rule`).
* **Return:** lets winners run past the target; gives back k × ATR on every exit.
* **Turnover:** fewer, later sells; capital recycles more slowly into new lots.
* **With the no-loss guard:** the profit-only form never sells below the target, so the guard is
  never tested; the stop form would be refused (or need the regime exit).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Profit-only ATR trail | a `chandelier` sell policy in `research/composition/exits.py`, paired with any buy via `composed` | allowed | not built |
| Percentage trail | `composed` with `sell: trailing` | allowed | built (V10) |
| PSAR profit exit | `grid_lifecycle.psar_profit_exits` | allowed | research code |
| Stop-loss | — | excluded: sells below cost | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `futures`, `commodity_etfs` | yes as part of trend systems | practitioner | futures out of scope |
| `index_etfs`, `leveraged_etfs`, `individual_stocks` | unknown | mechanism (any trending asset) | in scope |

## Evidence

### For

* Attribution to LeBeau (with Lucas, *Computer Analysis of the Futures Markets*, 1992) and Elder
  (2002) is consistent across secondary sources. (Summaries.)

### Against, and what it means here

* **No performance study found** by two searches; it is evaluated only inside trend systems.
* Gaps through the stop; an un-ratcheted version can lower its stop as ATR rises.

### What this repository has measured

Nothing on the chandelier. Related trailing exits (V10) are built; their head-to-head with the
fixed target on the champion is part of the pending buy × sell matrix
([buy-sell-composition.md](../research/buy-sell-composition.md)).

## Evaluation

Not evaluated. An exit has no standalone exposure analogue; the test is the engine layer: the
champion's buy with `sell: chandelier` (22 / 3.0, then 10 / 2.0) against `fixed_target` and
`trailing`.

## Influence ranking

Unrated.

## Failure modes

1. **Slower capital recycling:** a lot held past target blocks new lots under a cash limit.
2. **Gaps** jump the trail, though the floor still protects the target.

## Related and equivalent algorithms

* [Parabolic SAR Trend Stop](parabolic-sar-trend-stop.md) (RK70): equivalent role, different trail.
* [Supertrend ATR-Band Trend Following](supertrend-atr-band-trend-following.md) (RK44): ATR bands as
  a regime.
* [ATR-Based Position Sizing](atr-based-position-sizing.md) (RK67): the same ATR on the sizing side.
* V10 (trailing target), Q8 (PSAR).

## Open questions

* Do trailing exits on winners add more than they cost in delayed recycling?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* LeBeau, C., Lucas, D. W. (1992). *Computer Analysis of the Futures Markets*. Attribution only,
  via secondary sources.
* Elder, A. (2002). *Come Into My Trading Room*. Wiley. Attribution only.
* Practitioner descriptions (e.g. LuxAlgo, NexusFi) found by search.
* This repository: `research/strategies/grid_lifecycle.py`, `research/optimization/trailing_target.py`,
  `research/composition/exits.py`, ledger V10.
