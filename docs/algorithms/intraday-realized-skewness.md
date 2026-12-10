---
name: intraday-realized-skewness
title: "Intraday Realized Skewness"
description: >-
  Tightens the calm grid's profit targets while QQQ's realized skewness from 5-minute
  returns, pooled over five sessions, is high against its last year. Reach for it as a
  profit-only exit cue when intraday upside jumps look like lottery-like exhaustion. The
  published effect is weekly and cross-sectional; at the index's one-day horizon it is
  insignificant. Measured: the pause variant helped TQQQ slightly; the screen disagrees.
kind: algorithm
id: D15
family: High-frequency moments / realized skewness
roles: [exit_rule, entry_gate]
inputs: [ohlcv_intraday]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks]
project_fit: candidate
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:pooled_skewness, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D2, D5, D25]
evidence: published
influence_tier: harmful
influence_score: -25.0
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Intraday Realized Skewness

**Ledger ID D15** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Tightens the calm grid's profit targets while QQQ's realized skewness from 5-minute returns, pooled over five sessions, is high against its last year. Reach for it as a profit-only exit cue when intraday upside jumps look like lottery-like exhaustion. The published effect is weekly and cross-sectional; at the index's one-day horizon it is insignificant. Measured here, mixed: the published use (tighter targets after high realized skewness) changed nothing (TQQQ -0.3 points, null rank 0.35), while pausing buys at the 90th percentile added 0.7 points of CAGR with 2.1 less drawdown (Calmar +0.15), all in 2022 on, ahead of all 20 time-shifted nulls run after the fact. The screen reads the primary form's information as harmful (skill -25), the pause form as harmful too, and only the 1-day form as positive. A candidate with weak support.

## The rule

### As published

Amaya, Christoffersen, Jacobs & Vasquez (2015): stocks with low realized skewness
(from intraday returns) outperform high-skewness stocks the next week. The index form:

```text
RSK[t] = sqrt(N) * sum r^3 / (sum r^2)^(3/2)   over 5 sessions of 5-minute returns
while RSK[t] > 85th percentile of RSK[t-252 .. t-1]:
    on t+1, calm lots sell at 75% of their target (profit only)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| 1-day RSK | one session's returns | the candidate list |
| Buy pause | pause new buys while RSK is above its 90th percentile | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| QQQ 5-minute returns | `ohlcv_intraday` | the signal | one session's bars, known at its close | present (warehouse minute bars, from 2016) | `tools/build_market_state_inputs.py` writes the daily measures |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

An exit-timing lever: flagged sessions sell calm lots before their full target,
raising turnover and banking smaller gains; the inventory carried into a decline is
smaller only if the flag precedes it.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Profit-target tightening | `tighten_by_date` | allowed (profit-only) | measured (engine) |
| Buy gate | `caution_by_date` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | inconclusive | measured (screen, primary form; null percentile TQQQ 44) | in scope |
| `index_etfs` | yes | measured (screen, primary form; null percentile QQQ 30, SPY 90, IWM 98, RSP 98) | in scope |
| `bond_etfs` | no | measured (screen, primary form; null percentile TLT 25) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 1) | in scope |
| `individual_stocks` | no | measured (screen, primary form; null percentile AAPL 26) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Amaya, Christoffersen, Jacobs & Vasquez (2015)**, *JFE* 118(1): buying the lowest-RSK decile and selling the highest earns 19 bps a week (t = 3.70). [checked: secondary]

### Against, and what it means here

* **Almeida, Freire, Garcia & Hizmeri (2026)**, *Review of Finance*, Table OA.1 (per the candidate list): aggregate index RSK is insignificant one day ahead (t = 0.81). [checked: secondary]. *For this project:* the edge, if any, is weekly and cross-sectional.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: tighten 25% while RSK(5d) > its 85th percentile: TQQQ -0.29 points, null rank 0.35; 1-day RSK -0.34; pause while RSK(5d) > its 90th percentile: CAGR +0.65 (2022 on +1.6), drawdown -2.09, Calmar +0.145, post-hoc null rank 1.00. RSP: +0.11, +0.12, +0.33. Screen: harmful, skill -25.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/intraday-realized-skewness/](evals/intraday-realized-skewness/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **harmful** (suggested harmful), skill score -25 on the primary form; breadth 38%, harm breadth 12%, consistency across halves 56%, robust minimum skill -39; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | -25 | 38% | 44 | +27.2% (+35.0%) | -83.5% (-81.7%) | 98 | +12.1% (+11.6%) |
| a | +32 | 25% | 80 | +32.4% (+35.7%) | -72.6% (-81.7%) | 60 | +7.3% (+11.6%) |
| b | -39 | 12% | 13 | +21.3% (+35.0%) | -86.2% (-81.7%) | 69 | +9.9% (+11.6%) |

The judge: Median null percentile 37.5 (skill -25, exactly on the harmful line). RSP 97.5, IWM 98 and SPY 90.5 beat the null; TQQQ 44.5, QQQ 30.5, AAPL 25.5, TLT 25 and GLD 1 do not. The Nasdaq names' shortfall is all in the second half (TQQQ 84.5 then 24, QQQ 85 then 21.5, AAPL 72.5 then 12.5), while RSP and IWM beat the null in both halves. The sign is not robust: the 1-day variant scores +32 and the 90th-percentile variant -39 (harm breadth 50%). Uplift -0.016 Calmar. Its reasons: kept at harmful: skill -25 sits exactly on the line and harm breadth is only 12%, but the 90th-percentile variant is worse (-39, harm breadth 50%), TQQQ loses 7.8pp of CAGR with no drawdown cut, and the one-session execution lag on spells this short is a validity concern, which bars an upward move.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: tighten 25%: RSK(5d) > 85th pct | TQQQ | 397 | 47.94% | 29.90% | 1.603 | -12.29% | 26.40% | -0.29 | +0.01 | -0.010 | 0.35 of 20 |
| a: tighten 25%: RSK(1d) > 85th pct | TQQQ | 391 | 47.89% | 30.05% | 1.594 | -12.32% | 27.10% | -0.34 | +0.16 | -0.020 | - |
| b: pause: RSK(5d) > 90th pct | TQQQ | 272 | 48.88% | 27.80% | 1.758 | -12.28% | 27.81% | +0.65 | -2.09 | +0.145 | 1.00 of 20 |
| p: tighten 25%: RSK(5d) > 85th pct | RSP | 397 | 5.64% | 20.90% | 0.270 | -10.32% | 2.46% | +0.11 | -0.12 | +0.007 | 0.75 of 20 |
| a: tighten 25%: RSK(1d) > 85th pct | RSP | 391 | 5.64% | 20.84% | 0.271 | -10.17% | 2.43% | +0.12 | -0.19 | +0.008 | - |
| b: pause: RSK(5d) > 90th pct | RSP | 272 | 5.85% | 21.10% | 0.277 | -7.25% | 3.34% | +0.33 | +0.08 | +0.015 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). The pause flags 272 sessions, 118 of them calm.

## Influence ranking

**harmful**, skill score -25. Median null percentile 37.5 (skill -25, exactly on the harmful line). RSP 97.5, IWM 98 and SPY 90.5 beat the null; TQQQ 44.5, QQQ 30.5, AAPL 25.5, TLT 25 and GLD 1 do not. The Nasdaq names' shortfall is all in the second half (TQQQ 84.5 then 24, QQQ 85 then 21.5, AAPL 72.5 then 12.5), while RSP and IWM beat the null in both halves. The sign is not robust: the 1-day variant scores +32 and the 90th-percentile variant -39 (harm breadth 50%). Uplift -0.016 Calmar. TQQQ: CAGR 27.2% vs 35.0% buy-and-hold, max drawdown -83.5% vs -81.7%, Calmar 0.33 vs 0.43 (null median 0.34), 7 of 13 corrections improved. The cost is 16% of sessions in cash with no timing skill. RSP: CAGR 12.1% vs 11.6%, drawdown -24.5% vs -39.0%, Calmar 0.49 vs 0.30. Median across assets: dCAGR -3.9pp, dMaxDD -0.5pp (worse), 42 of 104 corrections improved (median mean excess +2.3%).

## Failure modes

1. **Sign confusion.** a high-RSK week can be a rebound rally; tightening then sells the start of a recovery.

## Related and equivalent algorithms

* D2 (realized semivariance and signed jumps): the same 5-minute input, the asymmetry of variance rather than its third moment.
* D5 (HF tail risk premium): the risk-neutral tail from the same returns.

## Open questions

* Is the weekly cross-sectional effect present in the Nasdaq-100's members?

## References

Each item says what was checked.

* Amaya, D., Christoffersen, P., Jacobs, K., Vasquez, A. (2015). "Does realized skewness predict the cross-section of equity returns?" *JFE* 118(1), 135-167. https://doi.org/10.1016/j.jfineco.2015.02.009. Bibliographic record (Crossref); findings secondary.
