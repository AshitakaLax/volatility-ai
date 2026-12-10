---
name: funding-liquidity-spread-gate
title: "Funding-Liquidity Spread Gate"
description: >-
  Pauses the grid's buying while the OFR funding-stress index is above its 85th percentile
  of the last year and rising, the money-market strain behind deleveraging spirals. Reach
  for it as an intermediary-stress gate for 2008- and 2020-style funding freezes. The
  published spread (commercial paper over bills) is not here; OFR's funding index stands
  in. Measured: the proxy's gain did not hold on the published spread.
kind: algorithm
id: D40
family: Macro / funding liquidity
roles: [entry_gate, regime_filter]
inputs: [financial_stress, rates_curve]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: reference_only
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:rising_above_quantile, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D7, RK92, C-MR1]
evidence: published
influence_tier: moderate
influence_score: 32.0
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Funding-Liquidity Spread Gate

**Ledger ID D40** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Pauses the grid's buying while the OFR funding-stress index is above its 85th percentile of the last year and rising, the money-market strain behind deleveraging spirals. Reach for it as an intermediary-stress gate for 2008- and 2020-style funding freezes. The published spread (commercial paper over bills) is not here; OFR's funding index stands in. Measured here, the result did not survive its own data check. Pausing while OFR's funding-stress index is high and rising added 0.8 points of CAGR to the TQQQ book and cut its drawdown from 29.9% to 27.0% (Calmar +0.20, null rank 0.85). The published spread, 3-month AA financial commercial paper minus the bill (fetched once the first round was done), moved the book by Calmar +0.007 (null rank 0.60), and OFR's index comes from a model that may be revised. The screen rated the information moderate (skill +32), and the published spread's information higher still (+58); the book does not show it. Reference only.

## The rule

### As published

Brunnermeier & Pedersen (2009): when funding tightens, margins rise and
deleveraging spirals cause illiquidity and crashes. The candidate list's spread is
3-month AA financial commercial paper minus the 3-month bill. Here:

```text
stress[t] = OFR FSI funding[t] > 85th percentile of the previous 252 and > its value 5 sessions earlier
pause new buys on t+1 while stress[t]
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| SOFR - 3-month bill | the candidate list's post-2018 spread (from 2018) | the candidate list |
| Re-entry filter | re-enter only while funding stress is below its median | the candidate list |
| CP - bill (DCPF3M - DTB3) | the published-style spread (not run: DCPF3M not in the repository) | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| OFR Financial Stress Index, funding | `financial_stress` | the signal (proxy) | stamped at publication | present (`ofr_FSI_FUNDING.csv`) | - |
| SOFR and the 3-month bill | `rates_curve` | variant a | stamped at publication | present (`fred_SOFR.csv`, `fred_DGS3MO.csv`) | - |
| 3-month AA financial CP rate | `rates_curve` | the published spread | FRED, next-day | missing (`DCPF3M`) | FRED (free); ask before fetching |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A gate on rare stress (406 sessions flagged on the OFR index): fewer buys while
funding strains. In 2022 money markets stayed calm while QQQ fell a third, so the gate
targets a different bear from the one that hurt this book.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Buy gate | `caution_by_date` | allowed | measured (engine) |
| Re-entry filter | `reentry_ok` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | yes | measured (screen, primary form; null percentile TQQQ 94) | in scope |
| `index_etfs` | yes | measured (screen, primary form; null percentile QQQ 54, SPY 78, IWM 96, RSP 90) | in scope |
| `bond_etfs` | inconclusive | measured (screen, primary form; null percentile TLT 41) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 22) | in scope |
| `individual_stocks` | no | measured (screen, primary form; null percentile AAPL 2) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Brunnermeier & Pedersen (2009)**, *RFS* 22(6): funding-liquidity shocks amplify market illiquidity, produce negative skewness and fat-tailed crashes. [checked: secondary]

### Against, and what it means here

* *For this project:* the risk governor already reads OFR stress (`fsi_rising`, the whole FSI); funding alone is a narrower slice.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: pause while OFR funding stress > 85th percentile and rising: TQQQ +0.80 points (2017-21 +0.7, 2022 on +0.9), drawdown -2.90, Calmar +0.203, null rank 0.85; the published CP-minus-bill spread (form c, added with its data): -0.88 points, drawdown -0.68, Calmar +0.007, null rank 0.60; SOFR minus the bill -1.76; re-entry below the median -7.82. RSP: +0.13, -0.20, -0.47, -1.30. Screen: moderate, skill +32; form c +58.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/funding-liquidity-spread-gate/](evals/funding-liquidity-spread-gate/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **moderate** (suggested moderate), skill score +32 on the primary form; breadth 38%, harm breadth 12%, consistency across halves 69%, robust minimum skill +32; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | +32 | 38% | 94 | +35.4% (+35.5%) | -68.1% (-81.7%) | 90 | +10.4% (+10.3%) |
| a | +89 | 75% | 80 | +35.8% (+29.8%) | -80.6% (-81.7%) | 98 | +13.4% (+11.8%) |
| b | +33 | 38% | 69 | +16.2% (+35.5%) | -58.1% (-81.7%) | 94 | +7.1% (+10.3%) |
| c | +58 | 50% | 83 | +38.6% (+35.5%) | -83.2% (-81.7%) | 100 | +12.1% (+10.3%) |

The judge: Skill +32 (median 66th percentile), breadth 37.5% (TQQQ 94, RSP 90, IWM 95.5), harm breadth 12.5% (AAPL 2.5), consistency 69%, robust min skill +32 across all four forms, uplift +0.015 Calmar. TQQQ (67.5/83.5) and RSP (89/92) beat the null in both halves. The published CP-bill spread (form c) is stronger still: skill +58, TQQQ 83/84, RSP 97.5/100. It is timing, not exposure: 13-14% cash, with the drawdown cut coming at roughly unchanged CAGR. Its reasons: kept at moderate: skill +32 with breadth 37.5% sits squarely in the band and is robust across forms and halves; the TQQQ and RSP rows would argue for strong, but the primary's OFR index is not shown point-in-time, and the tier may not move up past a validity concern.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: pause: OFR funding stress > 85th pct and rising | TQQQ | 406 | 49.03% | 26.99% | 1.817 | -12.23% | 27.06% | +0.80 | -2.90 | +0.203 | 0.85 of 20 |
| a: pause: SOFR - 3m bill > 85th pct and rising | TQQQ | 266 | 46.47% | 30.00% | 1.549 | -12.52% | 25.65% | -1.76 | +0.11 | -0.064 | - |
| b: re-entry only while funding stress < median | TQQQ | 986 | 40.41% | 29.25% | 1.382 | -4.69% | 25.64% | -7.82 | -0.64 | -0.232 | - |
| c: pause: 3m AA financial CP - 3m bill > 85th pct and rising | TQQQ | 325 | 47.35% | 29.21% | 1.621 | -12.29% | 25.52% | -0.88 | -0.68 | +0.007 | 0.60 of 20 |
| p: pause: OFR funding stress > 85th pct and rising | RSP | 406 | 5.65% | 21.02% | 0.269 | -10.24% | 2.15% | +0.13 | -0.00 | +0.006 | 0.85 of 20 |
| a: pause: SOFR - 3m bill > 85th pct and rising | RSP | 266 | 5.05% | 22.11% | 0.228 | -10.19% | 2.08% | -0.47 | +1.09 | -0.034 | - |
| b: re-entry only while funding stress < median | RSP | 1229 | 4.23% | 23.96% | 0.176 | -7.75% | 2.03% | -1.30 | +2.93 | -0.086 | - |
| c: pause: 3m AA financial CP - 3m bill > 85th pct and rising | RSP | 325 | 5.32% | 21.20% | 0.251 | -11.05% | 2.14% | -0.20 | +0.17 | -0.012 | 0.35 of 20 |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). The OFR pause flags 406 sessions, 72 of them calm. OFR's index is model-built and may be revised; the published spread is not.

## Influence ranking

**moderate**, skill score +32. Skill +32 (median 66th percentile), breadth 37.5% (TQQQ 94, RSP 90, IWM 95.5), harm breadth 12.5% (AAPL 2.5), consistency 69%, robust min skill +32 across all four forms, uplift +0.015 Calmar. TQQQ (67.5/83.5) and RSP (89/92) beat the null in both halves. The published CP-bill spread (form c) is stronger still: skill +58, TQQQ 83/84, RSP 97.5/100. It is timing, not exposure: 13-14% cash, with the drawdown cut coming at roughly unchanged CAGR. Median -1.1pp CAGR for +4.6pp max drawdown against buy-and-hold. TQQQ: +35.4% vs +35.5% CAGR, -68.1% vs -81.7% drawdown (94th percentile), 13.6 points less drawdown at no return cost. RSP: +10.4% vs +10.3% CAGR, -51.4% vs -59.9% (90th). Corrections: 53 of 120 improved, median mean excess +3.0% (TQQQ 7/15, +8.0%; RSP 7/15, +2.8%).

## Failure modes

1. **Quiet 2022.** funding stayed calm through the rate-hike bear.

## Related and equivalent algorithms

* D7 (excess bond premium): credit-market stress; reference only.
* The risk governor's `fsi_rising` and `credit` signals: measured outside-data stress votes.

## Open questions

* Does the published CP-bill spread (DCPF3M, free on FRED) behave differently from the OFR index?
* Is OFR's funding index revised after publication? Its archived vintages would settle whether the proxy's gain is real.

## References

Each item says what was checked.

* Brunnermeier, M. K., Pedersen, L. H. (2009). "Market Liquidity and Funding Liquidity." *RFS* 22(6), 2201-2238. Secondary.
