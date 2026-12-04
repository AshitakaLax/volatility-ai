---
name: heikin-ashi-trend-filter
title: Heikin-Ashi Trend Filter
description: >-
  Smoothed synthetic candles (close = OHLC average, open = midpoint of the previous synthetic
  candle); runs of one colour mark a trend. Built as `--regime heikin_ashi` and
  `catalog_exposure:heikin_ashi`, and measured as the worst of six regimes gating the TQQQ grid
  (CAGR/max DD −0.09–0.11 against NATR's 1.30–1.40). Synthetic prices are not fill prices.
  Nothing further to build. Needs daily OHLC bars.
kind: algorithm
id: RK71
rank: 71
family: Trend / candlestick smoothing
roles: [regime_filter, signal]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, crypto, fx]
project_fit: rejected
implemented: "yes"
strategy_ids: [catalog_exposure:heikin_ashi]
code: [research.strategies.trend_regimes:heikin_ashi_risk_on]
related: [Q3, RK46, RK70, RK62]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Heikin-Ashi Trend Filter

**Ledger ID RK71** · rank 71 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Heikin-Ashi ("average bar") candles replace each bar with a smoothed synthetic one: the close is the
bar's OHLC average and the open is the midpoint of the previous synthetic candle. Runs of same-coloured
candles mark a trend; a colour change marks a possible turn. Dan Valcu introduced it to Western traders
in 2004; no academic study was found. It needs daily OHLC bars. It is built as
`trend_regimes.heikin_ashi_risk_on` (`--regime heikin_ashi`) and `catalog_exposure:heikin_ashi`, and as a
causal regime gating the TQQQ grid it measured CAGR/max DD −0.09–0.11, the worst of six, against NATR's
1.30–1.40 (L1). Verdict: rejected; the caveat for anyone revisiting it is that an HA price is not a fill
price, and filling at HA_close is lookahead.

## The rule

### As published (Valcu 2004)

```
HA_close = (open + high + low + close) / 4
HA_open  = (HA_open[t-1] + HA_close[t-1]) / 2
HA_high  = max(high, HA_open, HA_close); HA_low = min(low, HA_open, HA_close)
regime (this project): risk-on after `confirm` consecutive bullish HA candles, off after as many bearish
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Confirmation count | require N candles of a colour | `confirm` parameter |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily OHLC | `ohlcv_daily` | the candles (required) | completed sessions; act next session | present | — |

## How it influences the outcome

* **Channel:** whole-book exposure (`regime_filter`).
* **Return / drawdown:** lagged colour changes sold near lows and bought near highs on the TQQQ grid
  (L1).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Regime for the grid | `python -m tools.leverage_stepdown --regime heikin_ashi` | allowed | built, measured: rejected |
| Exposure book | `catalog_exposure`, `catalog_signal: heikin_ashi` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | no, as a grid regime | measured (L1) | in scope |
| others | practitioner use | practitioner | crypto/fx out of scope |

## Evidence

### For

* **Valcu (2004)**, *Technical Analysis of Stocks & Commodities* 22(2): the formulas. (Secondary
  sources.)

### Against, and what it means here

* **No academic study found.**
* Synthetic candles are not fills (the CSV's caveat); smoothing adds lag.

### What this repository has measured

* Causal regime on the TQQQ grid: −0.09–0.11 CAGR/max DD, worst of six
  ([ultimate-algorithm.md](../research/ultimate-algorithm.md) L1).

## Evaluation

Engine-measured; no isolated screen needed for the verdict.

## Influence ranking

Unrated (engine-measured as the weakest regime).

## Failure modes

1. **Lag** at turns.
2. **Fill fiction** if a backtest trades at HA prices.

## Related and equivalent algorithms

* [MACD](macd-signal-line-crossover.md) (RK46), [Parabolic SAR](parabolic-sar-trend-stop.md) (RK70),
  [Dual MA Crossover](dual-moving-average-crossover.md) (RK62): the other measured or built direction
  regimes.
* Q3 (quant-trading's Heikin-Ashi).

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Valcu, D. (2004). "Using the Heikin-Ashi Technique." *Technical Analysis of Stocks & Commodities*
  22(2). Formulas via secondary sources.
* This repository: `research/strategies/trend_regimes.py`, `research/catalog/je_suis_tm.py`,
  [ultimate-algorithm.md](../research/ultimate-algorithm.md) (L1).
