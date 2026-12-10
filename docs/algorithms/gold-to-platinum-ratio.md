---
name: gold-to-platinum-ratio
title: "Gold-to-Platinum Ratio"
description: >-
  Boosts calm-grid lots while the gold-to-platinum price ratio (GLD over PPLT) is more
  than half a standard deviation above its last year's mean. Reach for it as a
  tail-risk-compensation signal from two commodity ETFs. Platinum has had secular demand
  shifts; the ratio drifts. Measured: worse on TQQQ in every form.
kind: algorithm
id: D36
family: Cross-asset / commodity tail-risk proxy
roles: [sizer, regime_filter]
inputs: [commodity_prices, multi_asset_closes]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: rejected
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:gold_platinum_z, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D6, D10]
evidence: published
influence_tier: harmful
influence_score: -56.0
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Gold-to-Platinum Ratio

**Ledger ID D36** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Boosts calm-grid lots while the gold-to-platinum price ratio (GLD over PPLT) is more than half a standard deviation above its last year's mean. Reach for it as a tail-risk-compensation signal from two commodity ETFs. Platinum has had secular demand shifts; the ratio drifts. Measured here, it hurt in every form: larger calm lots while the gold-to-platinum ratio is high cost the TQQQ book 0.9 points of CAGR with 1.0 more drawdown (null rank 0.30), the futures version the same, and the re-entry filter 10.6 points with 8.9 more drawdown. RSP did not move except on the re-entry form (-3.3 points). The screen: harmful (skill -56). Rejected; platinum's structural slump keeps the ratio high for years.

## The rule

### As published

Huang & Kilic (2019): gold falls less than platinum in bad times, so a high gold-to-
platinum ratio marks high economic tail risk and predicts higher stock returns.

```text
z[t] = (GLD/PPLT[t] - mean over 252) / sd over 252
calm lots x1.25 on t+1 while z[t] > +0.5
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Re-entry filter | re-enter after a regime exit only while z > +0.5 | the candidate list |
| Futures ratio | GC=F / PL=F instead of the ETFs | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| GLD and PPLT closes | `commodity_prices` | the ratio | known at the close | GLD present; PPLT fetched 2026-12-05 (`yahoo_PPLT.csv`) | Yahoo |
| Gold and platinum futures (GC=F, PL=F) | `commodity_prices` | variant b | known at the close | fetched 2026-12-05 | Yahoo |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A sizer: bigger calm lots while the ratio is high (1,689 sessions, most of the decade
since 2019's platinum slump), so mostly more inventory throughout.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Lot multiplier | `lot_mult_by_date` | allowed | measured (engine) |
| Re-entry filter | `reentry_ok` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | no | measured (screen, primary form; null percentile TQQQ 6) | in scope |
| `index_etfs` | no | measured (screen, primary form; null percentile QQQ 32, SPY 10, IWM 8, RSP 12) | in scope |
| `bond_etfs` | yes | measured (screen, primary form; null percentile TLT 75) | in scope |
| `commodity_etfs` | yes | measured (screen, primary form; null percentile GLD 84) | in scope |
| `individual_stocks` | yes | measured (screen, primary form; null percentile AAPL 92) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Huang & Kilic (2019)**, *JFE* 132(3): the gold-to-platinum ratio tracks economic tail risk, correlates with option-implied tail measures and predicts stock returns in the time series and the cross-section. [checked: secondary] (no abstract on Crossref)

### Against, and what it means here

* *For this project:* the z-score is high for years at a time after platinum's structural slump, so it is a level, not a timing signal, over this window.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: lots x1.25 while the GLD/PPLT z-score > +0.5: TQQQ CAGR -0.86 points, drawdown +0.96, null rank 0.30; re-entry only while z > +0.5: -10.62, drawdown +8.87; futures ratio -0.90. RSP: -0.04, -3.34, -0.04. Screen: harmful, skill -56.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/gold-to-platinum-ratio/](evals/gold-to-platinum-ratio/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **harmful** (suggested harmful), skill score -56 on the primary form; breadth 25%, harm breadth 50%, consistency across halves 25%, robust minimum skill -58; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | -56 | 25% | 6 | +32.4% (+35.6%) | -87.3% (-81.7%) | 12 | +12.9% (+11.9%) |
| a | -52 | 25% | 12 | +9.7% (+35.6%) | -70.3% (-81.7%) | 18 | +5.0% (+11.9%) |
| b | -58 | 0% | 2 | +31.5% (+35.6%) | -88.0% (-81.7%) | 18 | +10.7% (+10.3%) |

The judge: Skill -56 (median 22nd percentile), harm breadth 50% (TQQQ 6.5, RSP 11.5, SPY 10, IWM 7.5), consistency 25%, uplift -0.020 Calmar; both halves are below the null on TQQQ (19.5/8), RSP, QQQ, SPY and IWM. Every form is harmful (p -56, long-only a -52, futures b -57.5 over 25 years). Above the null only on GLD (84, its own ratio), AAPL (91.5, first half) and TLT (75, first half). Its reasons: kept at harmful: causality passes on all assets and forms, 8.9-10.9 changes per year is ample activity, and the harm is consistent across halves, all three forms and both data sources; no validity concern argues for a move.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: lot x1.25 while GLD/PPLT z > +0.5 | TQQQ | 1689 | 47.37% | 30.85% | 1.535 | -12.91% | 24.97% | -0.86 | +0.96 | -0.078 | 0.30 of 20 |
| a: re-entry only while GLD/PPLT z > +0.5 | TQQQ | 973 | 37.61% | 38.76% | 0.970 | -15.35% | 21.14% | -10.62 | +8.87 | -0.643 | - |
| b: lot x1.25 while gold/platinum futures z > +0.5 | TQQQ | 1534 | 47.33% | 30.84% | 1.535 | -12.89% | 24.92% | -0.90 | +0.94 | -0.079 | - |
| p: lot x1.25 while GLD/PPLT z > +0.5 | RSP | 1689 | 5.48% | 21.07% | 0.260 | -10.24% | 2.37% | -0.04 | +0.04 | -0.003 | 0.55 of 20 |
| a: re-entry only while GLD/PPLT z > +0.5 | RSP | 1157 | 2.19% | 26.64% | 0.082 | -8.78% | -0.62% | -3.34 | +5.62 | -0.181 | - |
| b: lot x1.25 while gold/platinum futures z > +0.5 | RSP | 1534 | 5.48% | 21.05% | 0.261 | -10.24% | 2.37% | -0.04 | +0.02 | -0.002 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**harmful**, skill score -56. Skill -56 (median 22nd percentile), harm breadth 50% (TQQQ 6.5, RSP 11.5, SPY 10, IWM 7.5), consistency 25%, uplift -0.020 Calmar; both halves are below the null on TQQQ (19.5/8), RSP, QQQ, SPY and IWM. Every form is harmful (p -56, long-only a -52, futures b -57.5 over 25 years). Above the null only on GLD (84, its own ratio), AAPL (91.5, first half) and TLT (75, first half). Median +1.0pp CAGR for -6.2pp max drawdown against buy-and-hold: the cost-free 1.15 average exposure buys return with risk. TQQQ: +32.4% vs +35.6% CAGR and -87.3% vs -81.7% drawdown (6.5th percentile), worse on both axes despite more exposure. RSP: +12.9% vs +11.9% CAGR, -46.6% vs -39.0% drawdown (11.5th). Corrections: 18 of 120 improved, median mean excess -2.2% (TQQQ 0/15, -5.7%).

## Failure modes

1. **Structural drift.** platinum's autocatalyst demand fell after 2015; the ratio's trend swamps its cycle.

## Related and equivalent algorithms

* D6 (left jump tail) and D10 (SKEW): option-implied tail measures the ratio is said to track.

## Open questions

* On a longer history (1990s on) with a detrended ratio, does the paper's monthly predictability appear?

## References

Each item says what was checked.

* Huang, D., Kilic, M. (2019). "Gold, platinum, and expected stock returns." *JFE* 132(3), 50-75. https://doi.org/10.1016/j.jfineco.2018.11.004. Bibliographic record; findings secondary.
