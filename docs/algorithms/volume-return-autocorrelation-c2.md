---
name: volume-return-autocorrelation-c2
title: "Volume-Return Autocorrelation (c2)"
description: >-
  Pauses buying after a high-volume QQQ down day when the rolling Llorente c2 coefficient
  says high-volume moves have lately continued (c2 > 0), and boosts lots when they have
  reversed (c2 < 0). Reach for it to tell a high-volume selloff that bounces (risk
  sharing) from one that trends (informed selling). Out-of-sample evidence is weak after
  2000. Measured: no effect on the book; harmful on the screen.
kind: algorithm
id: D23
family: Volume / dynamic volume-return relation
roles: [entry_gate, sizer]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks]
project_fit: reference_only
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:volume_return_c2, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [RK59, RK247, D24]
evidence: published
influence_tier: harmful
influence_score: -85.0
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Volume-Return Autocorrelation (c2)

**Ledger ID D23** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Pauses buying after a high-volume QQQ down day when the rolling Llorente c2 coefficient says high-volume moves have lately continued (c2 > 0), and boosts lots when they have reversed (c2 < 0). Reach for it to tell a high-volume selloff that bounces (risk sharing) from one that trends (informed selling). Out-of-sample evidence is weak after 2000. Measured here: pausing after high-volume down days with a positive c2 moved TQQQ by +0.25 points of CAGR (null rank 0.60) and RSP by nothing; the variants were as small. The screen rated the information harmful (skill -85), against it on most assets. Reference only: the book does not notice it.

## The rule

### As published

Llorente, Michaely, Saar & Wang (2002):

```text
r[s+1] = c0 + c1 r[s] + c2 r[s] V[s] + e      (V: log volume less its 63-session mean)
c2 fitted on the pairs inside the last 63 sessions, at t's close
pause new buys on t+1 if c2 > 0, V[t] > 1 sd, and r[t] < 0
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| 126-session window | a slower fit | the candidate list |
| Lot boost | calm lots x1.25 if c2 < 0 on a high-volume down day | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| QQQ daily closes and volume | `ohlcv_daily` | the signal | known at the close; acted on next session | present (`data/external/yahoo_QQQ.csv`) | - |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A gate (or sizer) that acts only on the session after a high-volume down day,
about 110 sessions in ten years: it changes whether the grid buys the next leg of a
selloff.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Buy gate | `caution_by_date` | allowed | measured (engine) |
| Lot multiplier | `lot_mult_by_date` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | no | measured (screen, primary form; null percentile TQQQ 4) | in scope |
| `index_etfs` | no | measured (screen, primary form; null percentile QQQ 0, SPY 4, IWM 11, RSP 40) | in scope |
| `bond_etfs` | yes | measured (screen, primary form; null percentile TLT 84) | in scope |
| `commodity_etfs` | inconclusive | measured (screen, primary form; null percentile GLD 70) | in scope |
| `individual_stocks` | no | measured (screen, primary form; null percentile AAPL 2) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Llorente, Michaely, Saar & Wang (2002)**, *RFS* 15(4): returns on high volume reverse when trading is hedging and continue when it is speculative. [checked: secondary]

### Against, and what it means here

* **IRFA (2018)**, 58, 195-210 (per the candidate list): out of sample, US predictability is concentrated before 2000 and worth about 0.73% a year to a mean-variance investor. [checked: secondary]

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: the c2 pause +0.25 points on TQQQ (null rank 0.60), the 126-session form -0.15, the lot boost -0.17; RSP unchanged. Screen: harmful, skill -85.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/volume-return-autocorrelation-c2/](evals/volume-return-autocorrelation-c2/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **harmful** (suggested harmful), skill score -85 on the primary form; breadth 12%, harm breadth 62%, consistency across halves 31%, robust minimum skill -88; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | -85 | 12% | 4 | +30.7% (+40.3%) | -83.5% (-81.7%) | 40 | +8.9% (+10.5%) |
| a | -88 | 12% | 20 | +30.6% (+38.8%) | -81.2% (-81.7%) | 0 | +7.5% (+10.3%) |
| b | +6 | 25% | 3 | +37.1% (+40.3%) | -82.9% (-81.7%) | 21 | +9.9% (+10.5%) |

The judge: Primary (cash after a high-volume (z > 1) QQQ down day while the 63-session c2 > 0; exposure 0.96, about 15 changes/yr): skill -85 (median percentile 7.5), harm breadth 62.5% (QQQ 0, AAPL 2, TQQQ 4, SPY 4, IWM 11); equities low in both halves except RSP (36/56). The 126-session variant -88 (RSP 0). The opposite reading, 1.25 lots after a high-volume down day with c2 < 0, is +5.5. Its reasons: no move: harmful on both cash forms and in both halves on equities; measuring a session late could change the size, but not a sign this consistent across two windows and five equity assets.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: pause: c2>0 on a high-volume down day (63) | TQQQ | 110 | 48.48% | 29.88% | 1.622 | -12.26% | 26.49% | +0.25 | -0.01 | +0.009 | 0.60 of 20 |
| a: pause: c2>0 on a high-volume down day (126) | TQQQ | 112 | 48.08% | 29.89% | 1.608 | -12.26% | 25.92% | -0.15 | +0.00 | -0.005 | - |
| b: lot x1.25: c2<0 on a high-volume down day | TQQQ | 198 | 48.06% | 29.93% | 1.606 | -12.27% | 25.99% | -0.17 | +0.04 | -0.008 | - |
| p: pause: c2>0 on a high-volume down day (63) | RSP | 110 | 5.53% | 21.02% | 0.263 | -10.23% | 2.46% | +0.01 | -0.00 | +0.000 | 0.35 of 20 |
| a: pause: c2>0 on a high-volume down day (126) | RSP | 112 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | +0.000 | - |
| b: lot x1.25: c2<0 on a high-volume down day | RSP | 198 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | -0.000 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**harmful**, skill score -85. Primary (cash after a high-volume (z > 1) QQQ down day while the 63-session c2 > 0; exposure 0.96, about 15 changes/yr): skill -85 (median percentile 7.5), harm breadth 62.5% (QQQ 0, AAPL 2, TQQQ 4, SPY 4, IWM 11); equities low in both halves except RSP (36/56). The 126-session variant -88 (RSP 0). The opposite reading, 1.25 lots after a high-volume down day with c2 < 0, is +5.5. Median vs buy-and-hold: CAGR -2.5pp, MaxDD 1.1pp deeper; 52 of 132 corrections improved. TQQQ: CAGR 30.7% vs 40.3%, MaxDD -83.5% vs -81.7%, 4th percentile. RSP: 40th.

## Failure modes

1. **Noisy coefficient.** a 63-session regression's c2 changes sign often; the gate then follows noise.

## Related and equivalent algorithms

* D24 (HVRP): volume shocks as an attention signal; distinct.
* RK247 (VPIN): order-flow toxicity from bars; disputed.

## Open questions

* Does c2 estimated across the Nasdaq-100's members carry more than QQQ's own?

## References

Each item says what was checked.

* Llorente, G., Michaely, R., Saar, G., Wang, J. (2002). "Dynamic Volume-Return Relation of Individual Stocks." *RFS* 15(4), 1005-1047. https://doi.org/10.1093/rfs/15.4.1005. Bibliographic record; findings secondary.
