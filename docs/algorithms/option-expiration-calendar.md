---
name: option-expiration-calendar
title: "Option-Expiration Calendar"
description: >-
  Widens the calm grid's buy step by 1.25x on the session after monthly option expiration,
  or tightens profit targets on expiration day, on the idea that dealer hedging pins
  prices into expiration and releases them after. Reach for it as a calendar-only spacing
  or profit cue that needs no data beyond the exchange calendar. The published pinning is
  in single stocks; the strike-level form needs open interest. Measured: no effect on the
  book; the screen reads against it.
kind: algorithm
id: D22
family: Calendar / option expiration
roles: [entry_level, exit_rule]
inputs: [event_calendar]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks]
project_fit: reference_only
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:opex_calendar, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [RK153, RK211, V6]
evidence: published
influence_tier: harmful
influence_score: -48.5
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Option-Expiration Calendar

**Ledger ID D22** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Widens the calm grid's buy step by 1.25x on the session after monthly option expiration, or tightens profit targets on expiration day, on the idea that dealer hedging pins prices into expiration and releases them after. Reach for it as a calendar-only spacing or profit cue that needs no data beyond the exchange calendar. The published pinning is in single stocks; the strike-level form needs open interest. Measured here, it hardly touches the book: a wider step after monthly expiration moved TQQQ's CAGR by 0.03 points (null rank 0.55) and the expiration-day tightening cost 0.35; RSP moved by less. The screen rated the calendar's information harmful (skill -48). Reference only.

## The rule

### As published

Ni, Pearson & Poteshman (2005): optionable stocks' closes cluster at strike prices
on expiration dates, moving returns by at least 16.5 bps. The calendar form:

```text
OpEx = the third Friday (the session before it when that Friday is a holiday)
on the session after OpEx, the calm grid's step x 1.25
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Tighten on OpEx day | calm lots sell at 80% of their target on expiration day | the candidate list |
| Quarterly only | the step widening after March, June, September and December expirations | the candidate list |
| Near the max-OI strike | condition on QQQ within 1% of the largest open-interest strike (not run: no OI history) | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| The exchange calendar | `event_calendar` | expiration dates | known in advance | present (`engine.core.trading_calendar`) | - |
| QQQ option open interest by strike | `options_chain` | the strike form | prior-day settlement | missing | a vendor or an archive of chain snapshots |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A spacing (entry level) lever on one session a month, or an exit-timing lever on
another: a small, regular change to where buys trigger and when lots sell. With 131
sessions affected in ten years, its effect on the book is bounded.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Spacing on OpEx+1 | `step_mult_by_date` | allowed | measured (engine) |
| Profit-target tightening on OpEx | `tighten_by_date` | allowed (profit-only) | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | no | measured (screen, primary form; null percentile TQQQ 29) | in scope |
| `index_etfs` | no | measured (screen, primary form; null percentile QQQ 76, SPY 22, IWM 15, RSP 12) | in scope |
| `bond_etfs` | no | measured (screen, primary form; null percentile TLT 6) | in scope |
| `commodity_etfs` | inconclusive | measured (screen, primary form; null percentile GLD 47) | in scope |
| `individual_stocks` | no | measured (screen, primary form; null percentile AAPL 32) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Ni, Pearson & Poteshman (2005)**, *JFE* 78(1): stock prices cluster at strikes on expiration dates, altering returns by at least 16.5 bps. [checked: secondary]

### Against, and what it means here

* *For this project:* daily and 0DTE expirations on QQQ and SPY since 2022 spread the gamma the monthly date once concentrated (the candidate list's own critique).

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: step x1.25 after OpEx +0.03 points of CAGR on TQQQ (null rank 0.55); tightening on OpEx day -0.35; quarterly only +0.02; RSP within 0.05. Screen: harmful, skill -48.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/option-expiration-calendar/](evals/option-expiration-calendar/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **harmful** (suggested harmful), skill score -48 on the primary form; breadth 0%, harm breadth 38%, consistency across halves 19%, robust minimum skill -48; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | -48 | 0% | 29 | +32.9% (+39.3%) | -83.6% (-81.7%) | 12 | +8.2% (+11.2%) |
| a | -10 | 12% | 6 | +29.5% (+39.3%) | -81.4% (-81.7%) | 66 | +9.9% (+11.2%) |
| b | -12 | 0% | 5 | +34.0% (+39.3%) | -83.3% (-81.7%) | 40 | +10.2% (+11.2%) |

The judge: As measured, cash on the second session after monthly expiration has skill -48.5 (median percentile 26), harm breadth 37.5% (TLT 6, RSP 12, IWM 15), consistency 19%; only QQQ (76) is above the null. The run whose cash day actually falls on the session after expiration (form a's) scores -9.5; the quarterly-only form -12.5. Its reasons: no move: the measured primary is harmful, and the adapter-timing concern, which means the measured rule is not the stated one, is a validity concern that cannot carry an upward move; the measurement nearest the stated rule (form a's cash day, the session after expiration) is negligible (-9.5), not positive.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: step x1.25 the session after monthly OpEx | TQQQ | 131 | 48.26% | 29.81% | 1.619 | -12.26% | 26.19% | +0.03 | -0.08 | +0.005 | 0.55 of 20 |
| a: tighten 20% on OpEx day | TQQQ | 131 | 47.88% | 29.87% | 1.603 | -12.27% | 25.67% | -0.35 | -0.02 | -0.010 | - |
| b: step x1.25 the session after quarterly OpEx | TQQQ | 43 | 48.25% | 29.89% | 1.614 | -12.26% | 26.21% | +0.02 | +0.00 | +0.001 | - |
| p: step x1.25 the session after monthly OpEx | RSP | 131 | 5.54% | 21.01% | 0.264 | -10.21% | 2.46% | +0.02 | -0.02 | +0.001 | 0.65 of 20 |
| a: tighten 20% on OpEx day | RSP | 131 | 5.56% | 20.97% | 0.265 | -10.24% | 2.48% | +0.04 | -0.06 | +0.003 | - |
| b: step x1.25 the session after quarterly OpEx | RSP | 43 | 5.53% | 21.02% | 0.263 | -10.25% | 2.46% | +0.01 | -0.01 | +0.000 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**harmful**, skill score -48. As measured, cash on the second session after monthly expiration has skill -48.5 (median percentile 26), harm breadth 37.5% (TLT 6, RSP 12, IWM 15), consistency 19%; only QQQ (76) is above the null. The run whose cash day actually falls on the session after expiration (form a's) scores -9.5; the quarterly-only form -12.5. Median vs buy-and-hold: CAGR -2.6pp, MaxDD 2.5pp deeper; 60 of 141 corrections improved. TQQQ: CAGR 32.9% vs 39.3%, MaxDD -83.6% vs -81.7%, 29th percentile. RSP: 12th, MaxDD -62.6% vs -59.9%.

## Failure modes

1. **Diluted calendar.** with expirations every day, the monthly date may carry little of the effect.

## Related and equivalent algorithms

* RK153 (turn of the month): another calendar rule; distinct dates.
* V6 (event-day boosts): the champion's FOMC and earnings-day lot boosts, a measured calendar lever.

## Open questions

* Does the strike-proximity condition matter, if chain snapshots are ever archived?

## References

Each item says what was checked.

* Ni, S. X., Pearson, N. D., Poteshman, A. M. (2005). "Stock price clustering on option expiration dates." *JFE* 78(1), 49-87. https://doi.org/10.1016/j.jfineco.2004.08.005. Bibliographic record; findings secondary.
