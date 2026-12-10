---
name: news-conditioned-selloff-triage
title: "News-Conditioned Selloff Triage"
description: >-
  After a QQQ selloff larger than 1.5 standard deviations, widens the buy step if the day
  carried public news (an FOMC decision or a mega-cap earnings reaction) and boosts lots
  if it did not. Reach for it to buy no-news air pockets harder than headline selloffs,
  which tend to persist. Here 'news' is the engine's FOMC and earnings calendars; CPI and
  payroll history are not in the repository. Measured: no measurable effect; the news
  calendar is a proxy.
kind: algorithm
id: D28
family: Event / news-conditioned reversal
roles: [entry_level, sizer]
inputs: [ohlcv_daily, event_calendar]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: reference_only
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:news_selloffs, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [RK293, RK211, V6]
evidence: published
influence_tier: negligible
influence_score: -18.0
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# News-Conditioned Selloff Triage

**Ledger ID D28** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

After a QQQ selloff larger than 1.5 standard deviations, widens the buy step if the day carried public news (an FOMC decision or a mega-cap earnings reaction) and boosts lots if it did not. Reach for it to buy no-news air pockets harder than headline selloffs, which tend to persist. Here 'news' is the engine's FOMC and earnings calendars; CPI and payroll history are not in the repository. Measured here, the effect is negligible: wider steps after news-day selloffs moved TQQQ's CAGR by +0.03 points (null rank 0.33; +0.20 held for 5 sessions) and lot boosts after quiet selloffs by -0.07; RSP did not move. The screen: negligible (skill -18). Reference only; a fuller news calendar (CPI, payrolls) might change it.

## The rule

### As published

Tetlock (2010): public news resolves information asymmetry, so news-driven moves
revert less than no-news moves (individual stocks, Dow Jones archive). The index form:

```text
selloff[t] = r[t] < -1.5 x std of the previous 63 sessions' returns
news[t]    = FOMC decision day or mega-cap earnings reaction day
on t+1: step x1.5 after a news selloff
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Quiet-day lot boost | calm lots x1.25 after a no-news selloff | the candidate list |
| Held 5 sessions | the news-day step widening for 5 sessions | this study |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| QQQ daily closes and volume | `ohlcv_daily` | the signal | known at the close; acted on next session | present (`data/external/yahoo_QQQ.csv`) | - |
| FOMC decisions and mega-cap earnings reactions | `event_calendar` | the news flag | scheduled; known by the close | present (`engine.data.fomc_calendar`, `earnings_calendar`, from 2016) | - |
| CPI, payrolls and PPI release dates | `event_calendar` | a fuller news flag | scheduled | missing before 2026-12 (`engine/data/macro_calendar.py` starts there) | a historical release calendar (BLS) |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A spacing lever after news selloffs (39 sessions in ten years) and a size lever
after quiet ones (159): small, event-driven changes to inventory built after drops.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Spacing after news selloffs | `step_mult_by_date` | allowed | measured (engine) |
| Lot boost after quiet selloffs | `lot_mult_by_date` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | no | measured (screen, primary form; null percentile TQQQ 34) | in scope |
| `index_etfs` | inconclusive | measured (screen, primary form; null percentile QQQ 17, SPY 34, IWM 48, RSP 48) | in scope |
| `bond_etfs` | yes | measured (screen, primary form; null percentile TLT 94) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 24) | in scope |
| `individual_stocks` | inconclusive | measured (screen, primary form; null percentile AAPL 58) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Tetlock (2010)**, *RFS* 23(9): four predictions of an asymmetric-information model hold on the Dow Jones archive; public news changes post-news reversal and volume. [checked: secondary]

### Against, and what it means here

* *For this project:* the index-level news definition here is a proxy, and macro releases before 2026 are missing from it.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: step x1.5 after a news-day selloff +0.03 points on TQQQ (null rank 0.33), held 5 sessions +0.20; lot boost after a quiet selloff -0.07; RSP unchanged. Screen: negligible, skill -18.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/news-conditioned-selloff-triage/](evals/news-conditioned-selloff-triage/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **negligible** (suggested negligible), skill score -18 on the primary form; breadth 12%, harm breadth 12%, consistency across halves 69%, robust minimum skill -78; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | -18 | 12% | 34 | +36.2% (+38.4%) | -80.2% (-81.7%) | 48 | +10.6% (+10.8%) |
| a | -14 | 12% | 16 | +36.7% (+38.4%) | -82.2% (-81.7%) | 43 | +10.5% (+10.8%) |
| b | -78 | 0% | 10 | +31.3% (+38.4%) | -82.0% (-81.7%) | 26 | +9.8% (+10.8%) |

The judge: Median null percentile 41 (skill -18), breadth 12.5% (TLT 93.5), harm breadth 12.5% (QQQ 17). The second halves, where the news input exists, have a median near 47: no timing information. Every pre-registered form is negative. The quiet-selloff lot boost scores -14.5. Holding cash for 5 sessions after a news-day selloff scores -78, with 6 of 8 assets at or below the 20th percentile and TQQQ down 7.1pp of CAGR: those selloffs were followed by recoveries the rule sits out. Uplift -0.002 Calmar. Its reasons: kept at negligible: the coverage gap and the execution lag weaken the numbers but do not flatter the primary (its covered halves sit near the null), so they give no reason to move it; the harmful 5-session variant is recorded as a robustness warning rather than a move, because the primary decides the tier.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: step x1.5 the session after a news-day selloff | TQQQ | 39 | 48.26% | 29.89% | 1.614 | -12.26% | 26.22% | +0.03 | +0.00 | +0.001 | 0.50 of 20 |
| a: lot x1.25 the session after a quiet-day selloff | TQQQ | 159 | 48.16% | 29.89% | 1.611 | -12.26% | 26.08% | -0.07 | +0.00 | -0.002 | - |
| b: step x1.5 for 5 sessions after a news-day selloff | TQQQ | 181 | 48.43% | 29.89% | 1.620 | -12.26% | 26.52% | +0.20 | +0.00 | +0.007 | - |
| p: step x1.5 the session after a news-day selloff | RSP | 39 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | +0.000 | 0.20 of 20 |
| a: lot x1.25 the session after a quiet-day selloff | RSP | 159 | 5.53% | 21.02% | 0.263 | -10.23% | 2.46% | +0.00 | -0.00 | +0.000 | - |
| b: step x1.5 for 5 sessions after a news-day selloff | RSP | 181 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | -0.00 | +0.00 | -0.000 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**negligible**, skill score -18. Median null percentile 41 (skill -18), breadth 12.5% (TLT 93.5), harm breadth 12.5% (QQQ 17). The second halves, where the news input exists, have a median near 47: no timing information. Every pre-registered form is negative. The quiet-selloff lot boost scores -14.5. Holding cash for 5 sessions after a news-day selloff scores -78, with 6 of 8 assets at or below the 20th percentile and TQQQ down 7.1pp of CAGR: those selloffs were followed by recoveries the rule sits out. Uplift -0.002 Calmar. TQQQ: CAGR 36.2% vs 38.4%, max drawdown -80.2% vs -81.7%, Calmar 0.45 vs 0.47 (null 0.47), 4 of 15 corrections improved (mean excess -0.9%). RSP: CAGR 10.6% vs 10.8%, drawdown unchanged at -59.9%. Median dCAGR -0.3pp, dMaxDD 0, corrections median mean excess -0.31% (35 of 135 improved).

## Failure modes

1. **Proxy news.** most large index days are macro days the proxy cannot see.

## Related and equivalent algorithms

* RK293 (news sentiment): text sentiment as an input; distinct.
* V6 (event-day boosts): FOMC and earnings-day lot boosts in the champion config.

## Open questions

* With a historical CPI and payroll calendar, does the split change?

## References

Each item says what was checked.

* Tetlock, P. C. (2010). "Does Public Financial News Resolve Asymmetric Information?" *RFS* 23(9), 3520-3557. https://doi.org/10.1093/rfs/hhq052. Bibliographic record; findings secondary.
