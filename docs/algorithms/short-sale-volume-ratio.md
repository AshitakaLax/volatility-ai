---
name: short-sale-volume-ratio
title: "Short-Sale Volume Ratio"
description: >-
  Tightens calm lots' profit targets by 25% the session after a QQQ up day on which the
  FINRA short-sale volume ratio was above its 85th percentile: contrarian short sellers
  fading a rally. Reach for it as a profit-only exit cue after heavily shorted up days,
  from free daily FINRA files. ETF short volume mixes market making with directional
  shorting. Measured: a small TQQQ gain that beat all 20 nulls.
kind: algorithm
id: D44
family: Flow / short-sale volume
roles: [exit_rule, entry_gate]
inputs: [shorting_data, ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: candidate
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:short_volume_spike, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D17, D25]
evidence: published
influence_tier: moderate
influence_score: 49.0
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Short-Sale Volume Ratio

**Ledger ID D44** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Tightens calm lots' profit targets by 25% the session after a QQQ up day on which the FINRA short-sale volume ratio was above its 85th percentile: contrarian short sellers fading a rally. Reach for it as a profit-only exit cue after heavily shorted up days, from free daily FINRA files. ETF short volume mixes market making with directional shorting. Measured here, a small, clean result: tightening calm lots' targets the session after a heavily shorted QQQ up day added 0.2 points of CAGR to the TQQQ book with 0.7 less drawdown (Calmar +0.05), ahead of all 20 time-shifted copies; the pause form gave +0.04 and the EMA form nothing. RSP gained under 0.1 points (null rank 0.75). The screen rated the information moderate (skill +49), consistent across halves, concentrated in Nasdaq-100 assets; each day's ratio is paired with its own session (checked). A candidate, and a vote in the governor-votes study's wide arm.

## The rule

### As published

Diether, Lee & Werner (2009): short sellers trade about 31% of Nasdaq share volume,
step up after positive returns and predict negative short-horizon returns. The rule:

```text
ratio[t] = FINRA Reg SHO short volume / total FINRA-reported volume, QQQ, session t
spike[t] = ratio[t] > 85th percentile of ratio[t-252 .. t-1] and r[t] > 1 sd of the previous 63
on t+1: calm lots sell at 75% of their target (profit only)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| 5-session EMA | the ratio's 5-session EMA in the spike test | the candidate list |
| Pause instead | no new buys for 2 sessions after a spike | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| FINRA Reg SHO daily short volume, QQQ | `shorting_data` | the ratio | posted the evening of the session; stamped then | fetched 2026-12-05 (`finra_QQQ_SHORT_RATIO.csv`, 2,746 sessions from 2016-01-05) | FINRA's daily files: the consolidated file from 2018-08-01, the TRF files summed before |
| QQQ daily closes and volume | `ohlcv_daily` | the signal | known at the close; acted on next session | present (`data/external/yahoo_QQQ.csv`) | - |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

An exit-timing lever on about 100 sessions in ten years: profits taken a little early
after heavily shorted rallies. Small by construction.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Profit-target tightening | `tighten_by_date` | allowed (profit-only) | measured (engine) |
| Buy gate | `caution_by_date` | allowed | measured (engine) |
| Vote in the risk governor | its spike flag, in the governor-votes study's A9 | allowed | measured (study) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | yes | measured (screen, primary form; null percentile TQQQ 92) | in scope |
| `index_etfs` | yes | measured (screen, primary form; null percentile QQQ 86, SPY 72, IWM 78, RSP 62) | in scope |
| `bond_etfs` | inconclusive | measured (screen, primary form; null percentile TLT 56) | in scope |
| `commodity_etfs` | inconclusive | measured (screen, primary form; null percentile GLD 66) | in scope |
| `individual_stocks` | yes | measured (screen, primary form; null percentile AAPL 96) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Diether, Lee & Werner (2009)**, *RFS* 22(2): short sales are 24% of NYSE and 31% of Nasdaq volume, rise after positive returns, and predict negative short-term abnormal returns. [checked: secondary] (no abstract on Crossref)

### Against, and what it means here

* *For this project:* the paper's shorting is in individual stocks; QQQ's short volume includes authorized participants' and market makers' hedges.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: tighten 25% after a heavily shorted up day: TQQQ CAGR +0.17 points, drawdown -0.73, Calmar +0.046, null rank 1.00; EMA form -0.11; pause 2 sessions -0.78 points, drawdown -1.19 (Calmar +0.040). RSP: +0.08 (null 0.75), +0.03, +0.26. Screen: moderate, skill +49.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/short-sale-volume-ratio/](evals/short-sale-volume-ratio/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **moderate** (suggested moderate), skill score +49 on the primary form; breadth 38%, harm breadth 0%, consistency across halves 94%, robust minimum skill +4; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | +49 | 38% | 92 | +43.0% (+35.5%) | -79.7% (-81.7%) | 62 | +10.6% (+11.6%) |
| a | +38 | 25% | 74 | +37.2% (+34.9%) | -83.4% (-81.7%) | 69 | +11.3% (+11.6%) |
| b | +4 | 38% | 88 | +41.0% (+35.5%) | -77.5% (-81.7%) | 36 | +9.6% (+11.6%) |

The judge: Skill +49 (median 74.5th percentile), breadth 37.5% (AAPL 96, TQQQ 92, QQQ 86), harm breadth 0%, consistency 94% (15 of 16 asset-halves beat their half's null median), uplift +0.032 Calmar. The three assets at the 80th or above all track the Nasdaq-100, the index whose own short ratio is the signal, so they are not independent evidence. Robustness is uneven: the EMA form a holds (+38.5), but the 2-session pause b falls to +4 as RSP, IWM, TLT and GLD drop below the null, while TQQQ (88), QQQ (83) and AAPL (94) keep it. Pure timing: exposure 0.96. Its reasons: kept at moderate: skill +49 with 94% consistency and no harm breadth fits the band, and narrow breadth plus robust min skill +4 hold it below strong; TQQQ's 92nd percentile in both halves would argue for a step up, but the unverified session pairing of the evening FINRA stamp and the session-late reading of a one-session flag are validity concerns, so no move up; not moved down, because those concerns are unproven and the effect holds in both halves across the 2018 data break.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: tighten 25% after a heavy-shorting up day | TQQQ | 96 | 48.40% | 29.16% | 1.660 | -12.24% | 26.07% | +0.17 | -0.73 | +0.046 | 1.00 of 20 |
| a: tighten 25% after an up day with the 5-day EMA of shorting high | TQQQ | 69 | 48.12% | 29.88% | 1.611 | -12.28% | 26.57% | -0.11 | -0.02 | -0.003 | - |
| b: pause 2 sessions after a heavy-shorting up day | TQQQ | 188 | 47.45% | 28.70% | 1.653 | -12.28% | 25.44% | -0.78 | -1.19 | +0.040 | - |
| p: tighten 25% after a heavy-shorting up day | RSP | 96 | 5.61% | 20.92% | 0.268 | -10.30% | 2.46% | +0.08 | -0.11 | +0.005 | 0.75 of 20 |
| a: tighten 25% after an up day with the 5-day EMA of shorting high | RSP | 69 | 5.55% | 20.96% | 0.265 | -10.43% | 2.31% | +0.03 | -0.06 | +0.002 | - |
| b: pause 2 sessions after a heavy-shorting up day | RSP | 188 | 5.78% | 20.85% | 0.277 | -10.32% | 2.66% | +0.26 | -0.17 | +0.015 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**moderate**, skill score +49. Skill +49 (median 74.5th percentile), breadth 37.5% (AAPL 96, TQQQ 92, QQQ 86), harm breadth 0%, consistency 94% (15 of 16 asset-halves beat their half's null median), uplift +0.032 Calmar. The three assets at the 80th or above all track the Nasdaq-100, the index whose own short ratio is the signal, so they are not independent evidence. Robustness is uneven: the EMA form a holds (+38.5), but the 2-session pause b falls to +4 as RSP, IWM, TLT and GLD drop below the null, while TQQQ (88), QQQ (83) and AAPL (94) keep it. Pure timing: exposure 0.96. Median -0.2pp CAGR and no drawdown change against buy-and-hold: skipping about 10 sessions a year barely moves broad assets. TQQQ: +43.0% vs +35.5% CAGR, -79.7% vs -81.7% drawdown (92nd percentile; halves 83.5 and 85). RSP: +10.6% vs +11.6% CAGR, the same -39.0% drawdown (62nd; halves 42.5 and 76). Corrections: 38 of 104 improved, median mean excess +0.5% (TQQQ 6/13, +2.2%; RSP 4/13, +0.2%).

## Failure modes

1. **Market-maker shorting.** a high ratio can be liquidity provision, not a bet against the rally.

## Related and equivalent algorithms

* D17 (aggregate short interest): the slow, positions-based cousin; data not here.
* D25 (MAX): another after-the-rally profit cue.

## Open questions

* Does a constituent-weighted ratio (the top holdings' own Reg SHO volume) sharpen the signal?

## References

Each item says what was checked.

* Diether, K. B., Lee, K.-H., Werner, I. M. (2009). "Short-Sale Strategies and Return Predictability." *RFS* 22(2), 575-607. https://doi.org/10.1093/rfs/hhn047. Bibliographic record; findings secondary.
