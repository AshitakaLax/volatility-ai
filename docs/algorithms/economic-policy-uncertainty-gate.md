---
name: economic-policy-uncertainty-gate
title: "Economic Policy Uncertainty Gate"
description: >-
  Pauses the grid's buying while the 5-session EMA of the daily US Economic Policy
  Uncertainty index is above the 90th percentile of its last year. Reach for it as a
  news-based gate for fiscal, regulatory and monetary-policy shocks. Daily newspaper
  counts are noisy; spikes also come at the bottom of policy rescues. Measured: lifted
  TQQQ's Calmar, beating 19 of 20 nulls.
kind: algorithm
id: D39
family: Macro / news-based policy uncertainty
roles: [entry_gate, exit_rule]
inputs: [macro_releases]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: worth_testing
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:ema_above_quantile, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D29, RK293]
evidence: published
influence_tier: moderate
influence_score: 31.5
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Economic Policy Uncertainty Gate

**Ledger ID D39** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Pauses the grid's buying while the 5-session EMA of the daily US Economic Policy Uncertainty index is above the 90th percentile of its last year. Reach for it as a news-based gate for fiscal, regulatory and monetary-policy shocks. Daily newspaper counts are noisy; spikes also come at the bottom of policy rescues. Measured here, it is the strongest single result of the study: pausing the calm grid while policy uncertainty spikes added 0.9 points of CAGR to the TQQQ book and cut its drawdown from 29.9% to 25.8% (Calmar +0.29), ahead of 19 of 20 time-shifted copies of the same pause; it gained in both 2017-2021 (+1.8 points) and 2022 on (+0.2). The gain is one episode, the 2022 bear (that year +5.3 points), it pauses only 57 calm sessions in ten years, and RSP's book did not move. The screen: moderate (skill +32). Worth a pre-registered study, most naturally as a vote in the risk governor.

## The rule

### As published

Baker, Bloom & Davis (2016) count newspaper articles on economy, policy and
uncertainty. The gate:

```text
pause new buys on t+1 while EMA_5(EPU)[t] > 90th percentile of EPU[t-252 .. t-1]
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| 85th percentile | a looser threshold | the candidate list |
| Tighten instead | calm lots sell at 80% of target on the flag | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily US EPU (FRED USEPUINDXD) | `macro_releases` | the signal | stamped at publication (research/ml/sources.py) | present (`fred_USEPUINDXD.csv`) | - |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A gate: pauses buying through policy-news spikes (238 sessions in ten years).
March 2020 is the case that tests it: EPU peaked as the rebound began.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Buy gate | `caution_by_date` | allowed | measured (engine) |
| Profit-target tightening | `tighten_by_date` | allowed (profit-only) | measured (engine) |
| Vote in the risk governor | a new `Signal` | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | yes | measured (screen, primary form; null percentile TQQQ 76) | in scope |
| `index_etfs` | yes | measured (screen, primary form; null percentile QQQ 56, SPY 82, IWM 96, RSP 100) | in scope |
| `bond_etfs` | no | measured (screen, primary form; null percentile TLT 8) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 12) | in scope |
| `individual_stocks` | inconclusive | measured (screen, primary form; null percentile AAPL 46) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Baker, Bloom & Davis (2016)**, *QJE* 131(4) (NBER w21633): policy uncertainty raises stock-price volatility and foreshadows declines in investment and employment. [checked: secondary]

### Against, and what it means here

* *For this project:* the published link is to volatility and activity, not to next-month returns; a pause then mostly avoids volatile sessions the grid harvests.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: pause while EPU's 5-session EMA is above its 90th percentile: TQQQ CAGR +0.86 points, drawdown -4.08 (29.9% to 25.8%), Calmar +0.288, 2022 +5.3 points, null rank 0.95 (19 of 20); at the 85th percentile +0.354 Calmar (post-hoc null 0.90); tightening instead of pausing: no effect. RSP: every form within 0.35 points. Screen: moderate, skill +32.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/economic-policy-uncertainty-gate/](evals/economic-policy-uncertainty-gate/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **moderate** (suggested moderate), skill score +32 on the primary form; breadth 38%, harm breadth 25%, consistency across halves 69%, robust minimum skill +8; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | +32 | 38% | 76 | +38.2% (+35.5%) | -83.9% (-81.7%) | 100 | +11.3% (+10.3%) |
| a | +8 | 38% | 54 | +30.9% (+35.5%) | -79.8% (-81.7%) | 94 | +9.5% (+10.3%) |

The judge: Skill +32 (median 66th percentile), breadth 38%, harm breadth 25%, consistency 69%, uplift +0.012 Calmar. The information is in broad and small-cap equity: RSP at the 99.5th percentile (halves 99.5/98.5), IWM 96.5th (96/91), SPY 82.5th (74.5/97.5), the same three funds at the 88th-97th percentile on the 85th-percentile variant. QQQ (55.5th) and AAPL (45.5th) sit at the null; TLT (8th) and GLD (12.5th) below it. Robustness is weak: the variant scores +8.5 because TQQQ, the asset that carries the median, falls from the 76th to the 54th percentile. With exposure at 0.93 the total effect is small: median dCAGR -0.4pp, dMaxDD -1.2pp (deeper). Its reasons: held at moderate: the primary form clears the moderate gates (skill +32 >= 25, breadth 38% >= 30%), and no validity concern was found in causality (8 assets x 2 sets, 120 cuts each), the adapter, pre-registration, execution or data; not moved down for the variant's collapse to +8.5: it is a warning, but the variant keeps the same three funds above the 88th percentile, so the information on broad equity is real and only the median is fragile.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: pause: EPU EMA(5) > 90th pct | TQQQ | 238 | 49.09% | 25.81% | 1.902 | -6.92% | 26.37% | +0.86 | -4.08 | +0.288 | 0.95 of 20 |
| a: pause: EPU EMA(5) > 85th pct | TQQQ | 363 | 47.90% | 24.35% | 1.967 | -4.82% | 27.36% | -0.33 | -5.54 | +0.354 | 0.90 of 20 |
| b: tighten 20%: EPU EMA(5) > 90th pct | TQQQ | 238 | 48.25% | 29.86% | 1.616 | -12.25% | 25.98% | +0.02 | -0.03 | +0.002 | - |
| p: pause: EPU EMA(5) > 90th pct | RSP | 238 | 5.49% | 21.02% | 0.261 | -10.24% | 2.35% | -0.03 | -0.00 | -0.001 | 0.80 of 20 |
| a: pause: EPU EMA(5) > 85th pct | RSP | 363 | 5.18% | 21.23% | 0.244 | -10.23% | 2.00% | -0.34 | +0.21 | -0.018 | - |
| b: tighten 20%: EPU EMA(5) > 90th pct | RSP | 238 | 5.48% | 21.03% | 0.261 | -10.23% | 2.39% | -0.04 | +0.00 | -0.002 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). EPU pauses on 238 sessions, 57 of them calm (the only ones the lever can act on).

## Influence ranking

**moderate**, skill score +32. Skill +32 (median 66th percentile), breadth 38%, harm breadth 25%, consistency 69%, uplift +0.012 Calmar. The information is in broad and small-cap equity: RSP at the 99.5th percentile (halves 99.5/98.5), IWM 96.5th (96/91), SPY 82.5th (74.5/97.5), the same three funds at the 88th-97th percentile on the 85th-percentile variant. QQQ (55.5th) and AAPL (45.5th) sit at the null; TLT (8th) and GLD (12.5th) below it. Robustness is weak: the variant scores +8.5 because TQQQ, the asset that carries the median, falls from the 76th to the 54th percentile. With exposure at 0.93 the total effect is small: median dCAGR -0.4pp, dMaxDD -1.2pp (deeper). RSP, the owner's second fund: CAGR 11.3% vs 10.3%, max drawdown -45.2% vs -59.9%, both halves near the top of the null. TQQQ: CAGR 38.2% vs 35.5% but max drawdown -83.9% vs -81.7% (the 2022 bear was not avoided: -82.7% vs -80.2%); 6 of 15 corrections improved with mean excess +7.8pp, most of it from the 2025 tariff selloff (+58pp), February-March 2020 (+21pp), October-November 2026 (+18pp) and 2015-16 (+16pp). On the 85th-percentile variant TQQQ loses 4.6pp of CAGR. Corrections overall: 39 of 135 improved, median mean excess +2.0%.

## Failure modes

1. **Rescue rallies.** EPU is highest when policy acts, as at the 2020 low.

## Related and equivalent algorithms

* D29 (geopolitical risk, GPR): the war and terrorism counterpart; data not here.
* RK293 (news sentiment): text sentiment rather than an uncertainty count.

## Open questions

* Does EPU add anything as a vote in the risk governor?

## References

Each item says what was checked.

* Baker, S. R., Bloom, N., Davis, S. J. (2016). "Measuring Economic Policy Uncertainty." *QJE* 131(4), 1593-1636 (NBER w21633, https://doi.org/10.3386/w21633). Secondary.
