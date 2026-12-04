---
name: supertrend-atr-band-trend-following
title: Supertrend ATR-Band Trend Following
description: >-
  A ratcheting band at the bar midpoint ± k × ATR (commonly 3 × ATR(10)); the trend flips when
  the close crosses the active band. Reach for it as a long-or-cash regime or a grid buy gate
  (`rk44_supertrend`, `catalog_exposure:supertrend`), expecting it to behave like Parabolic
  SAR, which measured poorly as a regime on the TQQQ grid. No peer-reviewed evaluation exists;
  ATR widening delays re-entry after a crash bottom. Needs daily OHLC bars.
kind: algorithm
id: RK44
rank: 44
family: Trend / trailing band
roles: [regime_filter, entry_gate, signal]
inputs: [ohlcv_daily, realized_volatility]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, crypto, futures]
project_fit: candidate
implemented: "yes"
strategy_ids: [rk44_supertrend, catalog_exposure:supertrend]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:SupertrendGate, research.catalog.technical_ml:supertrend, research.catalog.technical_ml:atr]
related: [RK70, RK38, Q8, RK67, RK43]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Supertrend ATR-Band Trend Following

**Ledger ID RK44** · rank 44 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Draw a band at the bar's midpoint plus and minus a multiple of ATR (commonly 3 × ATR(10)); the band
ratchets with price, and the trend flips when the close crosses the active band. It is a
volatility-scaled trailing level, close in spirit to Parabolic SAR and the chandelier exit,
credited to Olivier Seban and ubiquitous in retail charting; no peer-reviewed evaluation was found.
It needs daily OHLC bars. It is built twice, both unmeasured: the grid buy gate `rk44_supertrend`
(`LibrarySizing` with `signal_library.SupertrendGate`) and the exposure book
`catalog_exposure:supertrend`. Verdict: candidate; expect PSAR's result, which as a causal regime
gating the TQQQ grid measured 0.06–0.17 CAGR/max DD against NATR's 1.30–1.40 (L1).

## The rule

### As practised (Seban; TradingView)

```
mid = (high + low) / 2
upper = mid + k x ATR(n); lower = mid - k x ATR(n)                       # common: n = 10, k = 3 (also 7/3)
final lower band ratchets up while in an uptrend; final upper band ratchets down in a downtrend
trend = up when close > final upper band; down when close < final lower band
```

Here: `technical_ml.supertrend(n=10, mult=3.0)`; as a gate the grid may buy only while the trend is
up; as an exposure book the fund is held fully while up.

### Variants

| Variant | What changes | Source |
|---|---|---|
| 7 / 3 defaults | shorter ATR | platform defaults |
| Chandelier | trail from the highest high | RK38 |
| Parabolic SAR | accelerating trail | RK70, Q8 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily OHLC | `ohlcv_daily` | bands (required) | completed sessions; act next session | present | — |
| ATR | `realized_volatility` | band width | completed sessions | present (computed) | — |
| The market's bars | `benchmark_closes` | the band on QQQ for TQQQ (optional, L15) | as above | present | — |

## How it influences the outcome

* **Channel:** whole-book exposure (`regime_filter`), buy permission (`entry_gate`).
* **Return / drawdown:** exits trends after a k × ATR reversal; whipsaws in ranges; ATR widening
  after a spike delays re-entry after a bottom.
* **With the grid:** as a gate it only pauses buying; as an exposure book "down" sells through a
  signal exit.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk44_supertrend`, `signal_params: "n=10,mult=3"` | allowed | built, unmeasured |
| Buy policy in composition | `composed` with `buy: rk44_supertrend` | allowed | built, unmeasured |
| Long-or-cash exposure book | `catalog_exposure`, `catalog_signal: supertrend` | allowed | built, unmeasured |
| Stop-and-reverse | — | excluded | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `leveraged_etfs`, `individual_stocks` | unknown | mechanism (trend persistence) | in scope |
| `crypto`, `futures` | unknown | mechanism; popular there | out of scope |

## Evidence

### For

* Attribution to Olivier Seban (TradingView's documentation); later coded for MetaTrader by Jason
  Robinson. (Summaries.) His book *Tout le monde mérite d'être riche* exists, but no source
  confirms it describes Supertrend.
* The general record of technical rules (Park & Irwin 2007: 56 of 95 modern studies positive,
  most exposed to data snooping). (Abstract.)

### Against, and what it means here

* **No academic study found**; vendor backtests are not evidence.
* Whipsaw in ranges; defaults differ by platform.
* *For this project:* trailing-level direction regimes measured poorly (L1).

### What this repository has measured

Nothing on Supertrend. PSAR, its closest relative, measured 0.06–0.17 CAGR/max DD as a regime (L1).

## Evaluation

Not evaluated yet; data present. Pre-register `exposure` mode, decision = 1 while the trend is up,
10/3 (common) and 7/3, on the core spread, TQQQ also from QQQ's bands; the engine test is
`rk44_supertrend` against `hf_entry_gated` with `signal: off`.

## Influence ranking

Unrated.

## Failure modes

1. **Whipsaw** near the band in ranges.
2. **Late re-entry** after crashes as ATR stays wide.

## Related and equivalent algorithms

* [Parabolic SAR Trend Stop](parabolic-sar-trend-stop.md) (RK70): near-equivalent trailing level.
* [Chandelier Exit](chandelier-exit-trend-following.md) (RK38): the same ATR trail as an exit.
* [ATR-Based Position Sizing](atr-based-position-sizing.md) (RK67), [Donchian](donchian-turtle-channel-breakout.md)
  (RK43).

## Open questions

* Is it any different from PSAR as a regime once both are causal?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* TradingView support documentation (Supertrend; attribution to Olivier Seban) and practitioner
  descriptions found by search. No primary publication by Seban located.
* Seban, O. *Tout le monde mérite d'être riche* (Dunod). Link to Supertrend unconfirmed.
* Park, C.-H., Irwin, S. H. (2007). *Journal of Economic Surveys* 21(4), 786–826. Abstract.
