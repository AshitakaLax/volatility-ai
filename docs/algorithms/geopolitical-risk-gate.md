---
name: geopolitical-risk-gate
title: "Geopolitical Risk Gate"
description: >-
  Pauses the grid's buying for three sessions after Caldara and Iacoviello's daily
  geopolitical-threats index rises above its 95th percentile of the last year. Reach for
  it as a news-based tail-risk gate for wars, terrorism and international crises. The
  daily file refreshes about weekly, so a reading is usable only days later. Measured: the
  pause cost TQQQ return; weekly lag.
kind: algorithm
id: D29
family: Macro / news-based geopolitical risk
roles: [entry_gate]
inputs: [macro_releases]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: rejected
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:trailing_quantile, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D39, RK293]
evidence: published
influence_tier: harmful
influence_score: -79.5
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Geopolitical Risk Gate

**Ledger ID D29** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Pauses the grid's buying for three sessions after Caldara and Iacoviello's daily geopolitical-threats index rises above its 95th percentile of the last year. Reach for it as a news-based tail-risk gate for wars, terrorism and international crises. The daily file refreshes about weekly, so a reading is usable only days later. Measured here, it hurt: the 3-session pause after a geopolitical-threats spike cost the TQQQ book 2.9 points of CAGR for 1.2 points less drawdown (Calmar -0.03, null rank 0.40); the 90th-percentile form cost 4.8 points. The total index cut drawdown 3.6 points at 2.1 points of CAGR. RSP moved by under 0.7 points. The screen rated the information harmful (skill -80) on every equity asset. Rejected; the week's publication lag is part of why.

## The rule

### As published

Caldara & Iacoviello (2022) count newspaper articles on adverse geopolitical events and
threats. The gate:

```text
pause new buys for 3 sessions after GPRD_THREAT[t] > 95th percentile of GPRD_THREAT[t-252 .. t-1]
(each daily value stamped seven days after its date: the file refreshes about weekly)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Total GPR | the whole index instead of the threats sub-index | the candidate list |
| 90th percentile | a looser threshold | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily GPR, threats and acts (matteoiacoviello.com) | `macro_releases` | the signal | stamped 7 days after its date | fetched 2026-12-05 (`gpr_GPRD*.csv`, `tools/fetch_research_inputs.py`) | the authors' daily .xls; needs xlrd |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A gate: it pauses calm-grid buying after geopolitical shocks (426 sessions in ten years
with the 3-session hold). With a week's publication lag the pause starts after the market has
usually reacted.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Buy gate | `caution_by_date` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | no | measured (screen, primary form; null percentile TQQQ 6) | in scope |
| `index_etfs` | no | measured (screen, primary form; null percentile QQQ 0, SPY 6, IWM 9, RSP 12) | in scope |
| `bond_etfs` | yes | measured (screen, primary form; null percentile TLT 92) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 40) | in scope |
| `individual_stocks` | no | measured (screen, primary form; null percentile AAPL 37) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Caldara & Iacoviello (2022)**, *AER* 112(4): the GPR index spikes in wars and crises; higher geopolitical risk foreshadows lower investment and employment and is associated with higher disaster probability and larger downside risks, through both threats and acts. [checked: abstract]

### Against, and what it means here

* *For this project:* the evidence is about activity and downside risk, not next-session returns, and a week's lag makes it a slow gate.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: pause 3 sessions after GPR threats > 95th percentile: TQQQ CAGR -2.89 points, drawdown -1.21, Calmar -0.033, null rank 0.40; total GPR -2.11 points, drawdown -3.56 (Calmar +0.138); 90th percentile -4.83. RSP: +0.08 (null 0.75), +0.22, -0.67. Screen: harmful, skill -80.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/geopolitical-risk-gate/](evals/geopolitical-risk-gate/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **harmful** (suggested harmful), skill score -80 on the primary form; breadth 12%, harm breadth 62%, consistency across halves 19%, robust minimum skill -80; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | -80 | 12% | 6 | +18.5% (+35.5%) | -81.7% (-81.7%) | 12 | +5.5% (+10.3%) |
| a | -38 | 0% | 32 | +25.8% (+35.5%) | -77.7% (-81.7%) | 79 | +8.4% (+10.3%) |
| b | -58 | 12% | 10 | +13.4% (+35.5%) | -80.0% (-81.7%) | 26 | +4.5% (+10.3%) |

The judge: Below the exposure-matched null on every equity asset (TQQQ 6th, RSP 12th, QQQ 0th, SPY 6th, IWM 9th percentile), in both halves (TQQQ 11/10.5, RSP 22.5/10, SPY 12/4); skill -80, harm breadth 62%, consistency 19%, uplift -0.041 Calmar. Every form is negative (p -80, total index a -39, 90th percentile b -59). The only asset above the null is TLT (92nd), carried by its first half (95.5 then 31). Its reasons: kept at harmful: causality passes on all 8 assets and 3 forms with cuts from 1986-2011 to 2026, 15-17 changes per year is ample activity, and the harm holds in both halves and on every form, so nothing in sections 1-3 argues for a move.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: pause 3 sessions after GPR threats > 95th pct | TQQQ | 426 | 45.34% | 28.69% | 1.580 | -12.35% | 23.08% | -2.89 | -1.21 | -0.033 | 0.40 of 20 |
| a: pause 3 sessions after total GPR > 95th pct | TQQQ | 393 | 46.12% | 26.33% | 1.752 | -12.34% | 23.75% | -2.11 | -3.56 | +0.138 | - |
| b: pause 3 sessions after GPR threats > 90th pct | TQQQ | 731 | 43.40% | 27.03% | 1.606 | -13.07% | 21.04% | -4.83 | -2.87 | -0.008 | - |
| p: pause 3 sessions after GPR threats > 95th pct | RSP | 426 | 5.61% | 20.58% | 0.272 | -10.23% | 2.52% | +0.08 | -0.45 | +0.010 | 0.75 of 20 |
| a: pause 3 sessions after total GPR > 95th pct | RSP | 393 | 5.74% | 20.72% | 0.277 | -10.24% | 2.53% | +0.22 | -0.31 | +0.014 | - |
| b: pause 3 sessions after GPR threats > 90th pct | RSP | 731 | 4.86% | 21.04% | 0.231 | -10.17% | 2.07% | -0.67 | +0.02 | -0.032 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**harmful**, skill score -80. Below the exposure-matched null on every equity asset (TQQQ 6th, RSP 12th, QQQ 0th, SPY 6th, IWM 9th percentile), in both halves (TQQQ 11/10.5, RSP 22.5/10, SPY 12/4); skill -80, harm breadth 62%, consistency 19%, uplift -0.041 Calmar. Every form is negative (p -80, total index a -39, 90th percentile b -59). The only asset above the null is TLT (92nd), carried by its first half (95.5 then 31). Median -4.9pp CAGR for +0.8pp max drawdown against buy-and-hold: the 14% cash costs return and buys almost no drawdown. TQQQ: +18.5% vs +35.5% CAGR with the same -81.7% max drawdown (6th percentile). RSP: +5.5% vs +10.3% CAGR, -55.8% vs -59.9% (12th). Corrections: 54 of 135 improved, median mean excess +0.4% (TQQQ 8/15).

## Failure modes

1. **Late by construction.** the pause begins about a week after the threat headlines.

## Related and equivalent algorithms

* D39 (EPU): the policy-uncertainty counterpart from the same kind of newspaper count.

## Open questions

* With a same-day feed (the authors update the daily index weekly), would the pause act early enough?

## References

Each item says what was checked.

* Caldara, D., Iacoviello, M. (2022). "Measuring Geopolitical Risk." *AER* 112(4), 1194-1225. https://doi.org/10.1257/aer.20191823. Abstract (Crossref).
