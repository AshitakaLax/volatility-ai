---
name: fractional-kelly-position-sizing
title: Fractional Kelly Position Sizing
description: >-
  Size bets to a fraction (often half) of the Kelly growth-optimal fraction, μ/σ² for a
  lognormal asset, trading growth for safety. Reach for it as a principled ceiling on lot size
  or total exposure (`rk134_kelly`), not a target: the edge estimate drives the size, and
  overestimating it is how Kelly bettors ruin themselves; TQQQ is already 3× leveraged. Needs
  daily returns and an edge estimate.
kind: algorithm
id: RK134
rank: 134
family: Position sizing / growth-optimal
roles: [sizer, risk_overlay]
inputs: [ohlcv_daily, realized_volatility, portfolio_state]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, futures, crypto]
project_fit: worth_testing
implemented: "yes"
strategy_ids: [rk134_kelly]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:KellySizer, research.strategies.position_sizing:kelly_portfolio, research.strategies.position_sizing:kelly_leverage]
related: [C-S2, RK23, RK22, RK194]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Fractional Kelly Position Sizing

**Ledger ID RK134** · rank 134 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Size bets to the Kelly growth-optimal fraction, scaled down (half Kelly, say) to limit the damage from
estimation error. MacLean, Thorp & Ziemba (2010) lay out the trade-off: full Kelly maximises long-run growth
but is very risky in the short run; fractional Kelly blends it with cash. It needs daily returns for the
edge and variance estimates. It is built as the grid sizer `rk134_kelly` (`KellySizer`, over
`position_sizing.kelly_leverage`), unmeasured (C-S2). It is listed as an open sizing lead in
`docs/research/README.md`. Verdict: worth testing as a ceiling on total exposure, not a target; the caveat
is that the edge estimate drives everything, and TQQQ already carries 3× leverage.

## The rule

### As published (Kelly 1956; Thorp; MacLean, Thorp & Ziemba 2010)

```
continuous lognormal asset: f* = (mu - r) / sigma^2      # Kelly leverage
fractional Kelly: f = c x f*, c in (0, 1] (half Kelly: c = 0.5)
mu, sigma from a trailing window; cap f at the account's allowed exposure
grid form: lot size x min(1, f / current exposure)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Multi-asset Kelly | Σ⁻¹(μ − r) | `position_sizing.kelly_portfolio` |
| Drawdown-constrained growth | Grossman-Zhou | RK23 |
| Fixed fractional | a fixed risk fraction | RK194 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily returns | `ohlcv_daily` | μ (required) | trailing window | present | — |
| Realized volatility | `realized_volatility` | σ² (required) | trailing window | present | — |
| The book's exposure | `portfolio_state` | the cap | at the decision bar | present | — |

## How it influences the outcome

* **Channel:** size (`sizer`) or a total-exposure ceiling (`risk_overlay`).
* **Return / drawdown:** with a trailing μ, Kelly leverage rises after rallies and falls after declines,
  a momentum-like size; capped, it mainly limits exposure in poor stretches.
* **With the grid:** never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid lot sizer / cap | `strategy_id: rk134_kelly`, `signal_params: "fraction=0.5"` | allowed | built, unmeasured |
| Multi-asset Kelly | `position_sizing.kelly_portfolio` | allowed (long-only, no leverage) | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| any asset with an estimable edge | in theory | published (MacLean et al. 2010) | in scope where long-only |
| `futures`, `crypto` | practitioner use | practitioner | out of scope |

## Evidence

### For

* **MacLean, Thorp & Ziemba (2010)**, *Quantitative Finance* 10(7): Kelly maximises the limiting growth
  rate; fractional Kelly reduces risk at a cost in growth; optimality fails outside lognormal markets.
  (Abstract and excerpts.)

### Against, and what it means here

* The edge estimate drives the size; overestimation ruins. TQQQ is already 3×.
* Trailing μ is a noisy, momentum-like input.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; screen `exposure` mode with decision = clamp(0.5 × μ/σ², 0, 1) on 252-session windows, on the
core spread, against its null.

## Influence ranking

Unrated.

## Failure modes

1. **Edge overestimation** after a rally.
2. **Non-lognormal tails** of a leveraged ETF.

## Related and equivalent algorithms

* [Drawdown-Aware De-Risking Governor](drawdown-aware-de-risking-governor.md) (RK23): drawdown-constrained
  growth.
* [Volatility Targeting](volatility-targeting-risk-scaling.md) (RK22): σ-only sizing.
* [Fixed-Fractional Risk](fixed-fractional-fixed-dollar-risk.md) (RK194).
* C-S2.

## Open questions

* Does a half-Kelly cap on TQQQ exposure change 2022?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* MacLean, L. C., Thorp, E. O., Ziemba, W. T. (2010). "Long-term capital growth: the good and bad
  properties of the Kelly and fractional Kelly capital growth criteria." *Quantitative Finance* 10(7),
  681–687. Abstract and excerpts.
