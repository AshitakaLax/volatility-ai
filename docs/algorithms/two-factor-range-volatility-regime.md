---
name: two-factor-range-volatility-regime
title: "Two-Factor Range Volatility Regime"
description: >-
  Replaces NATR(14) in the regime with the persistent factor of a two-factor
  stochastic-volatility model fitted to the daily log range, so a one-day range spike (the
  transient factor) does not flip the regime. Reach for it to cut whipsaw regime flips
  using daily high and low prices only. A maximum-likelihood fit per refit; the published
  evidence is FX. Measured: far worse than NATR as the regime's measure.
kind: algorithm
id: D35
family: Regime / range-based stochastic volatility
roles: [regime_filter, sizer]
inputs: [ohlcv_daily, realized_volatility]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: rejected
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:two_factor_range_volatility, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D16, D20, N5, S3]
evidence: strong
influence_tier: negligible
influence_score: 26.0
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Two-Factor Range Volatility Regime

**Ledger ID D35** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Replaces NATR(14) in the regime with the persistent factor of a two-factor stochastic-volatility model fitted to the daily log range, so a one-day range spike (the transient factor) does not flip the regime. Reach for it to cut whipsaw regime flips using daily high and low prices only. A maximum-likelihood fit per refit; the published evidence is FX. Measured here, NATR wins: the persistent range factor as the regime's measure cost the TQQQ book 13.2 points of CAGR with 11.4 more drawdown and 19.1 points in 2022; the 252-session fit cost 22.7. A persistent factor is slow by design and leaves late in a crash. On RSP it added 0.9 points of CAGR with 1.9 more drawdown. The screen: negligible (skill +26). Rejected.

## The rule

### As published

Alizadeh, Brandt & Diebold (2002): the log range ln(ln(H/L)) is a nearly Gaussian,
noise-robust volatility proxy, and FX volatility has one highly persistent and one
quickly mean-reverting factor.

```text
y[t] = mu + v1[t] + v2[t] + e[t];  v_j[t+1] = rho_j v_j[t] + s_j u[t]
Kalman filter; parameters by maximum likelihood on sessions up to each refit
(expanding, at least 250, refit every 63); measure = mu + filtered v1
calm on t+1 when the measure is below the median of its last 100 values
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| 252-session fit | parameters from a rolling year | the candidate list |
| Transient spike lot boost | calm lots x1.25 when v2 is 2 sd above its trailing mean | the candidate list |
| Garman-Klass range | a different range estimator (not run) | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| The fund's own daily high and low | `ohlcv_daily` | the log range | known at the close | present (warehouse) | - |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A regime, as D16 and D20: a smoother measure than NATR flips less but reacts
later. The persistent factor is close to a long moving average of the range.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Regime measure | `regime_by_date` from `build_regime(two_factor_range_volatility(...))` | allowed | measured (engine) |
| Lot multiplier on transient spikes | `lot_mult_by_date` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | yes | measured (screen, primary form; null percentile TQQQ 74) | in scope |
| `index_etfs` | inconclusive | measured (screen, primary form; null percentile QQQ 54, SPY 67, IWM 68, RSP 59) | in scope |
| `bond_etfs` | inconclusive | measured (screen, primary form; null percentile TLT 54) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 11) | in scope |
| `individual_stocks` | yes | measured (screen, primary form; null percentile AAPL 90) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Alizadeh, Brandt & Diebold (2002)**, *JF* 57(3): range-based proxies are efficient, nearly Gaussian and robust to microstructure noise; exchange-rate volatility points strongly to two factors, one highly persistent and one quickly mean-reverting. [checked: abstract]

### Against, and what it means here

* *For this project:* a persistent factor is slow by design; the regime's value is in leaving early in a crash.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: persistent factor in place of NATR: TQQQ CAGR -13.2 points, drawdown +11.4, 2022 -19.1; 252-session fit -22.7; transient-spike lot boost no effect; RSP +0.9 points, drawdown +1.9. Screen: negligible, skill +26.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/two-factor-range-volatility-regime/](evals/two-factor-range-volatility-regime/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **negligible** (suggested marginal), skill score +26 on the primary form; breadth 12%, harm breadth 12%, consistency across halves 44%, robust minimum skill +8; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | +26 | 12% | 74 | +24.1% (+31.2%) | -72.3% (-81.7%) | 59 | +4.4% (+11.6%) |
| a | +8 | 50% | 27 | +27.0% (+28.5%) | -81.2% (-81.7%) | 0 | +10.3% (+10.9%) |
| b | +52 | 38% | 86 | +24.9% (+31.2%) | -59.0% (-81.7%) | 62 | +3.8% (+11.6%) |

The judge: Median null percentile 63 (skill +26), breadth 12.5% (AAPL 90.5), harm breadth 12.5% (GLD 11), uplift +0.051 Calmar. Consistency is 44% and the halves point opposite ways. In the first half the equity funds beat nearly every null placement (TQQQ 100, QQQ 100, SPY 98.5, IWM 98.5, AAPL 99, RSP 91; median 98.5); in the second they trail it (28.5, 21.5, 8.5, 16, 49, 2.5; median 18.75). The full-window skill is the 2017-22 episode. The 252-session fit (+51.5) has the same split, and the transient-spike lot form sits near the null (+7.5). Its reasons: moved down one step: consistency is 44% and the halves point opposite ways on every equity fund (first-half median 98.5, second-half median 18.75), so the +26 is one episode, not a property.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: regime on the persistent range factor | TQQQ | 1208 | 35.03% | 41.32% | 0.848 | -31.35% | 19.68% | -13.20 | +11.43 | -0.766 | - |
| a: lot x1.25 on a transient range spike | TQQQ | 88 | 48.22% | 29.89% | 1.613 | -12.26% | 26.16% | -0.01 | +0.00 | -0.000 | - |
| b: regime on the persistent factor, 252-session fit | TQQQ | 1174 | 25.51% | 43.95% | 0.580 | -12.02% | 12.85% | -22.72 | +14.06 | -1.033 | - |
| p: regime on the persistent range factor | RSP | 1375 | 6.45% | 22.87% | 0.282 | -13.22% | 3.73% | +0.93 | +1.85 | +0.019 | - |
| a: lot x1.25 on a transient range spike | RSP | 62 | 5.51% | 21.03% | 0.262 | -10.25% | 2.44% | -0.01 | +0.01 | -0.001 | - |
| b: regime on the persistent factor, 252-session fit | RSP | 1379 | 4.92% | 20.06% | 0.245 | -6.29% | 1.82% | -0.60 | -0.96 | -0.017 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**negligible**, skill score +26. Median null percentile 63 (skill +26), breadth 12.5% (AAPL 90.5), harm breadth 12.5% (GLD 11), uplift +0.051 Calmar. Consistency is 44% and the halves point opposite ways. In the first half the equity funds beat nearly every null placement (TQQQ 100, QQQ 100, SPY 98.5, IWM 98.5, AAPL 99, RSP 91; median 98.5); in the second they trail it (28.5, 21.5, 8.5, 16, 49, 2.5; median 18.75). The full-window skill is the 2017-22 episode. The 252-session fit (+51.5) has the same split, and the transient-spike lot form sits near the null (+7.5). TQQQ: CAGR 24.1% vs 31.2%, max drawdown -72.3% vs -81.7%, Calmar 0.33 vs 0.38 (null 0.21), all 13 corrections improved (mean excess +29.8%). RSP: CAGR 4.4% vs 11.6%, drawdown -26.4% vs -39.0%, Calmar 0.17 vs 0.30. Median dCAGR -7.1pp, dMaxDD +8.2pp, 87 of 104 corrections improved (median +9.3%). The correction record is mostly what being out half the time, in the high-volatility half, does by itself.

## Failure modes

1. **Late exit.** the persistent factor lags a crash's first days.

## Related and equivalent algorithms

* S3 (volest, Sinclair's range estimators): the range estimators in the repository.
* D16 (HARQ) and D20 (bipower variation): the other measure replacements.

## Open questions

* Does a smaller median lookback make the persistent factor competitive?

## References

Each item says what was checked.

* Alizadeh, S., Brandt, M. W., Diebold, F. X. (2002). "Range-Based Estimation of Stochastic Volatility Models." *JF* 57(3), 1047-1091. https://doi.org/10.1111/1540-6261.00454. Abstract (Crossref).
