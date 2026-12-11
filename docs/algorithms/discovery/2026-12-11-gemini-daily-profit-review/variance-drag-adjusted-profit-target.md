---
candidate: D57
name: variance-drag-adjusted-profit-target
title: Variance-drag-adjusted profit target
description: >-
  A leveraged-ETF lot's profit target that falls by the volatility drag the fund has suffered
  since the lot was bought (3 times QQQ's realised variance for TQQQ, from Avellaneda & Zhang's
  2010 formula). Equivalently, the target is measured on the underlying's move rather than
  the fund's. A no-loss sell policy that lets lots bought before choppy stretches sell
  once QQQ has recovered, instead of waiting for TQQQ to make up its drag. Needs
  QQQ's daily closes and the book's lots.
family: Exits / leveraged-ETF targets
roles: [exit_rule]
inputs: [ohlcv_daily, portfolio_state, ohlcv_intraday]
timeframe: daily
asset_classes: [leveraged_etfs]
proposed_fit: worth_testing
evidence: none
related: [X10, RK319, C-X2]
aspect: exit
discovered: "2026-12-11"
batch: 2026-12-11-gemini-daily-profit-review
status: brief
---
# Variance-drag-adjusted profit target (D57)

Discovery brief for [algo-research](../../../../.claude/skills/algo-research/SKILL.md) ·
ledger entry D57 in [§8D](../../../algorithm_ledger.md#8d-discovery-batches) · batch
[2026-12-11-gemini-daily-profit-review](README.md)

## Why it is here

A daily-reset 3x fund loses ground to three times its index in proportion to the index's
realised variance. After a choppy month, QQQ can be back above a lot's entry while TQQQ is
still short of +12%. The lot then waits for the next leg, often into a regime exit. Lowering
the target by the drag accrued since the lot was bought targets that case, and only that
case: in a quiet trend the drag is small and the target barely moves. The calendar
`age_decay` sell policy is the null it has to beat, because it lowers the target with time
whether or not the market chopped. If it beats `age_decay` and fixed +12% on Calmar and on
the 2022 return per session, it matters. If not, it is ruled out.

## The rule as published

Avellaneda & Zhang (2010), *SIAM J. Financial Math.* 1(1), 586-603, give the exact link
between a leveraged fund and its index. The exit rule is the outside report's, built on it.

```text
L_t / L_0 = (S_t / S_0)^beta * exp( -(beta(beta-1)/2) * integral sigma^2 du  - fees*t )
TQQQ: beta = 3, so the drag on log return is 3 * V, V = sum of QQQ's squared daily returns.

Report's exit (candidate 3): for a lot bought at t0,
  target_{t+1} = max(m_min, T0 * exp(-c * 3 * V_{t0..t}))
  T0 = 0.12, c = 1, m_min = 0.003; decided at close t, acting from the open of t+1.

Corrected form (the drag multiplies the price multiple L_t/L_0, not the return):
  target_{t+1} = max(m_min, (1 + T0) * exp(-c * 3 * V_{t0..t}) - 1)
  In logs: ln(1 + target) = ln(1 + T0) - 3V, so the target reaches the floor once
  V is about ln(1.12)/3 = 0.038 (QQQ at 2% daily volatility: about 95 sessions;
  at 1.3%: about 220).
```

- **Data tested on:** the formula, on 56 leveraged ETFs (44 double, 12 triple), daily prices
  from January 2008 or inception, over quarterly horizons. The exit rule: untested.
- **Long/short and leverage:** long the leveraged fund.
- **Costs and turnover:** fees enter the formula; the exit has no cost study.
- **Out-of-sample design:** none for the exit.
- **Headline result:** "excellent agreement between the formula and the empirical data"
  (abstract) over quarterly horizons.

The report's own formula scales the return T0 by exp(-3V), which does not follow from the
identity above: with V = 0.04 it still asks for a 10.7% TQQQ gain, while a constant
underlying-move target would ask for about -0.7%, so the floor binds. The corrected form
is the one to test.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Underlying-move target | sell when QQQ's log return since entry reaches ln(1 + T0)/3 (about 3.8% for T0 = 12%), i.e. the target on the index instead of the fund (the same rule up to the drag term, without estimating V) | follows from the formula |
| Auto-variation term | the drag grows with negative serial correlation (chop) and shrinks with positive (trend) | Lu, Wang & Zhang 2012 |
| The report's step widening | widen the buy step by (1 + 3 σ²₂₀ × 21) when variance rises | Gemini report, candidate 3; this is C-G3's volatility-scaled step, already in the catalog |

## The form the owner's rules allow

As published it obeys the rules: long only, and the target is floored above cost, so the
no-loss guard is never asked to pass a loss. It plugs in as a sell policy in
`research/composition/exit_library.py` beside `age_decay`, composed with Daily Ultimate's
buys and regime exit. Only the target changes; the buy side and the regime exit stay. The
step-widening half is a separate, existing idea (C-G3) and should be left out of the test.

L10 sets the limit: target decay cannot help a lot that is under water, and the guard
rightly blocks it ([Ultimate L10](../../../research/ultimate-algorithm.md#lessons-learned-with-evidence)).
The rule helps only lots that sit between cost and target.

## Inputs

| Input | Key | Required? | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| QQQ's daily closes (V since each lot's entry) | `ohlcv_daily` | required | through close t; acts from the open of t+1 | absent: none here; on the owner's machine in the warehouse | `python cli.py fetch-data --symbol QQQ --days N`, then `tools/build_warehouse.py --ingest QQQ` |
| Open lots, entry date and cost | `portfolio_state` | required | the ledger at the close | present (`engine/core/ledger.py`) | - |
| TQQQ minute bars for target fills | `ohlcv_intraday` | required for the engine run | the bar the target is crossed | absent: none here; on the owner's machine from 2016 | `python cli.py fetch-data --symbol TQQQ --days N --timeframe 1Min` |

The fund's own bars can stand in for QQQ's (V from TQQQ's returns divided by 9), but
QQQ's closes are the formula's input.

## Evidence

### For

* **Avellaneda & Zhang (2010)**, *SIAM J. Financial Math.*: an exact formula for a leveraged
  fund's return from the index's return and realised variance. It fits 56 leveraged ETFs from
  2008 over quarterly horizons. [checked: abstract]
* **Lu, Wang & Zhang (2012)**, *Financial Services Review*: on ProShares Ultra and
  UltraShort funds, the 2x multiple holds for holding periods up to a month. Over longer
  holds, quadratic variation and auto-variation erode returns, with auto-variation the larger
  factor. [checked: abstract]

### Against

* **Lu, Wang & Zhang (2012)**: auto-variation dominates. A pure 3V decay misstates the
  drag: too little decay in chop (negative autocorrelation), too much in trends.
  [checked: abstract]
* **No test of the exit.** Two searches found no study that uses the drag as a sell rule
  (batch log). [checked: summary]
* **It is still a shorter target.** On lots that would have reached +12%, it sells early.
  The bar is whether the chop lots it rescues outweigh that. The same
  cost as selling by the day ([research README](../../../research/README.md)). [checked: full text]

### Red flags and gaps

* The outside report cites 3V as "exact theoretical drag" for c = 1. That holds in continuous
  time; on daily resets it is an approximation, which is good enough for a target.
* None of the evidence covers a grid's lots: the papers study buy-and-hold horizons.

## Closest existing entries

| ID | Relationship | Why |
|---|---|---|
| `age_decay` (sell policy) | variant | the same shape (a target falling to a floor) on a different clock: realised variance instead of bars held |
| X10 | variant of its exit | Daily Ultimate's fixed +12% calm target |
| RK319 | context | the vol-harvesting grid, whose page already cites Avellaneda & Zhang for why volatility harvesting works on a leveraged fund |
| C-X2 | distinct | time-limit exits on a lot's age, profit-only form |

## Evaluation sketch

- **Form:** engine-only: a sell policy composed with Daily Ultimate's buys and regime exit.
- **Parameters:** T0 12%, c 1, floor 0.3%. Alternatives: c 0.5; the underlying-move target
  (QQQ's log return since entry at ln(1 + T0)/3); `age_decay` tuned to the same median hold as the null.
- **Assets:** TQQQ, SOXL, UPRO (the drag scales with β(β−1)/2, so 2x funds such as QLD are a
  weaker check).
- **What would count:** beats both fixed +12% and the matched `age_decay` on Calmar for
  2017-2026 and on 2022's return per session, with fewer lots alive at regime exits.

## Open questions

* Is the underlying-move target the same rule in practice? If yes, it is simpler (no V to
  track) and should replace the drag form.
* Should V use daily closes or 5-minute variance? Daily is the formula's resolution. Session
  variance misses the overnight gap, the same reason HARQ lost here.

## References

* Avellaneda, M., Zhang, S. (2010). "Path-Dependence of Leveraged ETF Returns." *SIAM Journal
  on Financial Mathematics* 1(1), 586-603. <https://doi.org/10.1137/090760805>
  [checked: abstract]
* Lu, L., Wang, J., Zhang, G. (2012). "Long term performance of leveraged ETFs." *Financial
  Services Review* 21(1), 63-80. <https://doi.org/10.61190/fsr.v21i1.3234> [checked: abstract]
