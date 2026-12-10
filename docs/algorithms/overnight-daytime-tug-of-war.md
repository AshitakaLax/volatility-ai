---
name: overnight-daytime-tug-of-war
title: "Overnight-Daytime Tug of War"
description: >-
  Raises the calm grid's lot size while QQQ has often opened up and then fallen during the
  day (the 'tug of war' share of the last 21 sessions) against its last year. Reach for it
  as a dip-size amplifier on the idea that daytime selling then reverses. The published
  effect is cross-sectional in single stocks. Measured: the lot form does nothing; the
  re-entry form is not timing.
kind: algorithm
id: D12
family: Microstructure / overnight-daytime reversal
roles: [sizer, regime_filter]
inputs: [ohlcv_daily, ohlcv_intraday]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks]
project_fit: reference_only
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:tug_of_war, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [RK154, RK149, RK79]
evidence: published
influence_tier: moderate
influence_score: 46.5
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Overnight-Daytime Tug of War

**Ledger ID D12** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Raises the calm grid's lot size while QQQ has often opened up and then fallen during the day (the 'tug of war' share of the last 21 sessions) against its last year. Reach for it as a dip-size amplifier on the idea that daytime selling then reverses. The published effect is cross-sectional in single stocks. Measured here, no usable effect: bigger calm lots when the tug of war is frequent changed TQQQ by +0.01 points (null rank 0.60). The re-entry form cut TQQQ's drawdown 7.4 points but cost 8.8 points of CAGR, and its time-shifted copies did as well (post-hoc null rank 0.55): later re-entry, not ABNR's dates, does it; on RSP it cost 3.2 points with 8.3 more drawdown. The screen rated the information moderate (skill +46); the judge notes half its breadth is TLT and GLD. Reference only.

## The rule

### As published

Akbas, Boehmer, Jiang & Koch (2022): stocks whose positive overnight returns are
often followed by negative daytime returns ("tug of war") earn higher future returns.
The index form:

```text
hit[d]  = (ln(open[d]/close[d-1]) > 0) and (ln(close[d]/open[d]) < 0)
ABNR[t] = mean of hit over the last 21 sessions
calm-grid lot on t+1 = 1.25 x lot while ABNR[t] > 75th percentile of ABNR[t-252 .. t-1]
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| 10-session ABNR | a faster window | the candidate list |
| Re-entry confirmation | after a regime exit, return to calm only while ABNR is above its median | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| QQQ regular-session open and close | `ohlcv_intraday` | the signal | known at the close | present (warehouse, from 2016) | `tools/build_market_state_inputs.py` |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A sizer: bigger calm lots while the pattern is frequent add inventory and both
the harvest and the exposure at a regime exit. The re-entry form delays the return to
calm when the pattern is rare.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Calm-grid lot multiplier | `lot_mult_by_date` | allowed | measured (engine) |
| Re-entry filter | `reentry_ok` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | yes | measured (screen, primary form; null percentile TQQQ 82) | in scope |
| `index_etfs` | inconclusive | measured (screen, primary form; null percentile QQQ 80, SPY 66, IWM 62, RSP 41) | in scope |
| `bond_etfs` | yes | measured (screen, primary form; null percentile TLT 94) | in scope |
| `commodity_etfs` | yes | measured (screen, primary form; null percentile GLD 92) | in scope |
| `individual_stocks` | inconclusive | measured (screen, primary form; null percentile AAPL 55) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Akbas, Boehmer, Jiang & Koch (2022)**, *JFE* 145(3): higher tug-of-war intensity predicts higher returns, robust to excluding earnings months and out of sample in 1926-1962. [checked: secondary] (Crossref has no abstract)

### Against, and what it means here

* **Glasserman, Krstovski, Laliberte & Mamaysky (2025)**, arXiv 2507.04481: overnight news explains much of the overnight-intraday pattern. [checked: secondary]
* *For this project:* the stock-level arbitrage story is weaker for QQQ, one of the most liquid funds.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: lots x1.25 while ABNR(21) > its 75th percentile: TQQQ +0.01 points, null rank 0.60; ABNR(10): -0.16; re-entry only while ABNR(21) > its median: CAGR -8.79, drawdown -7.36, post-hoc null rank 0.55. RSP: -0.02, -0.01, -3.16 (drawdown +8.28). Screen: moderate, skill +46.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/overnight-daytime-tug-of-war/](evals/overnight-daytime-tug-of-war/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **moderate** (suggested moderate), skill score +46 on the primary form; breadth 50%, harm breadth 0%, consistency across halves 75%, robust minimum skill +46; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | +46 | 50% | 82 | +36.0% (+34.3%) | -81.7% (-81.7%) | 41 | +11.4% (+11.6%) |
| a | +50 | 38% | 82 | +36.8% (+35.0%) | -82.3% (-81.7%) | 65 | +11.8% (+11.7%) |
| b | +50 | 38% | 64 | +14.2% (+34.3%) | -60.8% (-81.7%) | 90 | +5.0% (+11.6%) |

The judge: Primary (exposure 1.25 while QQQ's 21-session ABNR > its trailing 75th percentile): skill +46.5 (median percentile 73), breadth 50% (TLT 94, GLD 92, TQQQ 82, QQQ 80), harm breadth 0, consistency 75%, robust min +46.5 (variant a +50, variant b +49.5). TQQQ and QQQ beat the null in both halves (60/84, 64/83). Half the breadth is TLT and GLD; on the six equity assets alone the median percentile is 64 (about +28) with RSP at 41, which still clears the moderate gate. Variant b, a long-or-cash reading (exposure 0.41), beats the null in both halves on every equity asset (SPY 93, RSP 90, AAPL 82, TQQQ 64). Its reasons: no move: robust across all three pre-registered forms (+46.5 to +50), 75% consistency, no harm breadth, and equities alone still clear the moderate gate; the non-equity breadth, the short window and the lot form's worse corrections are recorded, but none is a validity failure.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: lot x1.25: ABNR(21) > 75th pct | TQQQ | 463 | 48.24% | 29.98% | 1.609 | -12.26% | 26.19% | +0.01 | +0.09 | -0.004 | 0.60 of 20 |
| a: lot x1.25: ABNR(10) > 75th pct | TQQQ | 399 | 48.07% | 30.33% | 1.585 | -12.26% | 25.88% | -0.16 | +0.43 | -0.028 | - |
| b: re-entry only while ABNR(21) > median | TQQQ | 976 | 39.44% | 22.54% | 1.750 | -4.08% | 20.40% | -8.79 | -7.36 | +0.137 | 0.55 of 20 |
| p: lot x1.25: ABNR(21) > 75th pct | RSP | 463 | 5.50% | 21.09% | 0.261 | -10.26% | 2.41% | -0.02 | +0.07 | -0.002 | 0.05 of 20 |
| a: lot x1.25: ABNR(10) > 75th pct | RSP | 399 | 5.52% | 21.03% | 0.262 | -10.23% | 2.45% | -0.01 | +0.00 | -0.000 | - |
| b: re-entry only while ABNR(21) > median | RSP | 1149 | 2.37% | 29.31% | 0.081 | -5.28% | 1.49% | -3.16 | +8.28 | -0.182 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**moderate**, skill score +46. Primary (exposure 1.25 while QQQ's 21-session ABNR > its trailing 75th percentile): skill +46.5 (median percentile 73), breadth 50% (TLT 94, GLD 92, TQQQ 82, QQQ 80), harm breadth 0, consistency 75%, robust min +46.5 (variant a +50, variant b +49.5). TQQQ and QQQ beat the null in both halves (60/84, 64/83). Half the breadth is TLT and GLD; on the six equity assets alone the median percentile is 64 (about +28) with RSP at 41, which still clears the moderate gate. Variant b, a long-or-cash reading (exposure 0.41), beats the null in both halves on every equity asset (SPY 93, RSP 90, AAPL 82, TQQQ 64). Median vs buy-and-hold: CAGR +0.7pp, MaxDD -0.1pp; the gain is the extra 5% of average exposure, not a drawdown cut. Corrections are worse: 16 of 104 improved, median -0.3%; a form that never goes below 1.0 cannot help in one. TQQQ: CAGR 36.0% vs 34.3%, MaxDD -81.7% both, 1 of 13 corrections improved. RSP: 41st percentile, CAGR 11.4% vs 11.6%.

## Failure modes

1. **Thin index signal.** an index ETF has little of the noise-trader pressure the paper's stocks have.

## Related and equivalent algorithms

* RK154 (overnight anomaly): the level of overnight returns; distinct (frequency of reversals here).
* RK149 (gap fade) and RK79 (gap continuation): single-day gap rules; distinct.

## Open questions

* Does ABNR computed on the Nasdaq-100's members carry more than QQQ's own?

## References

Each item says what was checked.

* Akbas, F., Boehmer, E., Jiang, C., Koch, P. D. (2022). "Overnight returns, daytime reversals, and future stock returns." *JFE* 145(3), 850-875. https://doi.org/10.1016/j.jfineco.2021.09.019. Bibliographic record (Crossref); findings secondary.
* Glasserman, P., Krstovski, K., Laliberte, P., Mamaysky, H. (2025). "Does Overnight News Explain Overnight Returns?" arXiv:2507.04481. Secondary.
