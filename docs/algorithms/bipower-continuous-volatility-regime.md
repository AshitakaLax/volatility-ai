---
name: bipower-continuous-volatility-regime
title: "Bipower Continuous-Volatility Regime"
description: >-
  Replaces NATR(14) in the regime with the 10-session mean of the square root of bipower
  variation, the continuous (jump-free) part of 5-minute variance. Reach for it so
  isolated news jumps, which mean-revert, do not trigger regime exits. Needs minute bars;
  jumps that start a crash are filtered too. Measured: far worse than NATR; removing jumps
  is not the issue.
kind: algorithm
id: D20
family: Regime / jump-robust realized volatility
roles: [regime_filter]
inputs: [ohlcv_intraday, realized_volatility]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: rejected
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:intraday_measures, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D2, D16, D35, N5]
evidence: strong
influence_tier: negligible
influence_score: -21.5
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Bipower Continuous-Volatility Regime

**Ledger ID D20** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Replaces NATR(14) in the regime with the 10-session mean of the square root of bipower variation, the continuous (jump-free) part of 5-minute variance. Reach for it so isolated news jumps, which mean-revert, do not trigger regime exits. Needs minute bars; jumps that start a crash are filtered too. Measured here, NATR wins: the bipower regime cost the TQQQ book 17.2 points of CAGR with 7.4 more drawdown and lost 19.7 points more in 2022; total 5-minute variance did the same (-16.9), so it is the intraday-only measure, not the jumps, that fails. The jump flip veto never acted (jump-dominated days are 0.5% of sessions). The screen: negligible (skill -22). Rejected.

## The rule

### As published

Andersen, Bollerslev & Diebold (2007): almost all volatility persistence is in the
continuous component; jumps are much less persistent.

```text
BV_t = (pi/2) N/(N-1) sum |r_i| |r_i-1|;  JV_t = max(RV_t - BV_t, 0)
measure[t] = mean of sqrt(BV) over 10 sessions; calm on t+1 if below its 100-session median
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Jump flip veto | stay calm on a day whose JV/RV > 0.4 | the candidate list |
| Total RV (control) | the same with sqrt(RV): is removing jumps what matters? | this study |
| Threshold bipower | Corsi, Pirino & Renò (2010) finite-sample correction (not run) | Corsi et al. |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| The fund's own 5-minute returns | `ohlcv_intraday` | BV, RV, JV | one session's bars | present (warehouse, from 2016) | - |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A regime, as D16. Jump-dominated days are rare on QQQ (JV/RV > 0.4 on 0.5% of
sessions), so the flip veto almost never acts; the measure replacement matters through
its smoothing and its omission of overnight gaps.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Regime measure | `regime_by_date` from `build_regime` | allowed | measured (engine) |
| Flip veto | `keep_calm` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | inconclusive | measured (screen, primary form; null percentile TQQQ 62) | in scope |
| `index_etfs` | no | measured (screen, primary form; null percentile QQQ 40, SPY 40, IWM 29, RSP 24) | in scope |
| `bond_etfs` | no | measured (screen, primary form; null percentile TLT 39) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 4) | in scope |
| `individual_stocks` | yes | measured (screen, primary form; null percentile AAPL 84) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Andersen, Bollerslev & Diebold (2007)**, *REStat* 89(4): separating jumps from continuous variation improves volatility forecasts across FX, the S&P 500 and Treasuries. [checked: secondary]
* **Corsi, Pirino & Renò (2010)**, *Journal of Econometrics*: threshold bipower variation reduces bipower's small-sample bias; jumps still raise later volatility. [checked: secondary]

### Against, and what it means here

* *For this project:* Corsi et al.'s finding that jumps raise later volatility argues against ignoring them in an exit rule.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: mean sqrt(bipower) in place of NATR: TQQQ CAGR -17.2 points, drawdown +7.4, 2022 -19.7 points; the total-RV control -16.9; the JV/RV > 0.4 flip veto never acted. RSP: -0.8 points (Calmar -0.04). Screen: negligible, skill -22.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/bipower-continuous-volatility-regime/](evals/bipower-continuous-volatility-regime/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **negligible** (suggested negligible), skill score -22 on the primary form; breadth 12%, harm breadth 12%, consistency across halves 56%, robust minimum skill -22; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | -22 | 12% | 62 | +22.0% (+36.6%) | -75.1% (-81.7%) | 24 | +2.4% (+11.8%) |
| b | -8 | 12% | 60 | +21.8% (+36.6%) | -72.3% (-81.7%) | 39 | +3.6% (+11.8%) |

The judge: Primary (long while the 10-session mean of sqrt(bipower variation) < its 100-session median; exposure 0.52): skill -21.5 (median percentile 39), breadth 12.5% (AAPL 84), harm breadth 12.5% (GLD 4). The total-RV control scores -7.5: removing jumps adds nothing. Both are first-half effects (equities 60-96 in 2016-2021, then 4-58). Its reasons: no move: near-null skill, a control that does no worse, and what effect there is sits in the first half.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: regime on 10-day mean sqrt(BV) | TQQQ | 1152 | 31.06% | 37.30% | 0.833 | -32.00% | 11.40% | -17.17 | +7.41 | -0.781 | - |
| a: flip veto on jump-dominated days (JV/RV > 0.4) | TQQQ | 1192 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | - |
| b: regime on 10-day mean sqrt(RV) (control) | TQQQ | 1161 | 31.31% | 37.30% | 0.839 | -32.36% | 13.32% | -16.92 | +7.40 | -0.774 | - |
| p: regime on 10-day mean sqrt(BV) | RSP | 1408 | 4.70% | 20.76% | 0.226 | -11.52% | 0.06% | -0.82 | -0.26 | -0.036 | - |
| a: flip veto on jump-dominated days (JV/RV > 0.4) | RSP | 1465 | 5.47% | 21.02% | 0.260 | -10.21% | 2.46% | -0.05 | +0.00 | -0.002 | - |
| b: regime on 10-day mean sqrt(RV) (control) | RSP | 1408 | 4.69% | 19.54% | 0.240 | -10.83% | 0.77% | -0.83 | -1.48 | -0.023 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**negligible**, skill score -22. Primary (long while the 10-session mean of sqrt(bipower variation) < its 100-session median; exposure 0.52): skill -21.5 (median percentile 39), breadth 12.5% (AAPL 84), harm breadth 12.5% (GLD 4). The total-RV control scores -7.5: removing jumps adds nothing. Both are first-half effects (equities 60-96 in 2016-2021, then 4-58). Median vs buy-and-hold: CAGR -9.3pp, MaxDD +6.7pp; 82 of 104 corrections improved (+8.9%), which is the exposure. TQQQ: CAGR 22.0% vs 36.6%, MaxDD -75.1% vs -81.7%, 62nd percentile (90 then 58). RSP: 24th, CAGR 2.4% vs 11.8%.

## Failure modes

1. **Crash jumps filtered.** a gap-down that starts a bear is a jump; the continuous measure reacts later.

## Related and equivalent algorithms

* D2 (semivariance and signed jumps): the same input, the asymmetry of variance.
* D16 (HARQ) and D35 (SV2F): the other measure replacements.

## Open questions

* Does threshold bipower variation change the result?

## References

Each item says what was checked.

* Andersen, T. G., Bollerslev, T., Diebold, F. X. (2007). "Roughing It Up: Including Jump Components in the Measurement, Modeling, and Forecasting of Return Volatility." *REStat* 89(4), 701-720. Secondary.
* Corsi, F., Pirino, D., Renò, R. (2010). "Threshold bipower variation and the impact of jumps on volatility forecasting." *Journal of Econometrics*. Secondary.
