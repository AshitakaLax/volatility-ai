---
name: yield-curve-inversion-conditioning
title: "Yield-Curve Inversion Conditioning"
description: >-
  Widens the buy step by 1.25x while the 10-year minus 3-month Treasury spread is
  inverted, conditioning the grid on recession risk without vetoing the regime. Reach for
  it as a slow macro conditioner of spacing or re-entry, never as a veto. Inversions lead
  recessions by 2-8 quarters; 2022-24's long inversion came with a QQQ rally. Measured:
  costs return through 2022-24's long inversion.
kind: algorithm
id: D42
family: Macro / term spread
roles: [entry_level, regime_filter]
inputs: [rates_curve]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: rejected
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:build_regime, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D46, D41, RK17]
evidence: strong
influence_tier: harmful
influence_score: -27.0
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Yield-Curve Inversion Conditioning

**Ledger ID D42** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Widens the buy step by 1.25x while the 10-year minus 3-month Treasury spread is inverted, conditioning the grid on recession risk without vetoing the regime. Reach for it as a slow macro conditioner of spacing or re-entry, never as a veto. Inversions lead recessions by 2-8 quarters; 2022-24's long inversion came with a QQQ rally. Measured here, it costs: a wider step while the curve is inverted cost the TQQQ book 1.0 point of CAGR with no drawdown gain, mostly in the 2022-24 inversion while QQQ rallied; the stricter re-entry while inverted cost 2.0 points. RSP moved by under 0.1. The screen rated the information harmful (skill -27). Rejected as a conditioner of this book.

## The rule

### As published

Estrella & Mishkin (1998): beyond two quarters, the 10-year minus 3-month spread
predicts US recessions better than other financial variables out of sample. The rule:

```text
on t+1: the calm grid's step x1.25 while T10Y3M[t] < 0
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Re-entry run | while inverted, re-entry needs 5 raw-calm readings in a row | the candidate list |
| 10y-2y | the 10-year minus 2-year spread | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| 10y-3m and 10y-2y spreads (FRED T10Y3M, T10Y2Y) | `rates_curve` | the signal | stamped at publication | present | - |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A spacing lever that was on for 741 sessions: on and off in 2019, two weeks in
February-March 2020, without a break from late October 2022 to mid-December 2024, and
on and off in 2025. Fewer buys in long stretches, most of them rising markets.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Spacing widener | `step_mult_by_date` | allowed | measured (engine) |
| Re-entry run | `build_regime(..., reentry_run=...)` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | no | measured (screen, primary form; null percentile TQQQ 6) | in scope |
| `index_etfs` | inconclusive | measured (screen, primary form; null percentile QQQ 58, SPY 30, IWM 32, RSP 41) | in scope |
| `bond_etfs` | inconclusive | measured (screen, primary form; null percentile TLT 67) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 22) | in scope |
| `individual_stocks` | yes | measured (screen, primary form; null percentile AAPL 81) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Estrella & Mishkin (1998)**, *REStat* 80(1): the yield-curve slope outperforms other financial and macro indicators in predicting recessions beyond two quarters. [checked: secondary]

### Against, and what it means here

* *For this project:* the curve was inverted from late 2022 through 2024 while QQQ rose strongly; recession prediction is not return timing.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: step x1.25 while 10y-3m < 0: TQQQ -1.03 points of CAGR, drawdown +0.03; 5 calm readings to re-enter while inverted -1.96; 10y-2y -0.57; RSP within 0.1. Screen: harmful, skill -27.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/yield-curve-inversion-conditioning/](evals/yield-curve-inversion-conditioning/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **harmful** (suggested harmful), skill score -27 on the primary form; breadth 12%, harm breadth 12%, consistency across halves 50%, robust minimum skill -27; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | -27 | 12% | 6 | +26.3% (+39.3%) | -85.5% (-81.7%) | 41 | +8.9% (+11.2%) |
| b | -2 | 25% | 57 | +32.9% (+39.3%) | -79.1% (-81.7%) | 34 | +9.1% (+11.2%) |

The judge: Median null percentile 36.5 (skill -27), breadth 12.5% (AAPL 81), harm breadth 12.5% (TQQQ 6.5). The halves disagree: TQQQ 86 then 5, QQQ 77 then 4.5, AAPL 94.5 then 10.5. The 10y-2y variant sits at the null (-2). Uplift -0.008 Calmar. This is the first run with inversions visible: the loader used to drop every negative spread, and now keeps them. Its reasons: kept at harmful: skill -27 is just past the line and the evidence is a few long episodes, but TQQQ (6.5th percentile, -13pp CAGR) and a CAGR below buy-and-hold on every asset support the label, and the thin episode count is a validity concern that bars an upward move.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: step x1.25 while 10y-3m < 0 | TQQQ | 741 | 47.20% | 29.92% | 1.577 | -12.25% | 24.24% | -1.03 | +0.03 | -0.036 | 0.05 of 20 |
| a: 5 calm readings to re-enter while 10y-3m < 0 | TQQQ | 1147 | 46.27% | 30.68% | 1.508 | -12.33% | 24.39% | -1.96 | +0.78 | -0.105 | - |
| b: step x1.25 while 10y-2y < 0 | TQQQ | 546 | 47.66% | 29.94% | 1.592 | -12.26% | 25.20% | -0.57 | +0.05 | -0.022 | - |
| p: step x1.25 while 10y-3m < 0 | RSP | 741 | 5.59% | 21.04% | 0.266 | -10.27% | 2.60% | +0.07 | +0.01 | +0.003 | 0.40 of 20 |
| a: 5 calm readings to re-enter while 10y-3m < 0 | RSP | 1424 | 5.17% | 21.13% | 0.245 | -11.39% | 1.88% | -0.35 | +0.11 | -0.018 | - |
| b: step x1.25 while 10y-2y < 0 | RSP | 546 | 5.60% | 21.02% | 0.267 | -10.25% | 2.61% | +0.08 | +0.00 | +0.004 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**harmful**, skill score -27. Median null percentile 36.5 (skill -27), breadth 12.5% (AAPL 81), harm breadth 12.5% (TQQQ 6.5). The halves disagree: TQQQ 86 then 5, QQQ 77 then 4.5, AAPL 94.5 then 10.5. The 10y-2y variant sits at the null (-2). Uplift -0.008 Calmar. This is the first run with inversions visible: the loader used to drop every negative spread, and now keeps them. TQQQ: CAGR 26.3% vs 39.3% (-13.1pp), max drawdown -85.5% vs -81.7%, Calmar 0.31 vs 0.48 (null 0.38). It improved the 2019, 2020, 2024 and 2025 correction windows (5 of 15, mean excess +6.9%) but sat in cash through most of the 2022-24 inversion's advance. RSP: CAGR 8.9% vs 11.2%, drawdown -60.1% vs -59.9%. CAGR is below buy-and-hold on all eight assets; median dMaxDD 0; 32 of 141 corrections improved.

## Failure modes

1. **Long false alarm.** two years of inversion with a bull market.

## Related and equivalent algorithms

* D46 (NFCI growth-at-risk): another slow macro conditioner.
* RK17 (10-month moving-average filter): the price-trend version of a slow conditioner.

## Open questions

* Is un-inversion (the curve turning positive again) a better caution signal than inversion?

## References

Each item says what was checked.

* Estrella, A., Mishkin, F. S. (1998). "Predicting U.S. Recessions: Financial Variables as Leading Indicators." *REStat* 80(1), 45-61. https://doi.org/10.1162/003465398557320. Bibliographic record; findings secondary.
