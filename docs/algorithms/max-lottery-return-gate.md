---
name: max-lottery-return-gate
title: "MAX Lottery-Return Gate"
description: >-
  Tightens the calm grid's profit targets by 25% while QQQ's largest daily return of the
  last 21 sessions (MAX) is high against its last year. Reach for it as a profit-only exit
  cue after sharp up days, on the idea that lottery demand overprices recent winners. The
  published effect is cross-sectional in single stocks; on an index, big up days cluster
  in bear-market rallies. Measured: the pause variant helped TQQQ; the primary did not.
kind: algorithm
id: D25
family: Reversal / lottery demand
roles: [exit_rule, entry_gate]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks]
project_fit: candidate
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:max_return, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D15, RK153]
evidence: published
influence_tier: negligible
influence_score: 0.5
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# MAX Lottery-Return Gate

**Ledger ID D25** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Tightens the calm grid's profit targets by 25% while QQQ's largest daily return of the last 21 sessions (MAX) is high against its last year. Reach for it as a profit-only exit cue after sharp up days, on the idea that lottery demand overprices recent winners. The published effect is cross-sectional in single stocks; on an index, big up days cluster in bear-market rallies. Measured here, the published use did nothing and a variant helped: tightening targets after a high MAX changed TQQQ's CAGR by +0.16 points (null rank 0.50); pausing buys for 3 sessions after the same flag cut the drawdown from 29.9% to 23.4% and 2022's loss by 9.0 points (Calmar +0.35) at 2.4 points of CAGR, all of it from 2017-2021, ahead of 19 of 20 time-shifted nulls run after the fact. RSP barely moved. The screen: negligible (skill +0). A candidate, with the selection caveat.

## The rule

### As published

Bali, Cakici & Whitelaw (2011): stocks with a high maximum daily return over the
past month earn lower returns. The index form:

```text
MAX[t] = max daily return over the last 21 sessions
while MAX[t] > 85th percentile of MAX[t-252 .. t-1]: calm lots sell at 75% of target on t+1
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| MAX3 | the mean of the three largest returns | Bali, Cakici & Whitelaw |
| Buy pause | no new buys for 3 sessions after the flag | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| QQQ daily closes and volume | `ohlcv_daily` | the signal | known at the close; acted on next session | present (`data/external/yahoo_QQQ.csv`) | - |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

An exit-timing lever: earlier profit-taking after big up days. Big index up days
come in volatile markets, often when NATR is already turbulent and the calm grid is
not running, so the flag acts mostly in volatile calm stretches.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Profit-target tightening | `tighten_by_date` | allowed (profit-only) | measured (engine) |
| Buy gate | `caution_by_date` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | yes | measured (screen, primary form; null percentile TQQQ 91) | in scope |
| `index_etfs` | inconclusive | measured (screen, primary form; null percentile QQQ 46, SPY 27, IWM 50, RSP 39) | in scope |
| `bond_etfs` | inconclusive | measured (screen, primary form; null percentile TLT 51) | in scope |
| `commodity_etfs` | inconclusive | measured (screen, primary form; null percentile GLD 51) | in scope |
| `individual_stocks` | inconclusive | measured (screen, primary form; null percentile AAPL 60) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Bali, Cakici & Whitelaw (2011)**, *JFE* 99(2): a negative relation between past-month MAX and future returns; the extreme-decile spread exceeds 1% a month. [checked: secondary]

### Against, and what it means here

* *For this project:* the index's largest up days come in bear-market rallies and rebounds; the lottery story is about retail demand for single stocks.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: tighten targets 25% while MAX(21) > its 85th percentile: TQQQ +0.16 points, null rank 0.50; MAX3: -0.34; pause 3 sessions after the flag: CAGR -2.36 (2017-21 -5.7, 2022 on +0.2), drawdown -6.55, Calmar +0.351, 2022 +9.0, post-hoc null rank 0.95 (null median Calmar 1.27). RSP: +0.19, +0.05, +0.08. Screen: negligible, skill +0.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/max-lottery-return-gate/](evals/max-lottery-return-gate/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **negligible** (suggested negligible), skill score +0 on the primary form; breadth 12%, harm breadth 0%, consistency across halves 62%, robust minimum skill -4; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | +0 | 12% | 91 | +34.2% (+37.1%) | -62.8% (-81.7%) | 39 | +7.8% (+10.3%) |
| a | +58 | 50% | 94 | +37.0% (+37.1%) | -61.3% (-81.7%) | 81 | +9.2% (+10.3%) |
| b | -4 | 12% | 97 | +34.4% (+37.1%) | -58.0% (-81.7%) | 42 | +7.6% (+10.3%) |

The judge: Primary (cash while QQQ's 21-session MAX > its trailing 85th percentile; exposure 0.83): skill +0.5 (median percentile 50), breadth 12.5% (TQQQ 91). Strongly half-dependent: equity first halves 31-68, second halves 60-98 (TQQQ 31 to 98, QQQ 37 to 98, SPY 39 to 96). MAX3 (variant a) scores +57.5, breadth 50%, with both halves at or above the 70th percentile on TQQQ, RSP, QQQ, SPY and IWM; the 3-session hold (variant b) scores -3.5. Its reasons: no move up despite the TQQQ row: its 91st percentile lives in one half (31st, then 98th) at 3.6 changes/yr, an episode rather than a property, and the pre-registered primary is null on the median asset; MAX3's stronger result is a variant and cannot set the tier.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: tighten 25%: MAX(21) > 85th pct | TQQQ | 504 | 48.39% | 29.87% | 1.620 | -12.25% | 26.22% | +0.16 | -0.03 | +0.007 | 0.50 of 20 |
| a: tighten 25%: MAX3(21) > 85th pct | TQQQ | 476 | 47.89% | 29.93% | 1.600 | -12.27% | 25.92% | -0.34 | +0.04 | -0.014 | - |
| b: pause 3 sessions after MAX(21) > 85th pct | TQQQ | 543 | 45.87% | 23.35% | 1.965 | -3.31% | 26.41% | -2.36 | -6.55 | +0.351 | 0.95 of 20 |
| p: tighten 25%: MAX(21) > 85th pct | RSP | 504 | 5.72% | 20.92% | 0.273 | -10.40% | 2.67% | +0.19 | -0.11 | +0.011 | 0.95 of 20 |
| a: tighten 25%: MAX3(21) > 85th pct | RSP | 476 | 5.57% | 21.03% | 0.265 | -10.37% | 2.55% | +0.05 | +0.00 | +0.002 | - |
| b: pause 3 sessions after MAX(21) > 85th pct | RSP | 543 | 5.60% | 21.61% | 0.259 | -5.77% | 3.24% | +0.08 | +0.59 | -0.003 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). The 3-session pause flags 543 sessions, 98 of them calm.

## Influence ranking

**negligible**, skill score +0. Primary (cash while QQQ's 21-session MAX > its trailing 85th percentile; exposure 0.83): skill +0.5 (median percentile 50), breadth 12.5% (TQQQ 91). Strongly half-dependent: equity first halves 31-68, second halves 60-98 (TQQQ 31 to 98, QQQ 37 to 98, SPY 39 to 96). MAX3 (variant a) scores +57.5, breadth 50%, with both halves at or above the 70th percentile on TQQQ, RSP, QQQ, SPY and IWM; the 3-session hold (variant b) scores -3.5. Median vs buy-and-hold: CAGR -1.9pp, MaxDD +1.9pp; 57 of 120 corrections improved (+3.0%). TQQQ: CAGR 34.2% vs 37.1%, MaxDD -62.8% vs -81.7%, 91st percentile, 9 of 15 corrections improved (+8.1%), but its TQQQ skill is all in the second half (the 2022 bear). RSP: 39th.

## Failure modes

1. **Selling the rebound.** tightening after a rebound's first big day sells lots the rebound would have carried further.

## Related and equivalent algorithms

* D15 (realized skewness): the intraday version of the same lottery idea.

## Open questions

* Does MAX on the Nasdaq-100's members (a breadth of lottery stocks) carry more than QQQ's own?

## References

Each item says what was checked.

* Bali, T. G., Cakici, N., Whitelaw, R. F. (2011). "Maxing out: Stocks as lotteries and the cross-section of expected returns." *JFE* 99(2), 427-446. Secondary.
