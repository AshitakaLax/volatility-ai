---
name: variance-risk-premium-timing
title: "Variance Risk Premium Timing"
description: >-
  Allows a calm re-entry after a regime exit only while the 30-day variance risk premium
  (VIX squared over 12 minus a HAR forecast of the next month's realized variance) is
  positive, or above its median. Reach for it to tell a panic-priced bottom (high premium)
  from a fundamental volatility spike. The premium predicts at monthly to quarterly
  horizons, not daily. Measured: the published sign never binds; tighter forms cost
  return.
kind: algorithm
id: D18
family: Regime / variance risk premium
roles: [regime_filter, sizer, forecaster]
inputs: [vix_family, ohlcv_intraday]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: rejected
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:variance_risk_premium, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D3, D5, RK114, RK21]
evidence: strong
influence_tier: harmful
influence_score: -93.5
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Variance Risk Premium Timing

**Ledger ID D18** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Allows a calm re-entry after a regime exit only while the 30-day variance risk premium (VIX squared over 12 minus a HAR forecast of the next month's realized variance) is positive, or above its median. Reach for it to tell a panic-priced bottom (high premium) from a fundamental volatility spike. The premium predicts at monthly to quarterly horizons, not daily. Measured here: the published re-entry condition (VRP > 0) never blocked a re-entry, because VIX squared exceeds 5-minute realized variance almost always, so it is the plain book exactly; requiring VRP above its median cost TQQQ 16.6 points of CAGR with 6.4 more drawdown, and the lot boost lost 0.5 points. The screen rated the information harmful (skill -94). Rejected for this book.

## The rule

### As published

Bollerslev, Tauchen & Zhou (2009); Bekaert & Hoerova (2014):

```text
VRP[t] = VIX[t]^2 / 12 - E_t[RV over the next 22 sessions]      (monthly %^2)
E_t[RV] = HAR forecast from SPY's 5-minute realized variance (expanding OLS, refit every 21)
after a regime exit, the book may turn calm on t+1 only while VRP[t] > 0
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Above median | re-entry only while VRP is above its trailing median | the candidate list |
| Lot boost | calm lots x1.25 while VRP is above its 75th percentile | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Cboe VIX close | `vix_family` | implied variance | known at the close | present (`cboe_VIX.csv`) | - |
| SPY 5-minute returns | `ohlcv_intraday` | expected realized variance | one session's bars | present (warehouse, from 2016) | `tools/build_market_state_inputs.py` |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A re-entry filter changes exposure timing after a regime exit; a lot boost changes
size in calm. With 5-minute variance (no overnight gaps) the premium is almost always
positive, so the published sign test seldom binds: in this study it never blocked a
re-entry, and the median form is the informative one.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Re-entry filter | `build_regime(..., reentry_ok=...)` | allowed | measured (engine) |
| Lot multiplier | `lot_mult_by_date` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | no | measured (screen, primary form; null percentile TQQQ 0) | in scope |
| `index_etfs` | no | measured (screen, primary form; null percentile QQQ 4, SPY 0, IWM 14, RSP 2) | in scope |
| `bond_etfs` | no | measured (screen, primary form; null percentile TLT 29) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 12) | in scope |
| `individual_stocks` | no | measured (screen, primary form; null percentile AAPL 0) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Bollerslev, Tauchen & Zhou (2009)**, *RFS* 22(11): the variance premium predicts quarterly returns better than P/E, the default spread and cay. [checked: secondary]
* **Bekaert & Hoerova (2014)**, *Journal of Econometrics* 183(2) (NBER w18995): the premium predicts stock returns; conditional variance predicts activity. [checked: secondary]

### Against, and what it means here

* **Almeida et al. (2024)**, *JFQA*, Table 2: the 30-day VRP is insignificant one day ahead. [checked: full text] (read in the 2026-12-04 tail-risk review). *For this project:* only a weeks-long use is plausible.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: VRP > 0 left the book unchanged (it never bound); VRP above its median as a re-entry condition cost TQQQ 16.6 points of CAGR and 6.4 of drawdown, RSP 2.4 points; lots x1.25 on high VRP -0.45 points on TQQQ. Screen: harmful, skill -94.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/variance-risk-premium-timing/](evals/variance-risk-premium-timing/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **harmful** (suggested harmful), skill score -94 on the primary form; breadth 0%, harm breadth 88%, consistency across halves 19%, robust minimum skill -94; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | -94 | 0% | 0 | +26.2% (+32.9%) | -81.1% (-81.7%) | 2 | +10.3% (+11.3%) |
| a | -71 | 0% | 6 | -4.6% (+27.1%) | -88.0% (-81.7%) | 18 | +2.4% (+11.2%) |
| b | -62 | 0% | 7 | +21.2% (+27.1%) | -85.4% (-81.7%) | 14 | +11.0% (+11.2%) |

The judge: Primary (long only while VRP = VIX^2/12 - HAR E[RV] > 0; exposure 0.99): skill -93.5, harm breadth 87.5%; first halves 55-65, second halves 0-8, so the harm sits in 2022-2026. Both variants, at 23-26 changes/yr, are also harmful: long only while VRP is above its median -71 (TQQQ 6, AAPL 5), and 1.25 lots while VRP is high -62 (TQQQ 7, AAPL 0). The sign holds across readings and activity levels. Its reasons: no move: the primary's low activity weakens its own percentile, but the two variants, with ten times the activity, are harmful too, so the verdict does not rest on the primary's few spells.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: re-entry only while VRP > 0 | TQQQ | 1192 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | 0.10 of 20 |
| a: re-entry only while VRP > median | TQQQ | 833 | 31.66% | 36.28% | 0.873 | -15.19% | 10.17% | -16.57 | +6.39 | -0.741 | - |
| b: lot x1.25: VRP > 75th pct | TQQQ | 584 | 47.78% | 29.99% | 1.593 | -12.29% | 26.13% | -0.45 | +0.09 | -0.020 | - |
| p: re-entry only while VRP > 0 | RSP | 1464 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | +0.000 | 0.15 of 20 |
| a: re-entry only while VRP > median | RSP | 1095 | 3.13% | 21.20% | 0.148 | -11.89% | 0.46% | -2.39 | +0.18 | -0.115 | - |
| b: lot x1.25: VRP > 75th pct | RSP | 584 | 5.53% | 21.02% | 0.263 | -10.24% | 2.46% | +0.01 | -0.00 | +0.001 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**harmful**, skill score -94. Primary (long only while VRP = VIX^2/12 - HAR E[RV] > 0; exposure 0.99): skill -93.5, harm breadth 87.5%; first halves 55-65, second halves 0-8, so the harm sits in 2022-2026. Both variants, at 23-26 changes/yr, are also harmful: long only while VRP is above its median -71 (TQQQ 6, AAPL 5), and 1.25 lots while VRP is high -62 (TQQQ 7, AAPL 0). The sign holds across readings and activity levels. Median vs buy-and-hold: CAGR -1.4pp, MaxDD unchanged; 0 of 104 corrections improved (the rule is never out during one). TQQQ: CAGR 26.2% vs 32.9%, MaxDD -81.1% vs -81.7%, 0th percentile; the 1.25-lot variant deepens TQQQ's drawdown to -85.4%. RSP: 2nd percentile.

## Failure modes

1. **Never binds.** with intraday RV the premium is positive almost always; the sign test is then the incumbent.
2. **Bear-market premia.** the premium stays high through 2022's slide; re-entry is allowed into it.

## Related and equivalent algorithms

* D3 (0DTE upside VRP): the same-day premium; reference only.
* D5 (HF tail risk premium): a one-day tail premium from intraday returns.
* RK114 (short-vol VRP harvest): sells options, out of scope; this uses the premium as information.

## Open questions

* Does VRP measured with close-to-close variance (overnight included) bind where this one does not?

## References

Each item says what was checked.

* Bollerslev, T., Tauchen, G., Zhou, H. (2009). "Expected Stock Returns and Variance Risk Premia." *RFS* 22(11), 4463-4492. https://doi.org/10.1093/rfs/hhp008. Bibliographic record; findings secondary.
* Bekaert, G., Hoerova, M. (2014). "The VIX, the variance premium and stock market volatility." *Journal of Econometrics* 183(2), 181-192 (NBER w18995, https://doi.org/10.3386/w18995). Secondary.
