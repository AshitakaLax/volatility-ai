---
name: fixed-fractional-fixed-dollar-risk
title: Fixed Fractional / Fixed Dollar Risk
description: >-
  Risk a fixed fraction of equity, or a fixed dollar amount, per trade, sizing by the stop
  distance (Vince's fixed fraction). Its fixed-fraction half is the grid's base sizing (V1,
  `FixedPortfolioPercentage`) and fixed-dollar lots are what the studies found the cheaper
  risk; the stop-distance half does not apply, since the grid uses no stops. A fixed fraction
  shrinks lots near the bottom. Needs only the book's equity.
kind: algorithm
id: RK194
rank: 194
family: Position sizing
roles: [sizer]
inputs: [portfolio_state]
timeframe: daily
asset_classes: [leveraged_etfs, index_etfs, individual_stocks, futures, fx, crypto]
project_fit: in_use
implemented: "yes"
strategy_ids: [fixed]
code: [research.strategies.size_calculators:FixedPortfolioPercentage]
related: [V1, RK67, RK134, RK23]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Fixed Fractional / Fixed Dollar Risk

**Ledger ID RK194** · rank 194 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Risk a fixed fraction of equity, or a fixed dollar amount, per trade, sizing by the stop distance. It is the
standard position-sizing rule of trading texts (Vince 1990), an accounting rule rather than an empirical
claim. It needs only the book's equity. Its fixed-fraction half is the grid's base sizing (V1,
`FixedPortfolioPercentage`, registered as `fixed`); its stop-distance half needs a stop, which the no-loss
rule replaces with lot targets and the regime exit. The studies here found fixed-dollar lots the cheaper
risk: compounding Daily Ultimate's lots left its return at 0.160% a session and doubled its drawdown to
59.9%. Verdict: in use; nothing further to build.

## The rule

```
fixed fraction: lot value = f x equity (V1)
fixed dollar:   lot value = constant
stop form:      shares = (f x equity) / (entry - stop)      # not used: no stops
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| ATR units | risk per ATR | RK67 |
| Kelly fraction | growth-optimal f | RK134 |
| Drawdown throttle | f falls with drawdown | RK23 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| The book's equity | `portfolio_state` | lot value (required) | at the decision bar | present | — |

## How it influences the outcome

* **Channel:** size (`sizer`).
* **Return / drawdown:** a fixed fraction compounds both; fixed dollars hold risk constant in dollars,
  which kept drawdown lower in the studies.
* **With the grid:** never sells; a fixed fraction shrinks lots near the bottom of a drawdown.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Fixed-fraction lots | `strategy_id: fixed` (V1) | allowed | built |
| Fixed-dollar lots | the HF family's default dollar lots | allowed | built, measured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any | as an accounting rule | practitioner (Vince 1990) | in scope where long-only |

## Evidence

### For

* Practitioner standard (Vince 1990); no evidence is needed for an accounting rule.

### Against, and what it means here

* A fixed fraction grows bets after wins and shrinks them after losses.

### What this repository has measured

* Compounding vs fixed-dollar lots in Daily Ultimate: 0.160% a session either way, drawdown 29.9% →
  59.9% when compounded ([daily-ultimate.md](../research/daily-ultimate.md); README lesson "Fixed-dollar
  lots are the cheaper risk").

## Evaluation

Not applicable: a constant fraction has no timing for the screen to measure.

## Influence ranking

Unrated.

## Failure modes

1. **Compounding drawdowns** with fractional lots.

## Related and equivalent algorithms

* [ATR-Based Position Sizing](atr-based-position-sizing.md) (RK67), [Fractional Kelly](fractional-kelly-position-sizing.md)
  (RK134), [Drawdown-Aware Governor](drawdown-aware-de-risking-governor.md) (RK23).
* V1.

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Vince, R. (1990). *Portfolio Management Formulas*. Wiley. Standard reference.
* This repository: `research/strategies/size_calculators.py`, [daily-ultimate.md](../research/daily-ultimate.md).
