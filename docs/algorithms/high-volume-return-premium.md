---
name: high-volume-return-premium
title: "High-Volume Return Premium"
description: >-
  Allows a calm re-entry after a regime exit only within 10 sessions of an up-close QQQ
  volume shock (volume above the 90th percentile of the previous 50 sessions). Reach for
  it as a re-entry confirmation: capitulation volume on an up day as the sign a bottom has
  buyers. The published premium is cross-sectional, in single stocks, over a month.
  Measured: re-entry on volume confirmation cost heavily.
kind: algorithm
id: D24
family: Volume / attention
roles: [regime_filter, sizer]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks]
project_fit: rejected
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:volume_shock, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D23, N5, X10]
evidence: published
influence_tier: harmful
influence_score: -40.5
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# High-Volume Return Premium

**Ledger ID D24** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Allows a calm re-entry after a regime exit only within 10 sessions of an up-close QQQ volume shock (volume above the 90th percentile of the previous 50 sessions). Reach for it as a re-entry confirmation: capitulation volume on an up day as the sign a bottom has buyers. The published premium is cross-sectional, in single stocks, over a month. Measured here, it hurt badly: waiting for an up-day volume shock before re-entering cost the TQQQ book 25.8 points of CAGR with 4.4 more drawdown (null rank 0.10), and the 5-day form 33.2; RSP lost 3.6. The lot boost after high-volume down days did nothing. The screen: harmful (skill -40). Rejected.

## The rule

### As published

Gervais, Kaniel & Mingelgrin (2001): stocks with unusually high volume over a day or
a week appreciate over the following month (visibility). The re-entry form:

```text
shock[t] = volume[t] > 90th percentile of volume[t-50 .. t-1]
allowed[t] = an up-close shock in the last 10 sessions
a turbulent book may turn calm on t+1 only if allowed[t]
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Lot boost | calm lots x1.25 after a high-volume down day | the candidate list |
| 5-day shock | a 5-day volume sum shock with a positive 5-day return | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| QQQ daily closes and volume | `ohlcv_daily` | the signal | known at the close; acted on next session | present (`data/external/yahoo_QQQ.csv`) | - |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A re-entry filter delays the return to calm until volume confirms; a delayed
re-entry misses a V-shaped rebound's first days and avoids a bear-market rally that
fades on light volume.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Re-entry filter | `reentry_ok` | allowed | measured (engine) |
| Lot multiplier | `lot_mult_by_date` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | no | measured (screen, primary form; null percentile TQQQ 39) | in scope |
| `index_etfs` | inconclusive | measured (screen, primary form; null percentile QQQ 45, SPY 66, IWM 16, RSP 20) | in scope |
| `bond_etfs` | no | measured (screen, primary form; null percentile TLT 1) | in scope |
| `commodity_etfs` | inconclusive | measured (screen, primary form; null percentile GLD 60) | in scope |
| `individual_stocks` | no | measured (screen, primary form; null percentile AAPL 18) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Gervais, Kaniel & Mingelgrin (2001)**, *JF* 56(3): unusually high (low) volume over a day or week precedes appreciation (depreciation) over the next month; not explained by announcements, risk or liquidity. [checked: abstract]

### Against, and what it means here

* *For this project:* the effect is attention in individual stocks; QQQ has no visibility problem.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: re-entry only within 10 sessions of an up-day volume shock: TQQQ CAGR -25.8 points, drawdown +4.4, null rank 0.10; 5-day shock form -33.2; RSP -3.6 and -3.2; lot boost -0.2. Screen: harmful, skill -40.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/high-volume-return-premium/](evals/high-volume-return-premium/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **harmful** (suggested harmful), skill score -40 on the primary form; breadth 0%, harm breadth 38%, consistency across halves 38%, robust minimum skill -80; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | -40 | 0% | 39 | +9.8% (+36.9%) | -83.2% (-81.7%) | 20 | +1.0% (+10.8%) |
| a | +44 | 38% | 21 | +35.0% (+36.9%) | -82.2% (-81.7%) | 38 | +10.4% (+10.8%) |
| b | -80 | 0% | 6 | -3.0% (+36.7%) | -82.3% (-81.7%) | 13 | +0.0% (+10.9%) |

The judge: Primary (long only within 10 sessions of an up-close QQQ volume shock): skill -40.5 (median percentile 30), harm breadth 37.5% (TLT 1, IWM 16, AAPL 18), consistency 37.5%; equities 16-66. The 5-day cumulative variant is worse (-80.5: TQQQ 6, QQQ 2, AAPL 1). The 1.25-lot variant after a high-volume down day scores +44 (QQQ 100, AAPL 98, SPY 94), but mostly in the first half (second half SPY 3, TQQQ 17, IWM 20). Its reasons: no move: past the harmful line on the primary and worse on the nearby 5-day variant; the down-day lot variant is an opposite reading whose score comes mostly from the first half.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: re-entry only after an up-day volume shock (10 sessions) | TQQQ | 541 | 22.42% | 34.33% | 0.653 | -11.15% | 13.64% | -25.81 | +4.44 | -0.960 | 0.10 of 20 |
| a: lot x1.25 after a high-volume down day | TQQQ | 245 | 48.03% | 29.93% | 1.605 | -12.26% | 25.88% | -0.20 | +0.04 | -0.009 | - |
| b: re-entry only after a 5-day volume shock (10 sessions) | TQQQ | 297 | 15.00% | 35.84% | 0.419 | -17.24% | 9.46% | -33.23 | +5.94 | -1.195 | - |
| p: re-entry only after an up-day volume shock (10 sessions) | RSP | 730 | 1.97% | 23.26% | 0.085 | 1.83% | 0.14% | -3.55 | +2.23 | -0.178 | 0.25 of 20 |
| a: lot x1.25 after a high-volume down day | RSP | 245 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | -0.00 | +0.000 | - |
| b: re-entry only after a 5-day volume shock (10 sessions) | RSP | 509 | 2.32% | 22.52% | 0.103 | 3.62% | -0.06% | -3.21 | +1.50 | -0.160 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**harmful**, skill score -40. Primary (long only within 10 sessions of an up-close QQQ volume shock): skill -40.5 (median percentile 30), harm breadth 37.5% (TLT 1, IWM 16, AAPL 18), consistency 37.5%; equities 16-66. The 5-day cumulative variant is worse (-80.5: TQQQ 6, QQQ 2, AAPL 1). The 1.25-lot variant after a high-volume down day scores +44 (QQQ 100, AAPL 98, SPY 94), but mostly in the first half (second half SPY 3, TQQQ 17, IWM 20). Median vs buy-and-hold: CAGR -7.9pp, MaxDD +13.1pp; 105 of 135 corrections improved (+8.0%), which is the 0.3 exposure. TQQQ: CAGR 9.8% vs 36.9%, MaxDD -83.2% vs -81.7%, 39th percentile. RSP: 20th, CAGR 1.0% vs 10.8%.

## Failure modes

1. **Crash volume.** the highest volume comes in the crash itself; up-day shocks inside a bear can be relief rallies.

## Related and equivalent algorithms

* D23 (Llorente c2): volume as a hedging-versus-speculation sign.
* X10 (Ultimate's bear filter): the measured re-entry condition this would sit beside.

## Open questions

* Is a volume confirmation better as an ANDed condition on the bear filter's recovery than on NATR's?

## References

Each item says what was checked.

* Gervais, S., Kaniel, R., Mingelgrin, D. H. (2001). "The High-Volume Return Premium." *JF* 56(3), 877-919. https://doi.org/10.1111/0022-1082.00349. Abstract (Crossref).
