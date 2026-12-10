---
name: flight-to-safety-regime
title: "Flight-to-Safety Regime"
description: >-
  Pauses the grid's buying for 5 sessions after a flight-to-safety day: QQQ down more than
  1.5 standard deviations, TLT up more than 1, and the VIX up. Reach for it to separate
  systemic panics, where money flees to Treasuries, from equity-only pullbacks. Misses
  inflation bears such as 2022, when stocks and bonds fell together. Measured: the pause
  is neutral; the exit form costs.
kind: algorithm
id: D34
family: Cross-asset / flight to safety
roles: [entry_gate, regime_filter]
inputs: [ohlcv_daily, multi_asset_closes, vix_family]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, bond_etfs]
project_fit: reference_only
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:flight_to_safety, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D41, D4, RK21]
evidence: strong
influence_tier: moderate
influence_score: 52.5
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Flight-to-Safety Regime

**Ledger ID D34** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Pauses the grid's buying for 5 sessions after a flight-to-safety day: QQQ down more than 1.5 standard deviations, TLT up more than 1, and the VIX up. Reach for it to separate systemic panics, where money flees to Treasuries, from equity-only pullbacks. Misses inflation bears such as 2022, when stocks and bonds fell together. Measured here: the 5-session pause after a flight-to-safety day changed TQQQ's CAGR by +0.5 points with no drawdown change (null rank 0.65); only 32 of its 265 paused sessions were calm. Forcing a regime exit on FTS days cost 3.2 points with 2.1 more drawdown, the risk governor's finding for vetoes again. RSP moved by under 0.4. The screen rated the information moderate (skill +52), across every equity index. Reference only for this book.

## The rule

### As published

Baele, Bekaert, Inghelbrecht & Wei (2020) identify flight-to-safety days from stock
and bond returns (model averaging). The simple threshold form:

```text
FTS[t] = r_QQQ < -1.5 sd_63  and  r_TLT > +1.0 sd_63  and  VIX up on the day
pause new buys for 5 sessions from t+1
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Regime exit | an FTS day forces a turbulent reading (a veto) | the candidate list |
| Cluster block | no re-entry for 10 sessions after 2+ FTS days in 10 | the candidate list |
| IEF | 7-10 year Treasuries instead of TLT (not run) | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| QQQ daily closes and volume | `ohlcv_daily` | the signal | known at the close; acted on next session | present (`data/external/yahoo_QQQ.csv`) | - |
| TLT daily closes | `multi_asset_closes` | the bond leg | known at the close | present (`yahoo_TLT.csv`) | - |
| Cboe VIX close | `vix_family` | the volatility leg | known at the close | present | - |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A gate after rare panic days (265 paused sessions in ten years); the veto form
forces exits on them, which costs return in this book (the governor's finding for
vetoes).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Buy gate | `caution_by_date` | allowed | measured (engine) |
| Regime exit trigger | `build_regime(..., veto=...)` | allowed | measured (engine) |
| Re-entry block | `reentry_ok` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | inconclusive | measured (screen, primary form; null percentile TQQQ 66) | in scope |
| `index_etfs` | yes | measured (screen, primary form; null percentile QQQ 94, SPY 78, IWM 86, RSP 74) | in scope |
| `bond_etfs` | no | measured (screen, primary form; null percentile TLT 4) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 7) | in scope |
| `individual_stocks` | yes | measured (screen, primary form; null percentile AAPL 90) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Baele, Bekaert, Inghelbrecht & Wei (2020)**, *RFS* 33(2): FTS days are under 2% of the sample, with a 2.7% average bond-equity return differential and flows out of equity funds into bonds and money markets. [checked: abstract]

### Against, and what it means here

* *For this project:* 2022's bear had few FTS days; the rule targets 2008- and 2020-style panics, of which the sample holds one.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: pause 5 sessions after an FTS day: TQQQ +0.50 points, drawdown 0.00, null rank 0.65; regime exit after an FTS day: -3.17 points, drawdown +2.12; no re-entry for 10 sessions after a cluster: +0.28. RSP: -0.11, -0.36, -0.29. Screen: moderate, skill +52.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/flight-to-safety-regime/](evals/flight-to-safety-regime/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **moderate** (suggested moderate), skill score +52 on the primary form; breadth 38%, harm breadth 25%, consistency across halves 62%, robust minimum skill -44; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | +52 | 38% | 66 | +37.3% (+38.4%) | -82.7% (-81.7%) | 74 | +9.5% (+10.8%) |
| a | -44 | 0% | 68 | +38.3% (+38.4%) | -82.6% (-81.7%) | 30 | +9.9% (+10.8%) |
| b | +88 | 62% | 62 | +37.3% (+38.4%) | -83.4% (-81.7%) | 98 | +11.5% (+10.8%) |

The judge: Primary (cash for 5 sessions after a flight-to-safety day; exposure 0.88, 9.6-10 changes/yr): skill +52.5 (median percentile 76), breadth 37.5% (QQQ 94, AAPL 90, IWM 86), consistency 62.5%, uplift +0.036; equities 66-94, TLT 4, GLD 7. Equity halves mostly agree (TQQQ 56/82, RSP 60/89, SPY 70/83, IWM 74/94), but QQQ (86/48) and AAPL (90/30) score mainly in the first half (2002-2014, including 2008). Robustness is mixed: the one-session form scores -44.5, the 10-session cluster form +87.5 at 2.2-2.7 changes/yr. Its reasons: no move: moderate by skill and breadth, with equity halves mostly in agreement; the one-session form's collapse is a warning, but the longer holds agree in sign, and TQQQ shows no drawdown benefit, so nothing supports moving up.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: pause 5 sessions after an FTS day | TQQQ | 265 | 48.73% | 29.89% | 1.630 | -12.26% | 27.03% | +0.50 | -0.00 | +0.017 | 0.65 of 20 |
| a: regime exit (veto) after an FTS day | TQQQ | 1164 | 45.06% | 32.01% | 1.407 | -13.98% | 28.04% | -3.17 | +2.12 | -0.206 | - |
| b: no re-entry for 10 sessions after an FTS cluster | TQQQ | 1183 | 48.51% | 30.06% | 1.614 | -12.31% | 27.96% | +0.28 | +0.17 | +0.000 | - |
| p: pause 5 sessions after an FTS day | RSP | 265 | 5.42% | 21.02% | 0.258 | -10.24% | 2.25% | -0.11 | +0.00 | -0.005 | 0.45 of 20 |
| a: regime exit (veto) after an FTS day | RSP | 1431 | 5.16% | 20.93% | 0.247 | -10.24% | 1.63% | -0.36 | -0.09 | -0.016 | - |
| b: no re-entry for 10 sessions after an FTS cluster | RSP | 1447 | 5.23% | 21.22% | 0.247 | -10.23% | 2.09% | -0.29 | +0.20 | -0.016 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**moderate**, skill score +52. Primary (cash for 5 sessions after a flight-to-safety day; exposure 0.88, 9.6-10 changes/yr): skill +52.5 (median percentile 76), breadth 37.5% (QQQ 94, AAPL 90, IWM 86), consistency 62.5%, uplift +0.036; equities 66-94, TLT 4, GLD 7. Equity halves mostly agree (TQQQ 56/82, RSP 60/89, SPY 70/83, IWM 74/94), but QQQ (86/48) and AAPL (90/30) score mainly in the first half (2002-2014, including 2008). Robustness is mixed: the one-session form scores -44.5, the 10-session cluster form +87.5 at 2.2-2.7 changes/yr. Median vs buy-and-hold: CAGR -1.4pp, MaxDD +8.2pp, Calmar +0.004; 66 of 120 corrections improved (+3.5%). QQQ: MaxDD -42.9% vs -53.4% for -1.2pp CAGR. RSP: 74th, MaxDD -51.3% vs -59.9% for -1.3pp CAGR. TQQQ: CAGR 37.3% vs 38.4%, MaxDD -82.7% vs -81.7%, 66th percentile, 11 of 15 corrections improved (+10.1%), so no drawdown benefit on the project's instrument.

## Failure modes

1. **One panic in sample.** 2020 is the only large FTS episode after 2016.

## Related and equivalent algorithms

* D41 (stock-bond correlation): the 2022 case FTS misses.
* RK21 (VIX regime): implied volatility alone.

## Open questions

* Does the paper's model-averaged FTS indicator flag different days from this threshold form?

## References

Each item says what was checked.

* Baele, L., Bekaert, G., Inghelbrecht, K., Wei, M. (2020). "Flights to Safety." *RFS* 33(2), 689-746. https://doi.org/10.1093/rfs/hhz055. Abstract (Crossref).
