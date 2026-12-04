---
name: connors-rsi-2-mean-reversion
title: Connors RSI-2 Mean Reversion
description: >-
  Buy when the 2-period RSI is deeply oversold (below ~10) while price is above its 200-day
  average, sell on a bounce (close above a short average). The best-known short-term
  mean-reversion rule for index ETFs; long-only, no stops, aligned with the grid's dip buying.
  Reach for it as a buy gate or lot boost on the grid. Its published evidence is in-sample, and
  on RSP standalone it reached Calmar of at most 0.51 and was rejected. Not built. Needs daily
  closes.
kind: algorithm
id: RK146
rank: 146
family: Mean reversion / short-term
roles: [entry_gate, sizer, signal]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, sector_etfs, individual_stocks]
project_fit: worth_testing
implemented: "no"
strategy_ids: []
code: []
related: [RK160, RK147, RK161, RK115, X4, C-MR1]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Connors RSI-2 Mean Reversion

**Ledger ID RK146** · rank 146 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Buy when the 2-period RSI is deeply oversold while price is above its 200-day average, and sell on a
bounce. It is the best-known short-term mean-reversion rule for index ETFs (Connors & Alvarez 2008). The
original tests (1995–2007) apply no out-of-sample split or data-mining correction; informal SPY
replications report high win rates and drawdowns near a third. It needs daily closes. No code exists in the
repository; Ultimate-RSP's experiment A2 tested RSI(2) among 54 mean-reversion rules in a scratchpad shell
and found Calmar at most 0.51 standalone (rejected for RSP). It is listed as an open entry lead for TQQQ in
`docs/research/README.md`. Verdict: worth testing as a buy gate or lot boost on the TQQQ grid, where it
aligns with dip buying; the caveat is in-sample evidence.

## The rule

### As published (Connors & Alvarez 2008)

```
RSI2_t = 2-period Wilder RSI of daily closes
entry: close > SMA(200) and RSI2 < 10 (variants: < 5, cumulative RSI2 over 2 days < 35)
exit:  close > SMA(5) (or RSI2 > 70)
act at the close or next open
grid form (here): allow (or enlarge) grid buys only while RSI2 < threshold in an uptrend
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Cumulative RSI | sum of RSI2 over 2–3 days | Connors & Alvarez 2008 |
| IBS, N-day lows | other short-term oversold measures | A2's family |
| RSI(14) oversold | slower RSI | RK160 |
| Z-score / Bollinger | band-based oversold | RK147, RK161 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | RSI2, SMA(200) (required) | completed sessions | present | — |
| The market's closes | `benchmark_closes` | RSI on QQQ for TQQQ (optional, L15) | as above | present | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`) or lot size (`sizer`); standalone a long-or-cash `signal`
  with 10–30% time in market (A2).
* **With the grid:** concentrates buying in short-term oversold moments inside uptrends; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | an `rsi2` gate in `signal_library.py` → `rk146_rsi2` | allowed | not built |
| Lot boost when oversold | a sizer component | allowed | not built |
| Standalone long-or-cash | `algo_eval` adapter | allowed | not built; A2 rejected it on RSP |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | in-sample yes; RSP no | published (Connors & Alvarez, in-sample); measured (A2) | in scope |
| `leveraged_etfs` | unknown | mechanism (short-horizon reversal) | in scope |
| `sector_etfs`, `individual_stocks` | practitioner use | practitioner | in scope |

## Evidence

### For

* **Connors & Alvarez (2008)**: daily stocks and indices 1995–2007. (Reviewed via CXO Advisory: no
  data-mining correction, no out-of-sample test.)
* Informal SPY backtests: about 75% winners, 0.5% a trade, drawdowns near 34%. (In-sample, informal.)

### Against, and what it means here

* Win rates hide the size of losing trades; on a 3× ETF a stopless dip buy can wait through a long
  decline, as the grid does.

### What this repository has measured

* **Ultimate-RSP A2** (scratchpad shell, code not in the repository): RSI(2), IBS, N-day lows and other
  mean-reversion rules reached Calmar ≤ 0.51 standalone on RSP, 10–30% time in market; rejected
  ([ultimate-rsp.md](../research/ultimate-rsp.md)).

## Evaluation

Not evaluated in the harness; needs an adapter (no data gap). Pre-register `exposure` mode, published rule
(SMA200 filter, RSI2 < 10, exit above SMA5), then RSI2 < 5, on the core spread with TQQQ's signal from QQQ.
A study, if earned: `rk146_rsi2` as a gate on the TQQQ grid.

## Influence ranking

Unrated.

## Failure modes

1. **Long declines** with repeated oversold readings.
2. **Data mining** in the published thresholds.

## Related and equivalent algorithms

* [RSI Oversold/Overbought Reversion](rsi-oversold-overbought-reversion.md) (RK160),
  [Moving-Average Z-Score Reversion](moving-average-z-score-reversion.md) (RK147),
  [Bollinger Band Mean Reversion](bollinger-band-mean-reversion.md) (RK161): oversold relatives.
* [EMA Pullback Continuation](ema-pullback-continuation.md) (RK115).
* X4 (capitulation-bounce entries), C-MR1 (short-term reversal as liquidity provision).

## Open questions

* Does RSI-2 add anything on TQQQ that the grid's own pullback buying and the reversal lots do not?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Connors, L., Alvarez, C. (2008). *Short Term Trading Strategies That Work*. TradingMarkets. Reviewed via
  CXO Advisory.
* This repository: [ultimate-rsp.md](../research/ultimate-rsp.md) (A2).
