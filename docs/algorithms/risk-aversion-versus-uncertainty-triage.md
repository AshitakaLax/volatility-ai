---
name: risk-aversion-versus-uncertainty-triage
title: "Risk Aversion versus Uncertainty Triage"
description: >-
  Pauses the grid's buying while Bekaert, Engstrom and Xu's daily economic-uncertainty
  index is above its 80th percentile, and boosts calm lots when risk aversion alone is
  high. Reach for it to tell a fear-driven panic (buy) from a fundamental-uncertainty
  regime (wait). The authors post the file monthly; live use needs their loadings.
  Measured: the uncertainty pause lifted TQQQ's Calmar.
kind: algorithm
id: D30
family: Macro / risk appetite and uncertainty
roles: [entry_gate, sizer, regime_filter]
inputs: [sentiment_text, vix_family]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: candidate
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:trailing_quantile, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D18, D39, D40]
evidence: published
influence_tier: marginal
influence_score: 33.5
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Risk Aversion versus Uncertainty Triage

**Ledger ID D30** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Pauses the grid's buying while Bekaert, Engstrom and Xu's daily economic-uncertainty index is above its 80th percentile, and boosts calm lots when risk aversion alone is high. Reach for it to tell a fear-driven panic (buy) from a fundamental-uncertainty regime (wait). The authors post the file monthly; live use needs their loadings. Measured here, the uncertainty half works on TQQQ and the panic half does not add: pausing while BEX uncertainty is above its 90th percentile cut the TQQQ book's drawdown from 29.9% to 24.3% at no cost in CAGR (Calmar +0.37, 2022 +7.4 points); the published triage (80th-percentile pause plus panic lots) cut drawdown 3.5 points but cost 4.0 points of CAGR (Calmar +0.06, null rank 0.90); the re-entry form cost 3.0. On RSP the triage worsened drawdown 3.8 points. The screen: marginal (skill +34). A candidate; the daily indices use the paper's in-sample loadings, read from today's file. Its pause half is a vote in the governor-votes study's wide arm.

## The rule

### As published

Bekaert, Engstrom & Xu (2022) estimate daily risk aversion (RA) and economic uncertainty
(UNC) from a no-arbitrage model of equities and corporate bonds. The triage:

```text
pause new buys on t+1 while UNC[t] > 80th percentile of UNC[t-252 .. t-1]
calm lots x1.25 while RA[t] > its 80th percentile and UNC[t] is not
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| 90th-percentile pause | the uncertainty pause alone, at the 90th percentile | the candidate list |
| Re-entry while not rising | after a regime exit, re-enter only while UNC has not risen over 20 sessions | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily BEX risk aversion and uncertainty (nancyxu.net) | `sentiment_text` | the signal | stamped the next day (fixed-weight functions of same-day market data; the file posts monthly) | fetched 2026-12-05 (`bex_RA.csv`, `bex_UNC.csv`) | the authors' workbook |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A gate on high-uncertainty stretches (2020, 2022) plus a lot boost in panics. The
uncertainty pause is what moves the book; the panic boost is rarely on.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Buy gate and lot boost | `caution_by_date` and `lot_mult_by_date` | allowed | measured (engine) |
| Re-entry filter | `reentry_ok` | allowed | measured (engine) |
| Vote in the risk governor | its pause half, in the governor-votes study's A9 | allowed | measured (study) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | no | measured (screen, primary form; null percentile TQQQ 29) | in scope |
| `index_etfs` | yes | measured (screen, primary form; null percentile QQQ 68, SPY 70, IWM 67, RSP 73) | in scope |
| `bond_etfs` | inconclusive | measured (screen, primary form; null percentile TLT 40) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 24) | in scope |
| `individual_stocks` | inconclusive | measured (screen, primary form; null percentile AAPL 66) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Bekaert, Engstrom & Xu (2022)**, *Management Science* 68(6): a dynamic no-arbitrage model delivers daily risk aversion and uncertainty; variance risk premiums inform risk aversion, credit spreads and bond volatility track uncertainty; the model-implied risk premiums outperform standard instruments for predicting returns. [checked: abstract]

### Against, and what it means here

* *For this project:* the daily file is the authors' estimate with in-sample weights, read from today's file; a live version must rebuild it from their loadings.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: pause while UNC > 80th percentile plus lots x1.25 in panic-only risk aversion: TQQQ CAGR -3.99 points, drawdown -3.45, Calmar +0.059, 2022 +8.6, null rank 0.90; pause while UNC > 90th: -0.02 points, drawdown -5.62, Calmar +0.373, 2022 +7.4; re-entry while UNC not rising: -2.95. RSP: +0.02 (drawdown +3.83), +0.18, -1.67. Screen: marginal, skill +34.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/risk-aversion-versus-uncertainty-triage/](evals/risk-aversion-versus-uncertainty-triage/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **marginal** (suggested marginal), skill score +34 on the primary form; breadth 0%, harm breadth 0%, consistency across halves 50%, robust minimum skill -5; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | +34 | 0% | 29 | +19.9% (+35.5%) | -77.5% (-81.7%) | 73 | +6.2% (+10.3%) |
| a | +44 | 25% | 71 | +29.9% (+35.5%) | -73.7% (-81.7%) | 88 | +8.3% (+10.3%) |
| b | -5 | 0% | 78 | +25.4% (+37.7%) | -70.9% (-81.7%) | 49 | +4.0% (+10.8%) |

The judge: Skill +34 (median 67th percentile) with no asset at the 80th (breadth 0%) and none at the 20th; consistency 50%: the broad equity indices' skill sits in the first half (QQQ 69.5 then 23, IWM 75 then 29, RSP 72.5 then 45.5) and TQQQ falls from 67.5 to 10. Uplift +0.020 Calmar; much of the drawdown cut is the 25% cash. The 90th-percentile form a is better and steadier (skill +44; TQQQ 57.5/60, RSP 81/85.5, SPY 75/85); the re-entry form b is null (-5), so robust min skill is -5. Its reasons: kept at marginal: breadth 0% already holds the primary below moderate, and the BEX validity concern (paper loadings, today's file) rules out moving up on form a's stronger, steadier numbers; not moved down, because form a's skill survives into the second halves, which in-sample loadings alone would not explain.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: pause while uncertainty > 80th pct; lots x1.25 in panic-only risk aversion | TQQQ | 771 | 44.24% | 26.44% | 1.673 | -3.69% | 26.35% | -3.99 | -3.45 | +0.059 | 0.90 of 20 |
| a: pause while uncertainty > 90th pct | TQQQ | 343 | 48.21% | 24.27% | 1.986 | -4.89% | 28.27% | -0.02 | -5.62 | +0.373 | - |
| b: re-entry only while uncertainty is not rising (20 sessions) | TQQQ | 1141 | 45.28% | 29.66% | 1.527 | -12.87% | 24.92% | -2.95 | -0.23 | -0.087 | - |
| p: pause while uncertainty > 80th pct; lots x1.25 in panic-only risk aversion | RSP | 771 | 5.55% | 24.86% | 0.223 | -1.85% | 4.42% | +0.02 | +3.83 | -0.040 | 0.65 of 20 |
| a: pause while uncertainty > 90th pct | RSP | 343 | 5.71% | 21.38% | 0.267 | -8.59% | 3.12% | +0.18 | +0.35 | +0.004 | - |
| b: re-entry only while uncertainty is not rising (20 sessions) | RSP | 1380 | 3.86% | 22.89% | 0.168 | -11.02% | 0.80% | -1.67 | +1.87 | -0.094 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). The indices use the paper's estimated loadings over its sample; the authors post the file monthly, so live use needs those loadings.

## Influence ranking

**marginal**, skill score +34. Skill +34 (median 67th percentile) with no asset at the 80th (breadth 0%) and none at the 20th; consistency 50%: the broad equity indices' skill sits in the first half (QQQ 69.5 then 23, IWM 75 then 29, RSP 72.5 then 45.5) and TQQQ falls from 67.5 to 10. Uplift +0.020 Calmar; much of the drawdown cut is the 25% cash. The 90th-percentile form a is better and steadier (skill +44; TQQQ 57.5/60, RSP 81/85.5, SPY 75/85); the re-entry form b is null (-5), so robust min skill is -5. Median -3.9pp CAGR for +11.3pp max drawdown against buy-and-hold, mostly the 0.75 exposure. TQQQ: +19.9% vs +35.5% CAGR for -77.5% vs -81.7% drawdown (29th percentile), a poor trade for the project's instrument. RSP: +6.2% vs +10.3% CAGR, -37.0% vs -59.9% drawdown (73rd). Corrections: 59 of 135 improved, median mean excess +3.5% (TQQQ 9/15, +9.7%; RSP 6/15, +2.8%).

## Failure modes

1. **In-sample weights.** the indices' loadings were estimated on the paper's sample, so the early part of the backtest uses later information.

## Related and equivalent algorithms

* D18 (VRP): the variance premium the paper finds informative about risk aversion.
* D40 (funding stress): credit and funding strain, which the paper ties to uncertainty.

## Open questions

* Rebuilt daily from the published loadings, does the uncertainty pause keep its TQQQ result?

## References

Each item says what was checked.

* Bekaert, G., Engstrom, E. C., Xu, N. R. (2022). "The Time Variation in Risk Appetite and Uncertainty." *Management Science* 68(6), 3975-4004. https://doi.org/10.1287/mnsc.2021.4068. Abstract (Crossref).
