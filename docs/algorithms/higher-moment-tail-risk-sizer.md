---
name: higher-moment-tail-risk-sizer
title: "Higher-Moment Tail-Risk Sizer"
description: >-
  Cuts the calm grid's lot size, or tightens its profit targets, while the Cboe SKEW index
  (a free proxy for risk-neutral tail risk) is high. Reach for it as a sizer when calm
  realized volatility may hide tail risk: Gormsen and Jensen find tail risk is high when
  volatility is low. The published measure needs full option surfaces; SKEW is a proxy.
  Measured: no effect beyond noise on TQQQ or RSP.
kind: algorithm
id: D10
family: Sizing / risk-neutral tail shape
roles: [sizer, exit_rule]
inputs: [vix_family, options_chain]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: reference_only
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:skew_high, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D6, C-S6, C-S5, RK22, D9]
evidence: published
influence_tier: marginal
influence_score: 22.0
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Higher-Moment Tail-Risk Sizer

**Ledger ID D10** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Cuts the calm grid's lot size, or tightens its profit targets, while the Cboe SKEW index (a free proxy for risk-neutral tail risk) is high. Reach for it as a sizer when calm realized volatility may hide tail risk: Gormsen and Jensen find tail risk is high when volatility is low. The published measure needs full option surfaces; SKEW is a proxy. Measured here, it did nothing that matters: smaller calm lots while SKEW is high changed TQQQ's CAGR by -0.1 points and its drawdown by -0.4 (null rank 0.40), and RSP's by less. The screen rated the information marginal (skill +22). Reference only; the published option-implied moments were not available to test.

## The rule

### As published

Gormsen & Jensen (accepted, *Journal of Finance*) estimate ex-ante risk-neutral
skewness and kurtosis from index options (Martin-style power portfolios) and find
left-tail risk is pro-cyclical: highest when volatility is low. The candidate list's
form, with Cboe SKEW standing in for the option-implied moments:

```text
flag[t] = SKEW[t] > 75th percentile of SKEW[t-252 .. t-1]
calm-grid lot on t+1 = 0.75 x lot while flagged (the grid only buys while NATR is calm)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Half lots | 0.5 x lot on the flag | the candidate list |
| Tighter targets | calm lots sell at 80% of their target while flagged | the candidate list |
| Full implied kurtosis | the published option-portfolio moments instead of SKEW (not run: no chains) | Gormsen & Jensen |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Cboe SKEW close | `vix_family` | the signal (proxy) | Cboe close, known after the close | present (`cboe_SKEW.csv`, from 1990) | - |
| Index option chains | `options_chain` | the published moments | settlement quotes at t | missing | a paid vendor; not requested |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A sizer: smaller calm lots while SKEW is high lower the inventory built in calm,
hence both the gains it harvests and the loss a regime exit realizes. SKEW is high in
long calm stretches (904 flagged sessions), so the cut mostly lands in bull markets.
The tightening form sells calm lots earlier, giving up the rest of the move.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Calm-grid lot multiplier | `lot_mult_by_date` (DailyUltimateForms) | allowed | measured (engine) |
| Profit-target tightening | `tighten_by_date` | allowed (profit-only) | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | no | measured (screen, primary form; null percentile TQQQ 25) | in scope |
| `index_etfs` | yes | measured (screen, primary form; null percentile QQQ 54, SPY 74, IWM 82, RSP 84) | in scope |
| `bond_etfs` | inconclusive | measured (screen, primary form; null percentile TLT 68) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 20) | in scope |
| `individual_stocks` | inconclusive | measured (screen, primary form; null percentile AAPL 42) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Gormsen & Jensen**, *Journal of Finance* (accepted): ex-ante higher moments predict realized higher moments, trailing ones do not; tail risk is pro-cyclical and raises a vol-targeter's tail-loss probability from 3.6% to 9.7%. [checked: secondary] (the candidate list's summary; the paper was not read)

### Against, and what it means here

* **SKEW as a proxy**: SKEW is known to be a weak predictor of index declines; the published construction is not SKEW. *For this project:* a result here tests the proxy, not the paper.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: lots x0.75 on high SKEW changed TQQQ by -0.13 points of CAGR and -0.37 of drawdown (Calmar +0.016, null rank 0.40); x0.5 and the tightening form cost 1.3-1.5 points; RSP moved by under 0.1. Screen: marginal, skill +22.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/higher-moment-tail-risk-sizer/](evals/higher-moment-tail-risk-sizer/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **marginal** (suggested marginal), skill score +22 on the primary form; breadth 25%, harm breadth 0%, consistency across halves 69%, robust minimum skill +22; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | +22 | 25% | 25 | +32.7% (+35.5%) | -81.2% (-81.7%) | 84 | +9.9% (+10.3%) |
| a | +24 | 25% | 28 | +29.4% (+35.5%) | -80.9% (-81.7%) | 84 | +9.5% (+10.3%) |
| b | +30 | 38% | 40 | +21.0% (+35.5%) | -80.6% (-81.7%) | 86 | +8.5% (+10.3%) |

The judge: Primary (exposure 0.75 while Cboe SKEW > its trailing 75th percentile): skill +22 (median percentile 61), breadth 25% (RSP 84, IWM 82), SPY 74, QQQ 54, AAPL 42, TQQQ 25, GLD 20; harm breadth 0. Consistency 69%, robust min +22 (variants +24 and +29.5): the sign is stable across forms, the size is small. Equity halves weaken after the first: TQQQ 56/17, RSP 89/50, QQQ 68/31. Its reasons: no move: a small effect that is stable across all three forms (+22 to +30) is what marginal means; the weak TQQQ row and the faded second half rule out any upward case, and there is no validity concern that would move it down.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: lot x0.75: SKEW > 75th pct | TQQQ | 904 | 48.10% | 29.52% | 1.629 | -12.28% | 26.29% | -0.13 | -0.37 | +0.016 | 0.40 of 20 |
| a: lot x0.5: SKEW > 75th pct | TQQQ | 904 | 46.94% | 28.98% | 1.619 | -12.36% | 25.88% | -1.29 | -0.91 | +0.006 | - |
| b: tighten 20%: SKEW > 75th pct | TQQQ | 904 | 46.74% | 29.98% | 1.559 | -12.30% | 24.73% | -1.49 | +0.08 | -0.054 | - |
| p: lot x0.75: SKEW > 75th pct | RSP | 904 | 5.58% | 20.93% | 0.266 | -10.24% | 2.56% | +0.05 | -0.09 | +0.004 | 0.60 of 20 |
| a: lot x0.5: SKEW > 75th pct | RSP | 904 | 5.60% | 20.93% | 0.268 | -10.22% | 2.69% | +0.08 | -0.09 | +0.005 | - |
| b: tighten 20%: SKEW > 75th pct | RSP | 904 | 5.51% | 20.91% | 0.264 | -10.23% | 2.35% | -0.01 | -0.11 | +0.001 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**marginal**, skill score +22. Primary (exposure 0.75 while Cboe SKEW > its trailing 75th percentile): skill +22 (median percentile 61), breadth 25% (RSP 84, IWM 82), SPY 74, QQQ 54, AAPL 42, TQQQ 25, GLD 20; harm breadth 0. Consistency 69%, robust min +22 (variants +24 and +29.5): the sign is stable across forms, the size is small. Equity halves weaken after the first: TQQQ 56/17, RSP 89/50, QQQ 68/31. Median vs buy-and-hold: CAGR -0.7pp, MaxDD +2.2pp; 74 of 135 corrections improved (+0.5%). RSP: CAGR 9.9% vs 10.3%, MaxDD -56.5% vs -59.9%. TQQQ: CAGR 32.7% vs 35.5%, MaxDD -81.2% vs -81.7% (25th percentile, 17th in the second half).

## Failure modes

1. **Bull-market drag.** the cut lands in long calm runs (2017, 2021, 2023-24), where full lots earn most.
2. **Proxy drift.** SKEW's level drifted up after 2015; a trailing percentile adapts, a fixed threshold would not.

## Related and equivalent algorithms

* D6 (left jump tail variation): the option-implied left tail as a re-entry veto; reference only.
* C-S6 (conditional skewness throttle): skewness of daily returns as a sizer; distinct input.
* RK22 (volatility targeting): the sizer this one is a critique of.

## Open questions

* Does the effect survive with the published implied kurtosis rather than SKEW, if a chain source is ever bought?

## References

Each item says what was checked.

* Gormsen, N. J., Jensen, C. S. (accepted). "Higher-Moment Risk." *Journal of Finance*. https://finance.unibocconi.eu/publications/higher-moment-risk-0. Secondary (the candidate list); not read.
