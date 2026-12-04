---
name: atr-based-position-sizing
title: ATR-Based Position Sizing
description: >-
  Size each position so that one ATR move (or the distance to a stop) costs a fixed fraction of
  equity; the Turtle unit is 1% of equity over the 20-day ATR. Reach for it as a
  volatility-normalised lot sizer on the grid (`rk67_atr_sizing`); the stop-distance form is
  excluded. It overlaps the grid's existing volatility sizers (S4, V7), ignores gaps, and does
  not cap total open exposure across many lots. Needs daily OHLC bars.
kind: algorithm
id: RK67
rank: 67
family: Position sizing / volatility
roles: [sizer]
inputs: [ohlcv_daily, realized_volatility]
timeframe: daily
asset_classes: [futures, commodity_etfs, index_etfs, leveraged_etfs, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [rk67_atr_sizing]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:AtrSizer, research.strategies.position_sizing:turtle_unit_shares, research.strategies.position_sizing:turtle_atr]
related: [RK22, RK2, RK43, C-G5, V7, S4, RK194]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# ATR-Based Position Sizing

**Ledger ID RK67** · rank 67 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Size each position so that a move of one ATR (average true range), or the distance to a stop, costs a
fixed fraction of equity. The Turtles' unit is 1% of equity divided by N, the 20-day ATR in dollars
(Faith 2003); it equalises risk across instruments and over time. It needs daily OHLC bars. The
stop-distance form needs price stops, which the loss policy excludes. The volatility normalisation is
built as the grid sizer `rk67_atr_sizing` (`signal_library.AtrSizer`), unmeasured, and as Turtle units
for the C-G5 pyramid; the grid already has two volatility sizers (S4's target, V7's ratio). Verdict:
candidate, but little new: the caveat is that per-lot sizing does not cap the grid's real risk, the
total of many open lots.

## The rule

### As practised (Faith 2003)

```
N = 20-day ATR (Wilder smoothing)
dollar volatility = N x point value
unit (shares) = (risk fraction x equity) / dollar volatility        # Turtles: 1%
stop form: shares = (risk fraction x equity) / (entry - stop)
```

Here: `AtrSizer` scales each grid lot by a reference ATR over the current one (completed sessions),
clamped; `position_sizing.turtle_unit_shares` / `turtle_atr` implement the Turtle unit.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Volatility target | annualised realised σ instead of ATR | S4 (RK22) |
| Volatility ratio | fast/slow σ | V7 |
| Fixed fractional | a fixed risk fraction per trade | RK194 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily OHLC | `ohlcv_daily` | ATR (required) | completed sessions | present | — |
| ATR | `realized_volatility` | N | completed sessions | present (computed) | — |

## How it influences the outcome

* **Channel:** size (`sizer`).
* **Return / drawdown:** smaller lots when ranges widen, so less inventory in volatile declines and
  less harvest in rebounds; scales return and drawdown together unless ATR is informative (L4's
  lesson for size-only levers).
* **With the grid:** never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid lot sizer | `strategy_id: rk67_atr_sizing` | allowed | built, unmeasured |
| Buy policy in composition | `composed`, `buy: rk67_atr_sizing` | allowed | built, unmeasured |
| Turtle pyramid units | `position_sizing.TurtlePyramid` (C-G5) | allowed | research code |
| Stop-distance sizing | — | excluded: needs stops | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `futures`, `commodity_etfs` | yes (practitioner home) | practitioner (Faith 2003) | futures out of scope |
| `index_etfs`, `leveraged_etfs`, `individual_stocks` | mechanism | volatility clustering | in scope |

## Evidence

### For

* **Faith (2003)**: the unit definition, with pyramiding by half an N and a 2N stop. (Practitioner
  document, as transcribed in `trend_following.turtle_original_trades`.)
* Sizing by volatility is the mechanism behind volatility targeting (RK22), which has published
  support.

### Against, and what it means here

* Gaps and slippage exceed planned risk; ATR is backward-looking (the CSV's caveat).
* Per-trade sizing does not cap total exposure across many open lots.
* No study of ATR sizing on its own was found.

### What this repository has measured

Nothing on ATR sizing. S4 (the same idea with realised σ) measured on TQQQ: see RK22.

## Evaluation

Not evaluated. A constant multiplier has no timing; screen `exposure` mode with decision = clamp(ATR_ref
/ ATR) and `--max-exposure 2` to see whether ATR-timed size beats its null. Engine: `rk67_atr_sizing`
against S4 on the same base.

## Influence ranking

Unrated.

## Failure modes

1. **Gaps** beyond one ATR.
2. **Aggregate exposure** unbounded across lots.

## Related and equivalent algorithms

* [Volatility Targeting](volatility-targeting-risk-scaling.md) (RK22): equivalent with a different σ.
* [Volatility-Scaled Trend Following](volatility-scaled-trend-following.md) (RK2).
* [Donchian / Turtle](donchian-turtle-channel-breakout.md) (RK43): the system the unit came from.
* [Fixed-Fractional Risk](fixed-fractional-fixed-dollar-risk.md) (RK194).

## Open questions

* Does ATR sizing differ from S4 on TQQQ once both are causal?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Faith, C. (2003). "The Original Turtle Trading Rules." The CSV's reference. Not opened; the rule as
  transcribed in `research/catalog/trend_following.py`.
* Wilder, J. W. (1978). *New Concepts in Technical Trading Systems*. (ATR; not re-checked.)
* This repository: `research/strategies/position_sizing.py`, `research/strategies/signal_library.py`,
  ledger C-G5, V7, S4.
