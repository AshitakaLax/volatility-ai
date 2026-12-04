---
name: parabolic-sar-trend-stop
title: Parabolic SAR Trend / Stop
description: >-
  Wilder's accelerating trailing level (acceleration 0.02 per new extreme, capped at 0.20)
  that reverses when price crosses it. Built as a regime (`--regime psar`) and measured as the
  second-worst of six on the TQQQ grid (CAGR/max DD 0.06–0.17 against NATR's 1.30–1.40); as a
  stop it is excluded. Reach for its profit-only exit, which sells only lots the no-loss guard
  permits once the trend flips, unmeasured. Needs daily OHLC bars.
kind: algorithm
id: RK70
rank: 70
family: Trend / trailing stop
roles: [exit_rule, regime_filter, signal]
inputs: [ohlcv_daily, portfolio_state]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, futures, fx, crypto]
project_fit: candidate
implemented: "yes"
strategy_ids: [catalog_exposure:psar]
code: [research.strategies.trend_regimes:psar_risk_on, research.strategies.grid_lifecycle:psar_profit_exits]
related: [Q8, RK38, RK44, RK55, V10]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Parabolic SAR Trend / Stop

**Ledger ID RK70** · rank 70 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Wilder's Parabolic Stop-and-Reverse places a trailing level below price in an uptrend that accelerates
toward price as the trend extends; when price crosses it, the system reverses. It is one of the most
popular retail indicators (#13 retail advantage) and needs only daily OHLC bars. This project built it
three ways: a regime (`trend_regimes.psar_risk_on`, `--regime psar`), an exposure book
(`catalog_exposure:psar`) and a profit-only exit (`grid_lifecycle.psar_profit_exits`, which sells only
lots the no-loss guard permits when the latest session flips to falling). As a causal regime gating the
TQQQ grid it measured CAGR/max DD 0.06–0.17 against NATR's 1.30–1.40 (L1), second-worst of six.
Verdict: candidate only as the profit-only exit; the regime is settled.

## The rule

### As published (Wilder 1978)

```
in an uptrend: SAR(t+1) = SAR(t) + AF x (EP - SAR(t)); EP = highest high of the trend
AF starts at 0.02, +0.02 at each new EP, max 0.20; SAR may not exceed the prior two lows
when low < SAR: reverse (SAR = EP, AF reset); mirror for a downtrend
regime (this project): risk-on in the rising phase, applied next session
exit (this project): when the latest session flips to falling, sell only lots the no-loss guard permits
```

The implementation agrees with TA-Lib's SAR on the trend side on more than 95% of sessions (tested;
ledger Q8).

### Variants

| Variant | What changes | Source |
|---|---|---|
| Chandelier exit | ATR trail from the high | RK38 |
| Supertrend | ATR bands from the midpoint | RK44 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily OHLC | `ohlcv_daily` | SAR (required) | completed sessions | present | — |
| The book's lots | `portfolio_state` | the profit-only exit | at the decision bar | present | — |

## How it influences the outcome

* **Channel:** exit timing (`exit_rule`); as a regime, whole-book exposure.
* **Return / drawdown:** as a regime it sold near lows and re-entered near highs (L1); as a profit-only
  exit it ends lots' holding at the trend's turn, never below cost.
* **With the no-loss guard:** the exit routes through the guard; the regime liquidates through
  `allow_signal_exit`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Regime for the TQQQ grid | `python -m tools.leverage_stepdown --regime psar` | allowed | built, measured: lost |
| Profit-only exit | `grid_lifecycle.psar_profit_exits` | allowed | research code, unmeasured |
| Long-or-cash exposure book | `catalog_exposure`, `catalog_signal: psar` | allowed | built, unmeasured |
| Stop-and-reverse | — | excluded | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | poorly as a regime | measured (L1) | in scope |
| other trending classes | practitioner use | practitioner | futures/fx/crypto out of scope |

## Evidence

### For

* **Wilder (1978)**: origin and parameters. (Secondary sources.)

### Against, and what it means here

* **No academic study found**; Park & Irwin (2007) applies generally.
* Reverses too often in ranges; exits early in volatile intact trends; gaps fill below the stop.

### What this repository has measured

* Causal regime on the TQQQ grid: 0.06–0.17 CAGR/max DD vs NATR's 1.30–1.40
  ([ultimate-algorithm.md](../research/ultimate-algorithm.md) L1).

## Evaluation

The regime is engine-measured. The exit has no standalone analogue; test it as a sell policy against
`fixed_target` and `trailing` on the champion's buy.

## Influence ranking

Unrated (engine-measured as a weak regime).

## Failure modes

1. **Whipsaw** in ranges.
2. **Early exit** in volatile trends.

## Related and equivalent algorithms

* [Chandelier Exit](chandelier-exit-trend-following.md) (RK38), [Supertrend](supertrend-atr-band-trend-following.md)
  (RK44): trailing-level relatives.
* [ADX-Filtered Trend Following](adx-filtered-trend-following.md) (RK55): Wilder's strength filter.
* Q8, V10 (trailing target).

## Open questions

* Does the profit-only PSAR exit beat the fixed target on the grid?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Wilder, J. W. (1978). *New Concepts in Technical Trading Systems*. Secondary descriptions.
* Park, C.-H., Irwin, S. H. (2007). *Journal of Economic Surveys* 21(4), 786–826. Abstract.
* This repository: `research/strategies/trend_regimes.py`, `research/strategies/grid_lifecycle.py`,
  `research/catalog/je_suis_tm.py`, [ultimate-algorithm.md](../research/ultimate-algorithm.md) (L1).
