---
name: cross-sectional-return-dispersion-gate
title: "Cross-Sectional Return Dispersion Gate"
description: >-
  Pauses the grid's buying while the cross-sectional dispersion of nine sector ETFs' daily
  returns, averaged over 21 sessions, is high against its last year. Reach for it as a
  slow stress-state gate built only from free ETF closes. The published result predicts
  the value and momentum premiums, not the market. Measured: cut TQQQ's 2022 loss at a
  cost; fragile.
kind: algorithm
id: D11
family: Regime / cross-sectional dispersion
roles: [entry_gate, regime_filter]
inputs: [multi_asset_closes]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, sector_etfs]
project_fit: candidate
implemented: "research"
strategy_ids: []
code: [research.strategies.market_state_signals:cross_sectional_dispersion, research.strategies.market_state_screens:exposure, research.strategies.daily_ultimate_forms:DailyUltimateForms, tools/probe_market_state_signals.py]
related: [D4, RK102, C-MR1]
evidence: published
influence_tier: marginal
influence_score: 13.5
evaluated: "2026-12-05"
doc_status: evaluated
updated: "2026-12-05"
---
# Cross-Sectional Return Dispersion Gate

**Ledger ID D11** (§8D, from the [2026-12-05-volatility-round2-review](discovery/2026-12-05-volatility-round2-review/README.md) review) · researched and
evaluated 2026-12-05

## At a glance

Pauses the grid's buying while the cross-sectional dispersion of nine sector ETFs' daily returns, averaged over 21 sessions, is high against its last year. Reach for it as a slow stress-state gate built only from free ETF closes. The published result predicts the value and momentum premiums, not the market. Measured here, it trades return for drawdown and is fragile: the 21-session dispersion pause cut the TQQQ book's drawdown from 29.9% to 23.6% and its 2022 loss by 8.8 points (Calmar +0.26, null rank 0.90), but cost 4.1 points of CAGR (7.2 in 2017-2021); the 63-session pause, the paper's own window, cost 11.8 points with more drawdown, and on RSP every pause lowered Calmar. The screen: marginal (skill +14). A candidate only as one vote among others, not alone.

## The rule

### As published

Stivers & Sun (2010) measure the market's recent return dispersion across 100
size-by-book portfolios (a 3-month average). The candidate list's form on sector ETFs:

```text
RD[t]   = cross-sectional std of the nine sector ETFs' log returns on t
CSRD[t] = mean of RD over the last 21 sessions
pause new grid buys on t+1 while CSRD[t] > 80th percentile of CSRD[t-252 .. t-1]
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| 63-session CSRD | the 3-month average of the paper | Stivers & Sun |
| Wider step | buy step x1.25 instead of a pause | the candidate list |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Sector ETF closes (XLK XLF XLV XLE XLI XLY XLP XLU XLB) | `multi_asset_closes` | the signal | known at the close | present (`data/external/yahoo_XL*.csv`, from 1998) | - |
| The traded fund's own daily bars | `ohlcv_daily` | the NATR regime the form modifies | the regime reads the previous close | present (warehouse) | - |

Every input the forms tested here need is in the repository; nothing was fetched.

## How it influences the outcome

A gate on the calm grid: high dispersion pauses buying (or spaces it out), so less
inventory is built while sectors move apart. Dispersion rises in stress and in sector
rotations alike; the second costs buys in rising markets.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Buy gate | `caution_by_date` from `cross_sectional_dispersion` | allowed | measured (engine) |
| Spacing widener | `step_mult_by_date` | allowed | measured (engine) |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | inconclusive | measured (screen, primary form; null percentile TQQQ 52) | in scope |
| `index_etfs` | yes | measured (screen, primary form; null percentile QQQ 44, SPY 38, IWM 74, RSP 90) | in scope |
| `bond_etfs` | no | measured (screen, primary form; null percentile TLT 12) | in scope |
| `commodity_etfs` | inconclusive | measured (screen, primary form; null percentile GLD 68) | in scope |
| `individual_stocks` | inconclusive | measured (screen, primary form; null percentile AAPL 62) | in scope |
| `sector_etfs` | by mechanism | mechanism (not screened) | in scope |
| `options`, `futures`, `volatility_etps` | not traded | the signal reads option-derived or outside series as information only | out of scope as instruments |

## Evidence

### For

* **Stivers & Sun (2010)**, *JFQA* 45(4): the market's recent return dispersion is positively related to the next value premium and negatively to the next momentum premium, beyond macro state variables; a leading countercyclical state variable. [checked: abstract]

### Against, and what it means here

* **Avramov, Cheng & Hameed (2016)**, *JFQA* 51(6): market illiquidity competes with dispersion in predicting momentum payoffs. [checked: secondary]
* *For this project:* the paper does not predict the market's return; a market buy pause is an extension.

### What this repository has measured

* **Market-state study, 2026-12-05** ([docs/research/market-state-signals.md](../research/market-state-signals.md)):
  Engine: pause while 21-session CSRD is above its 80th percentile: TQQQ CAGR -4.06 points, drawdown -6.30, Calmar +0.259, 2022 +8.8 points, null rank 0.90; 63-session CSRD -11.81 points, drawdown +3.66; a wider step instead: -0.33. RSP: -1.57 points (Calmar -0.073, null rank 0.25). Screen: marginal, skill +14.

## Evaluation

The candidate was measured twice: as a **screen** (its information as an exposure on
daily closes, against an exposure-matched null; [evals/cross-sectional-return-dispersion-gate/](evals/cross-sectional-return-dispersion-gate/)) and in
the **engine study** (its forms on the Daily Ultimate book, TQQQ and RSP, real engine,
causal intrabar fills and slippage, 2017 onward; [market-state-signals.md](../research/market-state-signals.md)).
The engine result is the one that decides; the screen ranks the information.

### Screen

Judged tier **marginal** (suggested marginal), skill score +14 on the primary form; breadth 12%, harm breadth 12%, consistency across halves 75%, robust minimum skill +14; causality audit passed.

| Form | Skill | Breadth | TQQQ null pct | TQQQ CAGR (B&H) | TQQQ max DD (B&H) | RSP null pct | RSP CAGR (B&H) |
|---|---:|---:|---:|---:|---:|---:|---:|
| p | +14 | 12% | 52 | +26.9% (+37.1%) | -82.1% (-81.7%) | 90 | +8.1% (+10.3%) |
| a | +40 | 38% | 48 | +24.0% (+36.3%) | -72.3% (-81.7%) | 98 | +8.4% (+10.5%) |

The judge: Primary (cash while the 21-session CSRD of nine sector ETFs > its trailing 80th percentile; exposure 0.75): skill +13.5 (median percentile 57), breadth 12.5% (RSP 90), IWM 74, GLD 68, AAPL 62, TQQQ 52, QQQ 44, SPY 38, TLT 12. Consistency 75%, uplift +0.012. The 63-session variant is stronger: +40, breadth 37.5% (RSP 98, GLD 91, IWM 89). Its reasons: no move: skill just above the marginal line, robust across both sets (min +13.5), no validity concern beyond modest activity.

### Engine study

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: pause: CSRD(21) > 80th pct | TQQQ | 703 | 44.17% | 23.59% | 1.872 | -3.46% | 24.58% | -4.06 | -6.30 | +0.259 | 0.90 of 20 |
| a: pause: CSRD(63) > 80th pct | TQQQ | 764 | 36.42% | 33.55% | 1.085 | -4.63% | 18.21% | -11.81 | +3.66 | -0.528 | - |
| b: step x1.25: CSRD(21) > 80th pct | TQQQ | 703 | 47.90% | 29.90% | 1.602 | -12.24% | 25.83% | -0.33 | +0.00 | -0.011 | - |
| p: pause: CSRD(21) > 80th pct | RSP | 703 | 3.95% | 20.87% | 0.189 | -10.20% | 0.21% | -1.57 | -0.15 | -0.073 | 0.25 of 20 |
| a: pause: CSRD(63) > 80th pct | RSP | 764 | 4.36% | 21.80% | 0.200 | -10.94% | 1.18% | -1.16 | +0.77 | -0.063 | - |
| b: step x1.25: CSRD(21) > 80th pct | RSP | 703 | 5.59% | 21.01% | 0.266 | -10.22% | 2.50% | +0.07 | -0.02 | +0.004 | - |

ΔCAGR, ΔMax DD and ΔCalmar are against the plain book on the same fund. Null rank: the
share of 20 time-shifted copies of the primary signal whose Calmar the real one beats
(0.5 is the null's median). The 21-session pause flags 703 sessions, 149 of them calm.

## Influence ranking

**marginal**, skill score +14. Primary (cash while the 21-session CSRD of nine sector ETFs > its trailing 80th percentile; exposure 0.75): skill +13.5 (median percentile 57), breadth 12.5% (RSP 90), IWM 74, GLD 68, AAPL 62, TQQQ 52, QQQ 44, SPY 38, TLT 12. Consistency 75%, uplift +0.012. The 63-session variant is stronger: +40, breadth 37.5% (RSP 98, GLD 91, IWM 89). Median vs buy-and-hold: CAGR -2.6pp, MaxDD +3.1pp; 80 of 124 corrections improved (+6.5%). RSP: MaxDD -38.5% vs -59.9% for -2.2pp CAGR (90th percentile). TQQQ: CAGR 26.9% vs 37.1%, MaxDD -82.1% vs -81.7% (52nd percentile): no drawdown benefit on the project's instrument.

## Failure modes

1. **Rotation, not stress.** sector rotations (2021's value-growth swings) raise dispersion in rising markets.

## Related and equivalent algorithms

* D4 (absorption ratio): a sector-correlation regime from the same ETFs; distinct statistic.
* The risk governor's `cor1m_hi` (implied correlation): the option-implied cousin.

## Open questions

* Is dispersion informative when NATR is calm, the only state where the gate acts?

## References

Each item says what was checked.

* Stivers, C., Sun, L. (2010). "Cross-Sectional Return Dispersion and Time Variation in Value and Momentum Premiums." *JFQA* 45(4), 987-1014. https://doi.org/10.1017/S0022109010000384. Abstract (Crossref).
* Avramov, D., Cheng, S., Hameed, A. (2016). "Time-Varying Liquidity and Momentum Profits." *JFQA* 51(6), 1897-1923. Secondary.
