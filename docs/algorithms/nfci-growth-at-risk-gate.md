---
name: nfci-growth-at-risk-gate
title: "NFCI Growth-at-Risk Gate"
description: >-
  Widens the buy step by 1.25x while the Chicago Fed NFCI is tighter than average (above
  zero) and tightening over four weeks, Adrian et al.'s growth-at-risk condition. Reach
  for it as a slow, weekly conditioner of spacing when financial conditions tighten.
  Weekly and backward-looking; above zero only in rare stress. Measured: the published
  condition barely fires; no effect.
kind: algorithm
id: D46
family: Macro / financial conditions
roles: [entry_level, regime_filter]
inputs: [financial_stress]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: reference_only
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:build_regime, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D40, D42, D7]
evidence: strong
influence_tier: marginal
influence_score: 29.5
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# NFCI Growth-at-Risk Gate

**Ledger ID D46** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Widens the buy step by 1.25x while the Chicago Fed NFCI is tighter than average (above zero) and tightening over four weeks, Adrian et al.'s growth-at-risk condition. Reach for it as a slow, weekly conditioner of spacing when financial conditions tighten. Weekly and backward-looking; above zero only in rare stress. Measured here, the published condition (NFCI above zero and rising) held on six weekly readings since 2016, all in March-April 2020, and changed nothing; the percentile form added 0.4 points of CAGR on TQQQ with 0.5 less drawdown, inside the noise of this study. The screen: marginal (skill +30), on under one position change a year. NFCI's history is re-estimated weekly, and on NFCI as published each week (ALFRED vintages, fetched once the first round was done) the published rule fired on 9 sessions and changed nothing, and the percentile form moved TQQQ by +0.26 points (Calmar +0.007). Reference only.

## The rule

### As published

Adrian, Boyarchenko & Giannone (2019): tighter financial conditions raise the
conditional volatility and lower the conditional mean of GDP growth, so the lower
quantiles move and the upper stay stable. The rule:

```text
on t+1: step x1.25 while NFCI > 0 and NFCI is above its value four weeks earlier
(each weekly reading taken on its publication stamp)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| 80th percentile | NFCI above the 80th percentile of its last 52 weeks | the candidate list |
| ANFCI | the adjusted index, net of the business cycle | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Chicago Fed NFCI and ANFCI (FRED) | `financial_stress` | the signal | weekly, on publication stamps | present (`fred_NFCI.csv`, `fred_ANFCI.csv`) | - |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A spacing lever that, in the published zero-threshold form, was on for 29
sessions in ten years (March-April 2020): close to no effect by construction. The
percentile form is on far more often.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Spacing widener | `step_mult_by_date` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | no | measured (screen, primary form; null percentile TQQQ 0) | in scope |
| `index_etfs` | yes | measured (screen, primary form; null percentile QQQ 68, SPY 94, IWM 97, RSP 98) | in scope |
| `bond_etfs` | no | measured (screen, primary form; null percentile TLT 0) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 4) | in scope |
| `individual_stocks` | inconclusive | measured (screen, primary form; null percentile AAPL 62) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Adrian, Boyarchenko & Giannone (2019)**, *AER* 109(4): deteriorating financial conditions raise conditional volatility and lower the conditional mean of GDP growth; downside risk rises as conditions tighten while upside risk stays stable. [checked: abstract]

### Against, and what it means here

* *For this project:* the paper forecasts GDP growth, not returns; the risk governor's `nfci_tight` (NFCI above its one-year median) was measured as a vote and is not in its core set.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: NFCI > 0 and rising (29 sessions): no effect; NFCI above its 80th percentile: TQQQ +0.41 points of CAGR, drawdown -0.45; ANFCI: no effect; RSP within 0.1. Screen: marginal, skill +30.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/nfci-growth-at-risk-gate/](evals/nfci-growth-at-risk-gate/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **marginal** (suggested moderate), skill score +30 on the primary form; breadth 38%, harm breadth 38%, consistency across halves 31%, robust minimum skill -98; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | +30 | 38% | 0 | +32.9% (+37.7%) | -81.7% (-81.7%) | 98 | +12.4% (+10.8%) |
| a | +72 | 75% | 100 | +47.5% (+35.5%) | -58.0% (-81.7%) | 100 | +12.1% (+10.3%) |
| b | +62 | 50% | 8 | +32.6% (+37.7%) | -81.7% (-81.7%) | 98 | +10.7% (+10.8%) |
| c | -98 | 0% | 0 | +28.1% (+32.4%) | -81.7% (-81.7%) | 0 | +9.8% (+10.7%) |
| d | +24 | 38% | 90 | +29.3% (+32.4%) | -63.0% (-81.7%) | 6 | +5.2% (+10.7%) |

The judge: Primary skill +29.5 (median 65th percentile), breadth 37.5% (RSP 98, IWM 97, SPY 93.5) matched by harm breadth 37.5% (TQQQ 0.5, TLT 0, GLD 3.5); consistency 31%: the gains are in first halves (RSP 99 then 5.5, IWM 99 then 8, SPY 96 then 27) and TQQQ is 58 then 0.5; robust min skill -98.5. Form a (52-week 80th percentile, revised file) is the strong reading (skill +71.5; TQQQ 96.5/99.5, RSP 96/98) but keeps little of it on point-in-time data (form d +24.5, RSP 6.5). Its reasons: moved down one step: the primary reads a revised series from today's file, switches less than once a year (0.1 on TQQQ), and its skill lives in one half; the point-in-time version of the same rule (form c) scores -98.5.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: step x1.25: NFCI > 0 and rising over 4 weeks | TQQQ | 29 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | 0.10 of 20 |
| a: step x1.25: NFCI > 80th pct of 52 weeks | TQQQ | 594 | 48.64% | 29.45% | 1.652 | -12.17% | 26.67% | +0.41 | -0.45 | +0.038 | - |
| b: step x1.25: ANFCI > 0 and rising | TQQQ | 29 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | - |
| c: step x1.25: point-in-time NFCI > 0 and rising | TQQQ | 9 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | 0.30 of 20 |
| d: step x1.25: point-in-time NFCI > 80th pct of 52 weeks | TQQQ | 486 | 48.49% | 29.93% | 1.620 | -12.17% | 26.47% | +0.26 | +0.03 | +0.007 | - |
| p: step x1.25: NFCI > 0 and rising over 4 weeks | RSP | 29 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | +0.000 | 0.10 of 20 |
| a: step x1.25: NFCI > 80th pct of 52 weeks | RSP | 594 | 5.61% | 21.00% | 0.267 | -10.21% | 2.46% | +0.09 | -0.02 | +0.005 | - |
| b: step x1.25: ANFCI > 0 and rising | RSP | 29 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | +0.000 | - |
| c: step x1.25: point-in-time NFCI > 0 and rising | RSP | 9 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | +0.000 | 0.10 of 20 |
| d: step x1.25: point-in-time NFCI > 80th pct of 52 weeks | RSP | 486 | 5.58% | 21.02% | 0.265 | -10.21% | 2.46% | +0.06 | -0.01 | +0.003 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**marginal**, skill score +30. Primary skill +29.5 (median 65th percentile), breadth 37.5% (RSP 98, IWM 97, SPY 93.5) matched by harm breadth 37.5% (TQQQ 0.5, TLT 0, GLD 3.5); consistency 31%: the gains are in first halves (RSP 99 then 5.5, IWM 99 then 8, SPY 96 then 27) and TQQQ is 58 then 0.5; robust min skill -98.5. Form a (52-week 80th percentile, revised file) is the strong reading (skill +71.5; TQQQ 96.5/99.5, RSP 96/98) but keeps little of it on point-in-time data (form d +24.5, RSP 6.5). Median -0.5pp CAGR and no drawdown change against buy-and-hold; 0 of 140 corrections improved (median excess 0.0%). TQQQ: +32.9% vs +37.7% CAGR at the same -81.7% drawdown (0.5th percentile); its single cash episode, in the second half, cost return and missed the drawdown. RSP: +12.4% vs +10.8% CAGR, -38.9% vs -59.9% drawdown (98th), from first-half episodes in the revised history. Point-in-time form d: TQQQ -63.0% vs -81.7% drawdown for -3.1pp CAGR (90.5th), but RSP 6.5th.

## Failure modes

1. **Rarely on.** NFCI has been below zero for nearly all of the sample.

## Related and equivalent algorithms

* D40 (funding liquidity) and D7 (excess bond premium): other financial-conditions inputs.
* The risk governor's `nfci_tight` signal: the measured version.

## Open questions

* Is the relative form (a percentile) what the governor already measured, and with what result?

## References

Each item says what was checked.

* Adrian, T., Boyarchenko, N., Giannone, D. (2019). "Vulnerable Growth." *AER* 109(4), 1263-1289. https://doi.org/10.1257/aer.20161923. Abstract (Crossref).
