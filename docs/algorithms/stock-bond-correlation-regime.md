---
name: stock-bond-correlation-regime
title: "Stock-Bond Correlation Regime"
description: >-
  Widens the buy step by 1.25x while QQQ and TLT returns are positively correlated (above
  0.25 over 63 sessions) and QQQ is 5% below its 63-session high: the inflation bear where
  bonds do not hedge. Reach for it for 2022-style rate-driven drawdowns, which
  flight-to-safety rules miss. Positive correlation also holds in disinflation rallies;
  the drawdown condition is what keeps it from pausing them. Measured: no effect; the calm
  grid is rarely running then.
kind: algorithm
id: D41
family: Cross-asset / stock-bond comovement
roles: [entry_level, regime_filter]
inputs: [ohlcv_daily, multi_asset_closes]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, bond_etfs]
project_fit: reference_only
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:stock_bond_correlation, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D34, D45, D42]
evidence: published
influence_tier: harmful
influence_score: -59.5
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Stock-Bond Correlation Regime

**Ledger ID D41** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Widens the buy step by 1.25x while QQQ and TLT returns are positively correlated (above 0.25 over 63 sessions) and QQQ is 5% below its 63-session high: the inflation bear where bonds do not hedge. Reach for it for 2022-style rate-driven drawdowns, which flight-to-safety rules miss. Positive correlation also holds in disinflation rallies; the drawdown condition is what keeps it from pausing them. Measured here, it does nothing: positive stock-bond correlation in a QQQ drawdown came on 80 sessions; on TQQQ every one of them fell in a turbulent stretch, when the calm grid is off, and on RSP the 54 calm ones still changed nothing measurable. The correlation re-entry filter cost RSP 1.0 point. The screen rated the information harmful (skill -60). Reference only: the inflation bear it targets is the regime's job.

## The rule

### As published

Baele, Bekaert & Inghelbrecht (2010) and Campbell, Sunderam & Viceira (2017):
stock-bond comovement switches with inflation and growth shocks. The rule:

```text
rho[t] = corr(QQQ returns, TLT returns) over 63 sessions
on t+1: step x1.25 while rho[t] > 0.25 and QQQ < 0.95 x its 63-session high
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| 21-session correlation | a faster window | the candidate list |
| Re-entry filter | re-enter only while rho < 0 or TLT is up over 21 sessions | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| QQQ daily closes and volume | `ohlcv_daily` | the signal | known at the close; acted on next session | present (`data/external/yahoo_QQQ.csv`) | - |
| TLT daily closes | `multi_asset_closes` | the bond leg | known at the close | present | - |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A spacing lever in drawdowns with positive stock-bond correlation (80 sessions in
ten years at 63 sessions): fewer, deeper buys in exactly 2022's conditions. In this
book NATR is usually turbulent by then, so the calm grid it acts on is rarely running.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Spacing widener | `step_mult_by_date` | allowed | measured (engine) |
| Re-entry filter | `reentry_ok` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | no | measured (screen, primary form; null percentile TQQQ 9) | in scope |
| `index_etfs` | no | measured (screen, primary form; null percentile QQQ 12, SPY 10, IWM 50, RSP 29) | in scope |
| `bond_etfs` | no | measured (screen, primary form; null percentile TLT 38) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 8) | in scope |
| `individual_stocks` | inconclusive | measured (screen, primary form; null percentile AAPL 56) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Baele, Bekaert & Inghelbrecht (2010)**, *RFS* 23(6): a dynamic factor model of stock and bond return comovements; the candidate list cites it for inflation- and growth-driven regime shifts. [checked: cited only] (no abstract on Crossref; the paper was not read)
* **Campbell, Sunderam & Viceira (2017)**, *Critical Finance Review* 6(2): bonds' equity beta moves with inflation risk. [checked: cited only]

### Against, and what it means here

* *For this project:* the regime already exits in high-volatility drawdowns; a calm-grid lever has little calm grid to act on in 2022.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: step x1.25 on the 63-session rule: TQQQ and RSP within 0.01 points; 21-session the same; re-entry only while the correlation is negative or TLT rising: TQQQ unchanged, RSP -1.0 point. Screen: harmful, skill -60.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/stock-bond-correlation-regime/](evals/stock-bond-correlation-regime/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **harmful** (suggested harmful), skill score -60 on the primary form; breadth 0%, harm breadth 50%, consistency across halves 31%, robust minimum skill -60; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | -60 | 0% | 9 | +33.6% (+38.5%) | -80.6% (-81.7%) | 29 | +10.2% (+10.8%) |
| a | -1 | 12% | 82 | +33.2% (+37.5%) | -69.9% (-81.7%) | 54 | +10.4% (+10.8%) |
| b | -6 | 12% | 90 | +34.6% (+38.5%) | -69.9% (-81.7%) | 44 | +8.6% (+10.8%) |

The judge: Skill -60 (median 20th percentile), breadth 0%, harm breadth 50% (TQQQ 9th, QQQ 11.5th, SPY 10.5th, GLD 8th), uplift -0.007 Calmar, consistency 31%. The harm lives in the second half: first-half percentiles are 71-85 on the five equity funds, second-half 2.5-23.5. It does not survive the variants: the 21-session correlation scores -1 and the re-entry form -5.5, both near the null. At 0.98-0.99 exposure the total effect is a return cost with no drawdown change: median dCAGR -0.7pp, dMaxDD 0. Its reasons: held at harmful: both harmful gates are met (skill -60 <= -25, harm breadth 50%); not moved up although the harm sits in one half and one form: the activity concern (about 2 changes a year) is a validity concern, and the tier may not move up past one.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: step x1.25: rho(63) > 0.25 and QQQ 5% off its 63-day high | TQQQ | 80 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | 0.25 of 20 |
| a: step x1.25: rho(21) > 0.25 and QQQ 5% off its 63-day high | TQQQ | 136 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | -0.00 | +0.00 | -0.000 | - |
| b: re-entry only while rho(63) < 0 or TLT rising | TQQQ | 1144 | 48.21% | 29.89% | 1.613 | -12.26% | 26.09% | -0.02 | -0.01 | -0.000 | - |
| p: step x1.25: rho(63) > 0.25 and QQQ 5% off its 63-day high | RSP | 80 | 5.54% | 21.02% | 0.263 | -10.25% | 2.47% | +0.01 | +0.00 | +0.001 | 0.55 of 20 |
| a: step x1.25: rho(21) > 0.25 and QQQ 5% off its 63-day high | RSP | 136 | 5.54% | 21.02% | 0.263 | -10.25% | 2.47% | +0.01 | +0.00 | +0.001 | - |
| b: re-entry only while rho(63) < 0 or TLT rising | RSP | 1412 | 4.54% | 21.02% | 0.216 | -10.25% | 1.41% | -0.98 | +0.00 | -0.047 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**harmful**, skill score -60. Skill -60 (median 20th percentile), breadth 0%, harm breadth 50% (TQQQ 9th, QQQ 11.5th, SPY 10.5th, GLD 8th), uplift -0.007 Calmar, consistency 31%. The harm lives in the second half: first-half percentiles are 71-85 on the five equity funds, second-half 2.5-23.5. It does not survive the variants: the 21-session correlation scores -1 and the re-entry form -5.5, both near the null. At 0.98-0.99 exposure the total effect is a return cost with no drawdown change: median dCAGR -0.7pp, dMaxDD 0. TQQQ: CAGR 33.6% vs 38.5% (-4.9pp) for a max drawdown of -80.6% vs -81.7%; 2 of 15 corrections improved, and the 2022 bear was untouched (-80.2% both), so the cash sessions fell on rebounds rather than declines. RSP: 29th percentile, CAGR 10.2% vs 10.8%, max drawdown unchanged at -59.9%. Corrections overall: 12 of 120 improved, median mean excess -0.12%.

## Failure modes

1. **Nothing to act on.** the condition coincides with turbulent regimes when the calm grid is off.

## Related and equivalent algorithms

* D34 (flight to safety): the negative-correlation panic case.
* D45 (bond variance premium): rate-volatility risk.

## Open questions

* As a re-entry block in 2022's bear rallies, is the correlation condition earlier than the bear filter?

## References

Each item says what was checked.

* Baele, L., Bekaert, G., Inghelbrecht, K. (2010). "The Determinants of Stock and Bond Return Comovements." *RFS* 23(6), 2374-2428. Secondary.
* Campbell, J. Y., Sunderam, A., Viceira, L. M. (2017). "Inflation Bets or Deflation Hedges? The Changing Risks of Nominal Bonds." *Critical Finance Review* 6(2), 263-301. Cited only.
