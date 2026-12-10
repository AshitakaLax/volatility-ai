---
name: harq-realized-volatility-regime
title: "HARQ Realized-Volatility Regime"
description: >-
  Replaces NATR(14) in the book's regime with the square root of a HARQ forecast of
  next-day realized variance, from the fund's own 5-minute bars. Reach for it to cut
  regime flips caused by one noisy day: HARQ down-weights yesterday's variance when its
  measurement error (quarticity) is high. Needs minute bars; it forecasts volatility, not
  direction. Measured: far worse than NATR as the regime's measure.
kind: algorithm
id: D16
family: Regime / realized-volatility forecasting
roles: [regime_filter, forecaster]
inputs: [ohlcv_intraday, realized_volatility]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: rejected
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:har_forecast, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [N5, V17, D2, D20, D35]
evidence: strong
influence_tier: harmful
influence_score: -35.5
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# HARQ Realized-Volatility Regime

**Ledger ID D16** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Replaces NATR(14) in the book's regime with the square root of a HARQ forecast of next-day realized variance, from the fund's own 5-minute bars. Reach for it to cut regime flips caused by one noisy day: HARQ down-weights yesterday's variance when its measurement error (quarticity) is high. Needs minute bars; it forecasts volatility, not direction. Measured here, NATR wins by a wide margin: with HARQ as the regime's measure the TQQQ book lost 29.7 points of CAGR and its drawdown rose 8 points; plain HAR lost 23.4, so the quarticity term is not the problem. 5-minute variance omits the overnight gaps NATR's true range sees, and a one-day forecast flips far more often (233 flips against 67). The screen: harmful (skill -36). Rejected.

## The rule

### As published

Bollerslev, Patton & Quaedvlieg (2016):

```text
RV_t = sum of squared 5-minute returns;  RQ_t = (N/3) sum r^4
E[RV_t+1] = b0 + (b1 + b1Q sqrt(RQ_t)) RV_t + b2 RV_week + b3 RV_month
```

Here: OLS on an expanding window (at least 250 sessions), refit every 21 sessions,
forecasts clipped to the fitted range; the regime is calm on t+1 when sqrt(forecast)
at t is below the median of its last 100 values, with the book's bear filter and
5-session hold. The incumbent's flag stands in until the forecast has warmed up.

### Variants

| Variant | What changes | Source |
|---|---|---|
| HAR (control) | no quarticity term: does the Q term matter? | Corsi (2009) |
| Quarticity flip veto | a calm book stays calm on a day in the top decile of sqrt(RQ)/RV | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| The fund's own 5-minute returns | `ohlcv_intraday` | RV, RQ | one session's bars, known at its close | present (warehouse, from 2016) | - |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A regime: it decides when the book is calm (grid buying, lots held) or turbulent
(lots liquidated by the regime exit, reversal lots only). A smoother measure flips
less, and every flip costs (lesson L7); a slower one exits later in a crash. The
5-minute measure omits the overnight gap, which NATR's true range includes.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Regime measure | `regime_by_date` from `build_regime(har_forecast(...))` | allowed | measured (engine) |
| Flip veto | `build_regime(..., keep_calm=...)` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | inconclusive | measured (screen, primary form; null percentile TQQQ 50) | in scope |
| `index_etfs` | no | measured (screen, primary form; null percentile QQQ 40, SPY 25, IWM 3, RSP 5) | in scope |
| `bond_etfs` | yes | measured (screen, primary form; null percentile TLT 80) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 10) | in scope |
| `individual_stocks` | yes | measured (screen, primary form; null percentile AAPL 79) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Bollerslev, Patton & Quaedvlieg (2016)**, *Journal of Econometrics* 192(1): HARQ improves out-of-sample volatility forecasts over HAR on the S&P 500 and Dow members. [checked: secondary] (Crossref has no abstract)

### Against, and what it means here

* *For this project:* a better variance forecast is not a better regime; the regime's job is to be out of the market in a bear, which the bear filter and NATR's overnight range already serve.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: HARQ in place of NATR(14): TQQQ CAGR -29.7 points, max drawdown +8.0, 233 regime flips against NATR's 67; plain HAR -23.4 points; the quarticity flip veto -1.7. RSP: HARQ +0.1 points of CAGR but +4.0 of drawdown. Screen: harmful, skill -36.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/harq-realized-volatility-regime/](evals/harq-realized-volatility-regime/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **harmful** (suggested harmful), skill score -36 on the primary form; breadth 12%, harm breadth 38%, consistency across halves 31%, robust minimum skill -36; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | -36 | 12% | 50 | +11.3% (+31.0%) | -75.2% (-81.7%) | 5 | -1.6% (+11.5%) |
| a | +12 | 25% | 74 | +21.3% (+31.0%) | -75.3% (-81.7%) | 40 | +2.3% (+11.5%) |

The judge: Primary (long while sqrt(HARQ forecast) < its 100-session median; exposure 0.51): skill -35.5 (median percentile 32), harm breadth 37.5% (IWM 3, RSP 5, GLD 10), consistency 31%; equity second halves 3-48. The plain HAR control scores +12, all of it in the first half (93-100 on equities, then 4-21, AAPL 47): the quarticity term makes it worse, and neither reading holds across halves. Its reasons: no move: harmful on the primary, with RSP at the 5th percentile; the HAR control's first-half skill does not carry into the second half, so nothing supports an upward case.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: regime on sqrt(HARQ forecast) | TQQQ | 1155 | 18.54% | 37.90% | 0.489 | -14.59% | 2.24% | -29.69 | +8.01 | -1.124 | - |
| a: regime on sqrt(HAR forecast) | TQQQ | 1161 | 24.88% | 37.95% | 0.656 | -23.86% | 3.84% | -23.35 | +8.06 | -0.958 | - |
| b: flip veto on high-quarticity days | TQQQ | 1197 | 46.51% | 30.72% | 1.514 | -12.83% | 26.92% | -1.72 | +0.83 | -0.100 | - |
| p: regime on sqrt(HARQ forecast) | RSP | 1286 | 5.59% | 25.05% | 0.223 | -12.13% | 4.28% | +0.07 | +4.02 | -0.040 | - |
| a: regime on sqrt(HAR forecast) | RSP | 1335 | 2.11% | 23.70% | 0.089 | -16.07% | -0.63% | -3.41 | +2.68 | -0.174 | - |
| b: flip veto on high-quarticity days | RSP | 1478 | 5.02% | 21.71% | 0.231 | -10.15% | 2.43% | -0.50 | +0.68 | -0.031 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**harmful**, skill score -36. Primary (long while sqrt(HARQ forecast) < its 100-session median; exposure 0.51): skill -35.5 (median percentile 32), harm breadth 37.5% (IWM 3, RSP 5, GLD 10), consistency 31%; equity second halves 3-48. The plain HAR control scores +12, all of it in the first half (93-100 on equities, then 4-21, AAPL 47): the quarticity term makes it worse, and neither reading holds across halves. Median vs buy-and-hold: CAGR -13.3pp, MaxDD +4.9pp; 81 of 104 corrections improved (+7.0%), which is the 0.51 exposure, not timing. TQQQ: CAGR 11.3% vs 31.0%, MaxDD -75.2% vs -81.7%, 50th percentile (72 then 27). RSP: 5th percentile, CAGR -1.6% vs 11.5%.

## Failure modes

1. **Overnight blind spot.** 5-minute RV misses the overnight gap that dominates TQQQ's worst days.
2. **More flips.** a one-day forecast reacts faster than NATR(14)'s 14-session smoothing.

## Related and equivalent algorithms

* N5 / V17 (NATR regime): the incumbent this replaces.
* D20 (bipower variation) and D35 (two-factor range): the other two challengers in this study.
* The concept page on multi-scale tail-risk hedging names HAR-RV as a lead.

## Open questions

* Would HARQ on a 22-session horizon (the regime's own pace) do better than one day?

## References

Each item says what was checked.

* Bollerslev, T., Patton, A. J., Quaedvlieg, R. (2016). "Exploiting the errors: A simple approach for improved volatility forecasting." *Journal of Econometrics* 192(1), 1-18. https://doi.org/10.1016/j.jeconom.2015.10.007. Bibliographic record (Crossref); findings secondary.
