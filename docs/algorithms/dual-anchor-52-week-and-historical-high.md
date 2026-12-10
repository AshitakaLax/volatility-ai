---
name: dual-anchor-52-week-and-historical-high
title: "Dual Anchor: 52-Week and Historical High"
description: >-
  Boosts calm lots while QQQ recovers toward its 52-week high but stays below its all-time
  high, and tightens profit targets when it is within 2% of the all-time high (Li and Yu's
  two anchors). Reach for it to separate a recovery rally from euphoria at the high, using
  daily closes only. All-time highs recur through long bull markets, where tightening
  costs. Measured: helped RSP as a re-entry filter; nothing on TQQQ.
kind: algorithm
id: D27
family: Price anchors / market timing
roles: [sizer, exit_rule, regime_filter]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: candidate
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:psychological_anchors, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [RK14, X10, N5]
evidence: published
influence_tier: moderate
influence_score: 59.0
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Dual Anchor: 52-Week and Historical High

**Ledger ID D27** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Boosts calm lots while QQQ recovers toward its 52-week high but stays below its all-time high, and tightens profit targets when it is within 2% of the all-time high (Li and Yu's two anchors). Reach for it to separate a recovery rally from euphoria at the high, using daily closes only. All-time highs recur through long bull markets, where tightening costs. Measured here, it splits by fund. On TQQQ the published two-anchor form cost 1.1 points of CAGR with 1.1 more drawdown and lost to all 20 time-shifted nulls, and the re-entry filter never bound (the book's bear filter already keeps it out that far below the high). On RSP the re-entry filter (near52 > 0.85) added 1.2 points of CAGR at the same drawdown, 8.8 points in 2022, ahead of all 20 time-shifted nulls run after the fact. The screen: moderate (skill +59). A candidate for RSP's book.

## The rule

### As published

Li & Yu (2012): nearness to the 52-week high positively, and nearness to the
historical high negatively, predicts the aggregate market's return.

```text
near52[t] = close / max(close over 252);  nearhist[t] = close / max(close to date)
lot x1.25 while near52 > 0.90 and nearhist < 0.95; calm lots sell at 80% of target while nearhist > 0.98
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Re-entry filter | re-enter only while near52 > 0.85 | the candidate list |
| Tighten only | the nearhist > 0.98 half alone | this study |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| QQQ daily closes from 1999 (the all-time high needs the 2000 peak) | `ohlcv_daily` | the anchors | known at the close | present (`yahoo_QQQ.csv`) | - |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

Two levers at once: larger lots in recoveries add inventory when the trend is
up; tighter targets near the high bank gains sooner. QQQ was within 2% of its high on
about 1,150 sessions in ten years, so the tightening half dominates.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Lot multiplier + tightening | `lot_mult_by_date` and `tighten_by_date` | allowed | measured (engine) |
| Re-entry filter | `reentry_ok` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | yes | measured (screen, primary form; null percentile TQQQ 82) | in scope |
| `index_etfs` | yes | measured (screen, primary form; null percentile QQQ 70, SPY 85, IWM 84, RSP 78) | in scope |
| `bond_etfs` | inconclusive | measured (screen, primary form; null percentile TLT 57) | in scope |
| `commodity_etfs` | yes | measured (screen, primary form; null percentile GLD 92) | in scope |
| `individual_stocks` | yes | measured (screen, primary form; null percentile AAPL 74) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Li & Yu (2012)**, *JFE* 104(2): nearness to the 52-week high positively and to the historical high negatively predicts market returns, beyond macro variables, across G7 markets. [checked: secondary]

### Against, and what it means here

* *For this project:* 2017, 2021 and 2023-24 spent months at highs while QQQ kept rising; a tightening near the high caps those runs.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: lot x1.25 in recovery and targets tightened 20% near the high: TQQQ -1.11 points, drawdown +1.12, null rank 0.00; re-entry only while near52 > 0.85: TQQQ unchanged (never bound), RSP +1.16 points (2022 +8.8, 2022 on CAGR 4.7% against 2.5%, drawdown since 2022 9.2% against 17.9%), post-hoc null rank 1.00; tightening alone: TQQQ -0.98. Screen: moderate, skill +59.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/dual-anchor-52-week-and-historical-high/](evals/dual-anchor-52-week-and-historical-high/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **moderate** (suggested strong), skill score +59 on the primary form; breadth 50%, harm breadth 0%, consistency across halves 94%, robust minimum skill +40; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | +59 | 50% | 82 | +29.4% (+35.6%) | -81.8% (-81.7%) | 78 | +9.6% (+10.3%) |
| a | +90 | 88% | 90 | +30.8% (+35.6%) | -64.0% (-81.7%) | 94 | +8.9% (+10.3%) |
| b | +40 | 38% | 62 | +26.5% (+39.3%) | -78.7% (-81.7%) | 82 | +10.0% (+11.2%) |

The judge: Primary (1.25 in recovery, near52 > 0.90 and nearhist < 0.95; 0 near the high, nearhist > 0.98; 1 otherwise): skill +59 (median percentile 79.5), breadth 50% exactly (GLD 92, SPY 85, IWM 84, TQQQ 82), harm breadth 0, consistency 94%, robust min +40 (variant b), uplift +0.047. Variant a (long while near52 > 0.85, 2.3-2.7 changes/yr) scores +89.5 with breadth 87.5%. The timing beats the null, but the strong-tier breadth gate is met exactly, and one of the four is GLD, where a QQQ anchor has no stated channel. Its reasons: moved down one step: the adapter does not compute the stated rule on half the rows; the historical high is the high since each asset's first bar, so TQQQ's row, the project's instrument, measures a different anchor from QQQ's; the strong-tier breadth gate (50%) is met exactly, with GLD one of the four, and on TQQQ the total effect is worse than buy-and-hold (Calmar 0.36 vs 0.43, same drawdown, -6.2pp CAGR) even though it beats the null.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: lot x1.25 in recovery + tighten 20% near the high | TQQQ | 1690 | 47.12% | 31.02% | 1.519 | -13.44% | 26.46% | -1.11 | +1.12 | -0.094 | 0.00 of 20 |
| a: re-entry only while near52 > 0.85 | TQQQ | 1192 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | - |
| b: tighten 20% when nearhist > 0.98 | TQQQ | 1158 | 47.25% | 30.23% | 1.563 | -12.43% | 26.68% | -0.98 | +0.34 | -0.050 | - |
| p: lot x1.25 in recovery + tighten 20% near the high | RSP | 1690 | 5.55% | 20.91% | 0.265 | -10.25% | 2.60% | +0.03 | -0.12 | +0.003 | 0.75 of 20 |
| a: re-entry only while near52 > 0.85 | RSP | 1330 | 6.69% | 21.02% | 0.318 | -1.45% | 4.75% | +1.16 | +0.00 | +0.055 | 1.00 of 20 |
| b: tighten 20% when nearhist > 0.98 | RSP | 1158 | 5.55% | 20.90% | 0.266 | -10.23% | 2.59% | +0.03 | -0.13 | +0.003 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**moderate**, skill score +59. Primary (1.25 in recovery, near52 > 0.90 and nearhist < 0.95; 0 near the high, nearhist > 0.98; 1 otherwise): skill +59 (median percentile 79.5), breadth 50% exactly (GLD 92, SPY 85, IWM 84, TQQQ 82), harm breadth 0, consistency 94%, robust min +40 (variant b), uplift +0.047. Variant a (long while near52 > 0.85, 2.3-2.7 changes/yr) scores +89.5 with breadth 87.5%. The timing beats the null, but the strong-tier breadth gate is met exactly, and one of the four is GLD, where a QQQ anchor has no stated channel. Median vs buy-and-hold: CAGR -1.1pp, MaxDD +0.2pp, so no drawdown cut on the median asset. 103 of 126 corrections improved (+2.1%), partly by construction: correction windows start at QQQ peaks, where the rule is in cash whenever QQQ is within 2% of its high, and it then re-enters at 1.25 when QQQ is 5-10% off the high, inside the decline. TQQQ: CAGR 29.4% vs 35.6%, MaxDD -81.8% vs -81.7%, Calmar 0.36 vs 0.43 (82nd percentile against the null; 15 of 15 corrections improved, +8.2%). SPY and IWM drawdowns deepen (-57.2% vs -55.2%, -61.1% vs -58.6%). RSP: 78th, MaxDD -59.0% vs -59.9%.

## Failure modes

1. **Bull-market cap.** tight targets at the high sell into a trend.

## Related and equivalent algorithms

* RK14 (52-week-high momentum): the cross-sectional stock-selection use of the same anchor; this is time-series timing.
* X10 (Ultimate's bear filter): a distance-from-high rule already in the book.

## Open questions

* Does the recovery boost alone help, without the tightening?
* For RSP's live book (`ultimate_rsp`, an exposure book), is a near-52-week-high condition already implied by its trend votes?

## References

Each item says what was checked.

* Li, J., Yu, J. (2012). "Investor attention, psychological anchors, and stock return predictability." *JFE* 104(2), 401-419. https://doi.org/10.1016/j.jfineco.2011.04.003. Bibliographic record; findings secondary.
