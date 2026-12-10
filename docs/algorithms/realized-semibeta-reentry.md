---
name: realized-semibeta-reentry
title: "Realized Semibeta Reentry"
description: >-
  Allows a calm re-entry only while QQQ's realized downside semibeta on SPY (co-falling,
  from 5-minute returns over 21 sessions) is above its median. Reach for it as a re-entry
  filter on compensated downside risk; the published use ranks stocks. The index form (QQQ
  on SPY) is an analogy; the paper's evidence is cross-sectional. Measured: the re-entry
  filter cost heavily on both funds.
kind: algorithm
id: D32
family: High-frequency covariation / semibetas
roles: [regime_filter, sizer]
inputs: [ohlcv_intraday]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, stock_universe]
project_fit: rejected
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:semibeta, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D2, D20, D24]
evidence: published
influence_tier: harmful
influence_score: -84.0
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Realized Semibeta Reentry

**Ledger ID D32** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Allows a calm re-entry only while QQQ's realized downside semibeta on SPY (co-falling, from 5-minute returns over 21 sessions) is above its median. Reach for it as a re-entry filter on compensated downside risk; the published use ranks stocks. The index form (QQQ on SPY) is an analogy; the paper's evidence is cross-sectional. Measured here, it hurt badly: requiring QQQ's downside semibeta on SPY above its median before re-entry cost the TQQQ book 28.5 points of CAGR with 7.9 more drawdown, and RSP 3.5 points; the 5-session form cost 7.9 and the lot boost 0.4. The screen: harmful (skill -84). Rejected; the index-on-index semibeta is an analogy the paper does not test.

## The rule

### As published

Bollerslev, Patton & Quaedvlieg (2022) split beta into four semibetas; the
negative-negative one (beta^N) earns a premium and the mixed one (beta^M-) a discount.

```text
beta_N[t] = sum r_i^- r_m^- / sum r_m^2   over 21 sessions of 5-minute returns (i = QQQ, m = SPY)
a turbulent book may turn calm on t+1 only while beta_N[t] > its trailing 252-session median
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| 5-session beta^N | a faster window | the candidate list |
| Lot boost | calm lots x1.25 while beta^N is above its 75th percentile | the candidate list |
| Constituent semibetas | across the top-10 holdings (not run: 5-minute constituent bars missing) | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| QQQ and SPY 5-minute returns | `ohlcv_intraday` | the semibeta sums | one session's bars | present (warehouse, from 2016) | `tools/build_market_state_inputs.py` |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A re-entry filter on the regime (exposure timing after an exit) or a size lever in
calm. QQQ's beta on SPY moves slowly, so the filter acts on few re-entries.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Re-entry filter | `reentry_ok` | allowed | measured (engine) |
| Lot multiplier | `lot_mult_by_date` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | no | measured (screen, primary form; null percentile TQQQ 0) | in scope |
| `index_etfs` | no | measured (screen, primary form; null percentile QQQ 0, SPY 4, IWM 12, RSP 28) | in scope |
| `bond_etfs` | no | measured (screen, primary form; null percentile TLT 14) | in scope |
| `commodity_etfs` | inconclusive | measured (screen, primary form; null percentile GLD 52) | in scope |
| `individual_stocks` | no | measured (screen, primary form; null percentile AAPL 1) | in scope |
| `stock_universe` | by mechanism | mechanism (not screened) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Bollerslev, Patton & Quaedvlieg (2022)**, *JFE* 144(1): beta^N predicts significantly higher, and beta^M- lower, returns, beyond coskewness and cokurtosis. [checked: secondary]

### Against, and what it means here

* *For this project:* the premium is for holding high-beta^N stocks; QQQ's beta on SPY is not a timing variable in the paper.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: re-entry only while beta^N(21) > its median: TQQQ CAGR -28.5 points, drawdown +7.9; beta^N(5) -7.9; lot boost -0.4; RSP -3.5 points. Screen: harmful, skill -84.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/realized-semibeta-reentry/](evals/realized-semibeta-reentry/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **harmful** (suggested harmful), skill score -84 on the primary form; breadth 0%, harm breadth 75%, consistency across halves 19%, robust minimum skill -84; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | -84 | 0% | 0 | -7.5% (+34.4%) | -86.8% (-81.7%) | 28 | +2.6% (+11.7%) |
| a | +2 | 12% | 20 | +3.6% (+35.0%) | -61.8% (-81.7%) | 80 | +4.6% (+11.6%) |
| b | -61 | 0% | 13 | +30.3% (+34.4%) | -85.0% (-81.7%) | 33 | +11.7% (+11.7%) |

The judge: Primary (long only while QQQ's 21-session beta^N on SPY is above its trailing median; exposure 0.50, 15 changes/yr): skill -84 (median percentile 8), harm breadth 75% (TQQQ 0, QQQ 0, AAPL 1, SPY 4, IWM 12, TLT 14), consistency 19%. Second halves 2-35, first halves 20-88. The 1.25-lot form scores -61 (TQQQ 13); the 5-session beta +2. Its reasons: no move: broadly harmful on the primary and the lot form, and worst on TQQQ.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: re-entry only while beta_N(21) > median | TQQQ | 818 | 19.69% | 37.77% | 0.521 | -21.37% | 7.43% | -28.54 | +7.88 | -1.092 | 0.00 of 20 |
| a: re-entry only while beta_N(5) > median | TQQQ | 1037 | 40.31% | 29.31% | 1.375 | -14.70% | 23.10% | -7.92 | -0.59 | -0.238 | - |
| b: lot x1.25: beta_N(21) > 75th pct | TQQQ | 652 | 47.86% | 30.25% | 1.582 | -12.24% | 25.14% | -0.37 | +0.36 | -0.031 | - |
| p: re-entry only while beta_N(21) > median | RSP | 1127 | 2.06% | 24.63% | 0.083 | -12.36% | -0.46% | -3.47 | +3.60 | -0.179 | 0.00 of 20 |
| a: re-entry only while beta_N(5) > median | RSP | 1358 | 4.91% | 22.86% | 0.215 | -9.44% | 3.78% | -0.61 | +1.84 | -0.048 | - |
| b: lot x1.25: beta_N(21) > 75th pct | RSP | 652 | 5.54% | 21.02% | 0.263 | -10.23% | 2.47% | +0.01 | -0.01 | +0.001 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**harmful**, skill score -84. Primary (long only while QQQ's 21-session beta^N on SPY is above its trailing median; exposure 0.50, 15 changes/yr): skill -84 (median percentile 8), harm breadth 75% (TQQQ 0, QQQ 0, AAPL 1, SPY 4, IWM 12, TLT 14), consistency 19%. Second halves 2-35, first halves 20-88. The 1.25-lot form scores -61 (TQQQ 13); the 5-session beta +2. Median vs buy-and-hold: CAGR -11.0pp, MaxDD +0.2pp. TQQQ: CAGR -7.5% vs 34.4%, MaxDD -86.8% vs -81.7%, worse on both. QQQ: MaxDD -44.5% vs -35.1%. RSP: 28th, CAGR 2.6% vs 11.7%, MaxDD -26.3% vs -39.0%.

## Failure modes

1. **Analogy, not replication.** an index-on-index semibeta mostly tracks the tech share of the market.

## Related and equivalent algorithms

* D2 (realized semivariance): single-asset downside variance from the same returns.

## Open questions

* With constituent 5-minute bars, does the paper's cross-sectional measure time the index?

## References

Each item says what was checked.

* Bollerslev, T., Patton, A. J., Quaedvlieg, R. (2022). "Realized semibetas: Disentangling 'good' and 'bad' downside risks." *JFE* 144(1), 227-246. https://doi.org/10.1016/j.jfineco.2021.05.056. Bibliographic record; findings secondary.
