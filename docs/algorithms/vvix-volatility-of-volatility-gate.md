---
name: vvix-volatility-of-volatility-gate
title: "VVIX Volatility-of-Volatility Gate"
description: >-
  Pauses the grid's buying, or blocks a calm re-entry, while the Cboe VVIX (the 30-day
  implied volatility of the VIX) is high against its own last year. Reach for it as a buy
  gate or re-entry filter beside the NATR regime, on the idea that uncertainty about
  volatility rises before realized volatility does. Free daily Cboe data; the published
  evidence prices option returns, not equity timing. Measured: every form lowered Calmar
  on TQQQ.
kind: algorithm
id: D9
family: Regime / implied volatility of volatility
roles: [entry_gate, regime_filter]
inputs: [vix_family, ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: rejected
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:vvix_stress, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [RK21, N5, V17, D10, D18]
evidence: published
influence_tier: marginal
influence_score: 33.5
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# VVIX Volatility-of-Volatility Gate

**Ledger ID D9** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Pauses the grid's buying, or blocks a calm re-entry, while the Cboe VVIX (the 30-day implied volatility of the VIX) is high against its own last year. Reach for it as a buy gate or re-entry filter beside the NATR regime, on the idea that uncertainty about volatility rises before realized volatility does. Free daily Cboe data; the published evidence prices option returns, not equity timing. Measured here, it hurt: on the TQQQ book the primary pause cost 2.3 points of CAGR for no drawdown gain (null rank 0.45), and the ratio and re-entry forms cost 15-19 points. The screen rated the information marginal (skill +34), with its edge on RSP and the broad indices rather than TQQQ. Rejected for this book.

## The rule

### As published

Huang, Schlag, Shaliastovich & Thimme (2019) treat the VIX and the VVIX, both
computed model-free from option prices, as two priced risks. The index form the
candidate list proposes:

```text
stress[t] = VVIX[t] > 80th percentile of VVIX[t-252 .. t-1]
decide at t's close; pause new grid buys on t+1
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| VVIX/VIX ratio | stress when VVIX/VIX is above its trailing median | the candidate list |
| Re-entry filter | after a regime exit, return to calm only while VVIX is below its median | the candidate list |
| Exit confirmation | VVIX above its 90th percentile confirms an NATR exit (a veto; not run: vetoes cost return here) | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Cboe VVIX and VIX closes | `vix_family` | the signal | Cboe closes, known after the close | present (`cboe_VVIX.csv`, `cboe_VIX.csv`, from 2006) | - |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A gate: it changes when the calm grid buys, never what it sells, so it shapes
inventory going into a decline. Paused sessions forgo cheap lots if the market turns
up, and avoid them if it keeps falling. As a re-entry filter it changes exposure
timing after a regime exit: later re-entry costs the first days of a rebound and saves
a second leg down. VVIX spikes with scheduled events and short shocks, so it is raised
often (601 of about 2,500 sessions at the 80th percentile).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Buy gate on the Daily Ultimate grid | `caution_by_date` from `vvix_stress` (this study's form p) | allowed | measured (engine) |
| Re-entry filter on the regime | `build_regime(..., reentry_ok=...)` (form b) | allowed | measured (engine) |
| Vote in the risk governor | a new `Signal` in `research/strategies/risk_governor.py` | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | no | measured (screen, primary form; null percentile TQQQ 16) | in scope |
| `index_etfs` | yes | measured (screen, primary form; null percentile QQQ 68, SPY 76, IWM 87, RSP 95) | in scope |
| `bond_etfs` | no | measured (screen, primary form; null percentile TLT 16) | in scope |
| `commodity_etfs` | no | measured (screen, primary form; null percentile GLD 4) | in scope |
| `individual_stocks` | inconclusive | measured (screen, primary form; null percentile AAPL 66) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Huang, Schlag, Shaliastovich & Thimme (2019)**, *JFQA* 54(6): volatility of volatility is a priced risk beyond volatility; the VIX and VVIX are only weakly related; both negatively predict delta-hedged index and VIX option payoffs. [checked: abstract]
* **Baltussen, van Bekkum & van der Grient (2018)**, *JFQA* 53(4): stocks with high vol-of-vol underperform by 8% a year, a cross-sectional effect. [checked: abstract]

### Against, and what it means here

* **The same abstract**: the predictability shown is of option returns, not of the index's own return. *For this project:* an equity-timing use is an extension, not a replication.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: the VVIX pause cost TQQQ 2.3 points of CAGR (Calmar -0.095, null rank 0.45); the VVIX/VIX pause and the re-entry filter cost 19.4 and 15.3 points. On RSP every form lowered Calmar (-0.01 to -0.09). Screen: marginal, skill +34.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/vvix-volatility-of-volatility-gate/](evals/vvix-volatility-of-volatility-gate/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **marginal** (suggested marginal), skill score +34 on the primary form; breadth 25%, harm breadth 38%, consistency across halves 44%, robust minimum skill -13; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | +34 | 25% | 16 | +19.9% (+35.5%) | -86.4% (-81.7%) | 95 | +8.6% (+9.8%) |
| a | -13 | 0% | 60 | +18.5% (+35.5%) | -79.1% (-81.7%) | 40 | +4.0% (+9.8%) |
| b | +74 | 62% | 60 | +13.7% (+35.5%) | -58.7% (-81.7%) | 99 | +6.1% (+9.8%) |

The judge: Primary (cash while VVIX > its trailing 80th percentile; exposure 0.78, 22-25 changes/yr): skill +34 (median null percentile 67), breadth 25% (RSP 95, IWM 87), SPY 76, QQQ 68, AAPL 66, harm breadth 38% (TQQQ 16, TLT 16, GLD 4). Consistency 44%: equity first halves (2007-2016) at 70-92, second halves QQQ 10, TQQQ 20, SPY 50. Variant a (VVIX/VIX ratio) -13; variant b (long only while VVIX < its trailing median, exposure 0.49) +73.5, breadth 62.5%, both halves at or above the 69th percentile on RSP, QQQ, SPY, IWM and AAPL. Its reasons: no move: skill +34 is just short of the moderate breadth gate; the harmed TQQQ row and the first-half concentration argue down, while variant b, which reads the same VVIX level, has consistent equity skill in both halves, so the information is not absent. They balance.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: pause: VVIX > 80th pct (252) | TQQQ | 601 | 45.89% | 30.21% | 1.519 | -12.46% | 24.45% | -2.34 | +0.32 | -0.095 | 0.45 of 20 |
| a: pause: VVIX/VIX > median (252) | TQQQ | 883 | 28.84% | 35.21% | 0.819 | -20.32% | 21.26% | -19.39 | +5.31 | -0.794 | - |
| b: re-entry only while VVIX < median (252) | TQQQ | 967 | 32.98% | 38.02% | 0.867 | -19.16% | 26.13% | -15.25 | +8.13 | -0.746 | - |
| p: pause: VVIX > 80th pct (252) | RSP | 601 | 5.34% | 21.27% | 0.251 | -10.21% | 2.14% | -0.18 | +0.25 | -0.012 | 0.45 of 20 |
| a: pause: VVIX/VIX > median (252) | RSP | 883 | 3.56% | 21.05% | 0.169 | -10.06% | 2.52% | -1.97 | +0.02 | -0.094 | - |
| b: re-entry only while VVIX < median (252) | RSP | 1279 | 4.23% | 20.96% | 0.202 | -10.16% | 1.17% | -1.29 | -0.07 | -0.061 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). 

## Influence ranking

**marginal**, skill score +34. Primary (cash while VVIX > its trailing 80th percentile; exposure 0.78, 22-25 changes/yr): skill +34 (median null percentile 67), breadth 25% (RSP 95, IWM 87), SPY 76, QQQ 68, AAPL 66, harm breadth 38% (TQQQ 16, TLT 16, GLD 4). Consistency 44%: equity first halves (2007-2016) at 70-92, second halves QQQ 10, TQQQ 20, SPY 50. Variant a (VVIX/VIX ratio) -13; variant b (long only while VVIX < its trailing median, exposure 0.49) +73.5, breadth 62.5%, both halves at or above the 69th percentile on RSP, QQQ, SPY, IWM and AAPL. Median vs buy-and-hold: CAGR -4.2pp, MaxDD +8.0pp; 80 of 120 corrections improved (+5.3%). RSP: MaxDD -40.0% vs -59.9% for -1.2pp CAGR (95th percentile). TQQQ: CAGR 19.9% vs 35.5%, MaxDD -86.4% vs -81.7% (16th percentile, below the null in both halves): the primary makes the project's instrument worse.

## Failure modes

1. **Event spikes.** VVIX jumps before scheduled FOMC and CPI prints that resolve without a decline; the pause then misses the rebound.
2. **A different index.** VVIX is built on S&P 500 options; Nasdaq-100 stress can lead or lag it.

## Related and equivalent algorithms

* RK21 (VIX-regime exposure): distinct, the level of implied volatility rather than its own volatility.
* N5 / V17 (the NATR regime): distinct; this gates the grid the regime runs.
* The risk governor's `vxn_hi` and `term_flat` signals: the measured outside-data gate (a 4-of-5 vote).

## Open questions

* Does VVIX add anything as a sixth vote in the risk governor, where single warnings have not helped alone?

## References

Each item says what was checked.

* Huang, D., Schlag, C., Shaliastovich, I., Thimme, J. (2019). "Volatility-of-Volatility Risk." *Journal of Financial and Quantitative Analysis* 54(6), 2423-2452. https://doi.org/10.1017/S0022109018001436. Abstract (Crossref).
* Baltussen, G., van Bekkum, S., van der Grient, B. (2018). "Unknown Unknowns: Uncertainty About Risk and Stock Returns." *JFQA* 53(4), 1615-1651. https://doi.org/10.1017/S0022109018000480. Abstract (Crossref).
