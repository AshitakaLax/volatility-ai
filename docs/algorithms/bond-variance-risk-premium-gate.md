---
name: bond-variance-risk-premium-gate
title: "Bond Variance Risk Premium Gate"
description: >-
  Widens the buy step by 1.25x while a bond variance-risk-premium proxy (MOVE turned into
  a long-bond price volatility, squared, minus TLT's realized variance) is above its 85th
  percentile. Reach for it for rate-shock risk to long-duration growth stocks, orthogonal
  to the VIX. The published premium needs Treasury futures options; MOVE and TLT are a
  proxy. Measured: strongest screen of the 24; its engine step barely acts.
kind: algorithm
id: D45
family: Rates / bond variance risk premium
roles: [entry_level, regime_filter]
inputs: [vix_family, multi_asset_closes]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: worth_testing
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:bond_variance_premium, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D41, D18]
evidence: published
influence_tier: decisive
influence_score: 93.5
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Bond Variance Risk Premium Gate

**Ledger ID D45** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Widens the buy step by 1.25x while a bond variance-risk-premium proxy (MOVE turned into a long-bond price volatility, squared, minus TLT's realized variance) is above its 85th percentile. Reach for it for rate-shock risk to long-duration growth stocks, orthogonal to the VIX. The published premium needs Treasury futures options; MOVE and TLT are a proxy. Measured here, the strongest information of the 24 met the weakest lever. Read as information (cash while the bond VRP proxy is above its 85th percentile), the screen rated it decisive (skill +94), beating the exposure-matched null in both halves on RSP, QQQ, SPY, IWM and AAPL. On the book, the pre-registered form, a 1.25x wider calm-grid step, barely acted: TQQQ +0.46 points of CAGR, null rank 0.55, with 271 of its 539 flagged sessions calm. MOVE's own level as the same step added 0.9 points with 1.2 less drawdown (post-hoc null rank 1.00); the re-entry form cost 3.8. Worth a study with a stronger lever, a pause, which this study did not pre-register.

## The rule

### As published

Choi, Mueller & Vedolin (2017) build model-free bond variance risk premia from
Treasury futures options. The proxy here:

```text
implied = 17 x MOVE / 100        (TLT duration x yield volatility, in % a year)
BVRP[t] = implied^2 - (TLT's 21-session realized volatility, annualized %)^2
on t+1: step x1.25 while BVRP[t] > its trailing 85th percentile
```

The candidate list also required NATR to be turbulent; in this book the calm grid does
not run then, so that condition is dropped.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Re-entry filter | re-enter only while BVRP is below its 75th percentile | the candidate list |
| MOVE level | MOVE itself above its 85th percentile | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| ICE BofA MOVE index | `vix_family` | implied rate volatility | known at the close | present (`yahoo_MOVE.csv`) | - |
| TLT daily closes | `multi_asset_closes` | realized bond volatility | known at the close | present | - |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A spacing lever on rate-volatility stress (about 540 sessions). The risk
governor's `move_hi` (MOVE above its median) was measured as a vote and is not in its
core set.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Spacing widener | `step_mult_by_date` | allowed | measured (engine) |
| Re-entry filter | `reentry_ok` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | yes | measured (screen, primary form; null percentile TQQQ 90) | in scope |
| `index_etfs` | yes | measured (screen, primary form; null percentile QQQ 100, SPY 96, IWM 98, RSP 99) | in scope |
| `bond_etfs` | yes | measured (screen, primary form; null percentile TLT 78) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 32) | in scope |
| `individual_stocks` | yes | measured (screen, primary form; null percentile AAPL 99) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Choi, Mueller & Vedolin (2017)**, *Review of Finance* 21(3): model-free bond variance risk premia across maturities show time-varying compensation. [checked: cited only] (the candidate list's summary)

### Against, and what it means here

* *For this project:* the risk governor's `move_hi` signal did not earn a place among its core votes (docs/research/risk-governor.md).

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: step x1.25 while the bond VRP proxy is above its 85th percentile: TQQQ +0.46 points, drawdown 0.00, null rank 0.55 (271 of 539 flagged sessions calm); re-entry only below its 75th percentile: -3.77; step x1.25 while MOVE is above its 85th percentile: CAGR +0.94 (2022 on +1.3), drawdown -1.21, Calmar +0.101, post-hoc null rank 1.00. RSP: +0.01, -1.27, +0.05. Screen: decisive, skill +94, every parameter set +76 or better.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/bond-variance-risk-premium-gate/](evals/bond-variance-risk-premium-gate/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **decisive** (suggested decisive), skill score +94 on the primary form; breadth 75%, harm breadth 0%, consistency across halves 81%, robust minimum skill +76; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | +94 | 75% | 90 | +34.7% (+37.1%) | -64.9% (-81.7%) | 99 | +10.0% (+10.3%) |
| a | +98 | 75% | 99 | +37.3% (+37.1%) | -50.3% (-81.7%) | 99 | +10.0% (+10.3%) |
| b | +76 | 75% | 57 | +24.9% (+35.5%) | -69.2% (-81.7%) | 92 | +8.8% (+10.3%) |

The judge: Skill +94 (median 97th percentile), breadth 75%, harm breadth 0%, consistency 81%, uplift +0.14 Calmar, robust min skill +76 (re-entry form +98, MOVE level +76). This is timing, not exposure: at the same 0.83 exposure the rule beats the circular-shift null at the 96th-99.5th percentile on RSP, QQQ, SPY, IWM and AAPL, and in both halves on each of them (78.5th-97.5th). The three cells below the half null median are TQQQ's first half (42nd) and GLD's two halves (45th, 14th). About 16 changes a year give plenty of independent decisions. Its reasons: held at decisive: every decisive gate is met with margin (skill +94 >= 70, breadth 75% >= 70%, consistency 81% >= 70%, robust min skill +76 >= 40, uplift > 0, corrections better than buy-and-hold), and no validity concern was found in causality (8 assets x 3 sets, 120 cuts each), the adapter, pre-registration, execution, activity or data; not moved down for TQQQ's first half: it is one cell of sixteen, TQQQ's full window is still at the 90.5th percentile with 13 of 15 corrections improved, and QQQ, the same index unlevered, is above the 95th percentile in both its halves; it is the reason confidence is medium rather than high.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: step x1.25: bond VRP > 85th pct | TQQQ | 539 | 48.69% | 29.89% | 1.629 | -12.26% | 26.96% | +0.46 | +0.00 | +0.015 | 0.55 of 20 |
| a: re-entry only while bond VRP < 75th pct | TQQQ | 970 | 44.46% | 29.89% | 1.487 | -12.26% | 19.79% | -3.77 | +0.00 | -0.126 | - |
| b: step x1.25: MOVE > 85th pct | TQQQ | 534 | 49.17% | 28.69% | 1.714 | -12.15% | 27.50% | +0.94 | -1.21 | +0.101 | 1.00 of 20 |
| p: step x1.25: bond VRP > 85th pct | RSP | 539 | 5.53% | 21.02% | 0.263 | -10.24% | 2.47% | +0.01 | +0.00 | +0.000 | 0.00 of 20 |
| a: re-entry only while bond VRP < 75th pct | RSP | 1193 | 4.25% | 21.02% | 0.202 | -10.24% | -0.02% | -1.27 | +0.00 | -0.060 | - |
| b: step x1.25: MOVE > 85th pct | RSP | 534 | 5.57% | 21.04% | 0.265 | -10.22% | 2.46% | +0.05 | +0.01 | +0.002 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). The proxy step flags 539 sessions, 271 of them calm; the MOVE step 534, 137 calm.

## Influence ranking

**decisive**, skill score +94. Skill +94 (median 97th percentile), breadth 75%, harm breadth 0%, consistency 81%, uplift +0.14 Calmar, robust min skill +76 (re-entry form +98, MOVE level +76). This is timing, not exposure: at the same 0.83 exposure the rule beats the circular-shift null at the 96th-99.5th percentile on RSP, QQQ, SPY, IWM and AAPL, and in both halves on each of them (78.5th-97.5th). The three cells below the half null median are TQQQ's first half (42nd) and GLD's two halves (45th, 14th). About 16 changes a year give plenty of independent decisions. Drawdown falls sharply for a small return cost: median dMaxDD +19pp, dCAGR -0.85pp, dCalmar +0.09; 83 of 120 corrections improved, median mean excess +4.1%. TQQQ: max drawdown -64.9% vs -81.7%, CAGR 34.7% vs 37.1%, 13 of 15 corrections improved (2022 -55.9% vs -80.2%, Q4 2018 -29.6% vs -58.1%). But its first half (2011-2018) is below the null and below buy-and-hold on all three forms (42nd, 31st and 0th percentile), so TQQQ's edge comes from 2019-2026. RSP: max drawdown -35.3% vs -59.9%, CAGR 10.0% vs 10.3%, halves at the 96th and 86.5th percentile, 10 of 15 corrections improved.

## Failure modes

1. **Proxy units.** the duration conversion is approximate; the percentile threshold absorbs a constant error, not a drifting one.

## Related and equivalent algorithms

* D41 (stock-bond correlation) and D18 (equity VRP): the neighbouring premia.

## Open questions

* Does the premium (implied minus realized) matter beyond MOVE's level?
* As a pause on calm-grid buys (the form that helped for D39), does the bond VRP proxy carry its screen result into the book?

## References

Each item says what was checked.

* Choi, H., Mueller, P., Vedolin, A. (2017). "Bond Variance Risk Premiums." *Review of Finance* 21(3), 987-1022. Cited only.
