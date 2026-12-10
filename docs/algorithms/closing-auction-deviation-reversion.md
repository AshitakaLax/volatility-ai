---
name: closing-auction-deviation-reversion
title: "Closing-Auction Deviation Reversion"
description: >-
  After QQQ's last five minutes move more than 0.3% on twice their usual volume, sells
  calm lots up at least 0.2% the next session (an up spike) or buys bigger lots (a down
  spike), betting that closing-auction deviations revert. Reach for it as an overnight
  profit-take or dip lot keyed to closing-auction pressure. Minute bars do not separate
  the auction print from continuous trading. Measured: too rare to matter (9 events in ten
  years).
kind: algorithm
id: D26
family: Microstructure / closing auction
roles: [exit_rule, sizer]
inputs: [ohlcv_intraday]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: reference_only
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:closing_auction, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [C-MS6, X1]
evidence: published
influence_tier: harmful
influence_score: -36.5
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Closing-Auction Deviation Reversion

**Ledger ID D26** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

After QQQ's last five minutes move more than 0.3% on twice their usual volume, sells calm lots up at least 0.2% the next session (an up spike) or buys bigger lots (a down spike), betting that closing-auction deviations revert. Reach for it as an overnight profit-take or dip lot keyed to closing-auction pressure. Minute bars do not separate the auction print from continuous trading. Measured here, it almost never fires: QQQ's closing five minutes moved more than 0.3% on twice their usual volume on 9 sessions in ten years (2 at 0.5%), and no form changed either book. The screen rated it harmful (skill -36). Reference only; the official auction print might count differently.

## The rule

### As published

Bogousslavsky & Muravyev (2023): closing-auction volume grew from 3.1% to 7.5% of
daily volume (2010-2018); auction price deviations revert quickly and almost
completely on average.

```text
d[t] = ln(close[t] / open of the 15:55 bar)
heavy[t] = volume of 15:55-16:00 > 2 x its previous 20-session mean
if d > +0.3% and heavy: on t+1 sell every calm lot up at least harvest_min_gain
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Down spike lot boost | calm lots x1.25 after d < -0.3% on heavy volume | the candidate list |
| 0.5% threshold | the same at 0.5% | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| QQQ minute bars (15:55-16:00) | `ohlcv_intraday` | the deviation and its volume | known at the close | present (warehouse, from 2016) | `tools/build_market_state_inputs.py` |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

Rare: QQQ's closing window moved more than 0.3% on heavy volume on 9 sessions in
ten years (and 2 at 0.5%), so the rule hardly touches the book; its effect is bounded
by those few days.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Profit take next session | `tighten_by_date` with f = 1 | allowed (profit-only) | measured (engine) |
| Dip lot | `lot_mult_by_date` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | inconclusive | measured (screen, primary form; null percentile TQQQ 48) | in scope |
| `index_etfs` | no | measured (screen, primary form; null percentile QQQ 46, SPY 2, IWM 31, RSP 2) | in scope |
| `bond_etfs` | yes | measured (screen, primary form; null percentile TLT 98) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 24) | in scope |
| `individual_stocks` | no | measured (screen, primary form; null percentile AAPL 32) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Bogousslavsky & Muravyev (2023)**, *Journal of Financial Markets* 66: closing-auction share rose to 7.5% of volume; auction price deviations revert. [checked: secondary]

### Against, and what it means here

* *For this project:* the reversion is measured in single stocks' auction prints; QQQ's last five minutes rarely deviate that far.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: 9 up spikes, 15 down spikes: no form changed TQQQ's or RSP's CAGR by 0.01 points. Screen: harmful, skill -36.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/closing-auction-deviation-reversion/](evals/closing-auction-deviation-reversion/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **harmful** (suggested harmful), skill score -36 on the primary form; breadth 12%, harm breadth 25%, consistency across halves 56%, robust minimum skill -90; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | -36 | 12% | 48 | +34.0% (+34.7%) | -81.0% (-81.7%) | 2 | +11.9% (+12.1%) |
| a | -58 | 0% | 31 | +34.5% (+34.7%) | -81.9% (-81.7%) | 2 | +12.0% (+12.1%) |
| b | -90 | 12% | 18 | +34.0% (+34.7%) | -81.7% (-81.7%) | 0 | +11.8% (+12.1%) |

The judge: Median null percentile 31.75 (skill -36.5), breadth 12.5% (TLT 97.5), harm breadth 25% (RSP 2.5, SPY 1.5). The halves contradict each other on most assets (RSP 2.5 then 96, SPY 1.0 then 94, QQQ 0.5 then 64.5). Variants: -58.5 (form a, 14 events) and -89.5 (form b, 2 events). Uplift -0.005 Calmar: the effect size is nil, and the percentiles show only what a handful of sessions happened to return. Its reasons: kept at harmful: the label rests on nine one-session events measured a session late, so it is not evidence of reliable harm, but the tier cannot move up past those validity concerns and nothing in the artifacts shows information.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: take profits next session after an up close spike (0.3%) | TQQQ | 9 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | 0.75 of 20 |
| a: lot x1.25 next session after a down close spike (0.3%) | TQQQ | 15 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | - |
| b: take profits next session after an up close spike (0.5%) | TQQQ | 2 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | - |
| p: take profits next session after an up close spike (0.3%) | RSP | 9 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | +0.000 | 0.65 of 20 |
| a: lot x1.25 next session after a down close spike (0.3%) | RSP | 15 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | -0.00 | +0.00 | -0.000 | - |
| b: take profits next session after an up close spike (0.5%) | RSP | 2 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | +0.000 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**harmful**, skill score -36. Median null percentile 31.75 (skill -36.5), breadth 12.5% (TLT 97.5), harm breadth 25% (RSP 2.5, SPY 1.5). The halves contradict each other on most assets (RSP 2.5 then 96, SPY 1.0 then 94, QQQ 0.5 then 64.5). Variants: -58.5 (form a, 14 events) and -89.5 (form b, 2 events). Uplift -0.005 Calmar: the effect size is nil, and the percentiles show only what a handful of sessions happened to return. TQQQ: CAGR 34.0% vs 34.7%, max drawdown -81.0% vs -81.7%, Calmar 0.42 vs 0.42 (null 0.42), 4 of 13 corrections improved. RSP: CAGR 11.9% vs 12.1%, drawdown -41.0% vs -39.0%. Median dCAGR -0.3pp, dMaxDD +0.1pp, 26 of 104 corrections improved. No material effect on either fund.

## Failure modes

1. **Too rare to matter.** a handful of events in ten years.

## Related and equivalent algorithms

* C-MS6 (leveraged-ETF end-of-day rebalancing flow): the flow that drives late-day moves in TQQQ's index.
* X1 (intraday momentum gate): last-half-hour momentum; distinct window.

## Open questions

* Would the official auction print (an exchange feed) change the event count?

## References

Each item says what was checked.

* Bogousslavsky, V., Muravyev, D. (2023). "Who trades at the close? Implications for price discovery and liquidity." *Journal of Financial Markets* 66, 100852. https://doi.org/10.1016/j.finmar.2023.100852. Bibliographic record; findings secondary.
