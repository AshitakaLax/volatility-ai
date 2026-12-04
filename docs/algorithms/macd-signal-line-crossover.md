---
name: macd-signal-line-crossover
title: MACD Signal-Line Crossover
description: >-
  Long while the 12/26-period EMA difference (MACD) is above its 9-period EMA (the signal
  line), out otherwise (Appel). Built as `--regime macd` and as `catalog_exposure:macd`, and
  measured as a causal regime gating the TQQQ grid: CAGR/max DD 0.12–0.26 against 1.30–1.40
  for the NATR volatility regime, because trend switches sell near lows and buy back near
  highs. Reach for it only as a feature or tie-breaker, not as a regime. Needs daily closes.
kind: algorithm
id: RK46
rank: 46
family: Trend / oscillator
roles: [regime_filter, signal, entry_gate]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, futures, fx, crypto]
project_fit: rejected
implemented: "yes"
strategy_ids: [catalog_exposure:macd]
code: [research.strategies.trend_regimes:macd_risk_on, research.catalog.je_suis_tm:macd_crossover]
related: [Q1, RK62, RK1, RK17, RK64]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# MACD Signal-Line Crossover

**Ledger ID RK46** · rank 46 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

MACD is the gap between a 12- and a 26-period EMA; its signal line is a 9-period EMA of that gap.
Long when MACD crosses above the signal line, out (or short) when below, sometimes only when MACD is
above zero. Gerald Appel created it in the 1970s; academic tests find its profitability depends on
market and parameters. It needs only daily closes. This project built it as a causal regime
(`trend_regimes.macd_risk_on`, `--regime macd`; also `catalog_exposure:macd`) and measured it on
the TQQQ grid: CAGR/max DD 0.12–0.26 against 1.30–1.40 for the NATR regime (L1), one of the weaker
regimes tried. Verdict: rejected as a regime; the caveat is the general one for direction regimes:
they sell near lows and re-enter near highs, and every risk-off flip liquidates grid lots.

## The rule

### As practised (Appel)

```
macd = EMA(close, 12) - EMA(close, 26); signal = EMA(macd, 9)
risk-on while macd > signal (optional: and macd > 0); act at the next session
```

Here: `trend_regimes.macd_risk_on(daily, fast=12, slow=26, signal=9)`, lagged one session by
`risk_on_by_date`; `je_suis_tm.macd_crossover` is quant-trading's version (Q1).

### Variants

| Variant | What changes | Source |
|---|---|---|
| 12/26/0 | MACD above zero (no signal line) | a dual-EMA crossover (RK62) |
| Appel's 8/17/9 buys, 12/25/9 sells | asymmetric parameters | one paper's account |
| Filtered MACD | extra confirmation filters | *JRFM* 2021 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | the EMAs (required) | after the close; act next session | present | — |
| The market's closes | `benchmark_closes` | MACD on QQQ for TQQQ (optional) | as above | present | — |

## How it influences the outcome

* **Channel:** whole-book exposure (`regime_filter`); as a gate, buy permission.
* **Return / drawdown:** on the TQQQ grid it cut return far more than drawdown (L1).
* **With the grid:** every risk-off flip liquidates lots through the regime exit (N10's debounce
  exists for this).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Regime for the TQQQ grid | `python -m tools.leverage_stepdown --regime macd` | allowed | built, measured: rejected |
| Long-or-cash exposure book | `catalog_exposure`, `catalog_signal: macd` | allowed | built, unmeasured |
| Feature in a learned model | `research/ml/` features | allowed | possible; unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `individual_stocks` | mixed | published (Italian stocks; Nikkei futures studies) | in scope |
| `leveraged_etfs` | poorly as a grid regime | measured (L1) | in scope |
| `futures`, `fx`, `crypto` | mixed | practitioner | out of scope |

## Evidence

### For

* Origin with Appel in the 1970s; 12/26/9 is a convention. (Summaries.)
* On Italian stocks a 12/26/0 variant beat buy-and-hold; a simulation of 19,456 MACD models on
  Nikkei 225 futures (*JRFM* 2021) found filters helped mostly for optimised parameters.
  (Summaries.)

### Against, and what it means here

* A transformation of price, not independent information (the CSV's caveat); lags turns; whipsaws.
* *For this project:* measured and lost to the volatility regime.

### What this repository has measured

* **Causal regime gating the TQQQ grid:** CAGR/max DD 0.12–0.26 against NATR's 1.30–1.40
  ([ultimate-algorithm.md](../research/ultimate-algorithm.md) L1).
* plan.md's TA-Lib regime sweep (V15) also included MACD; those runs carry the same-session
  lookahead.

## Evaluation

Not screened with the isolated harness; the engine measurement above is the result to quote. A
screen would add `exposure` mode on the core spread for comparability with other trend rules.

## Influence ranking

Unrated (engine-measured as a weak regime).

## Failure modes

1. **Whipsaw** in ranges; **lag** at turns.
2. **Liquidation cost** on the grid at every flip.

## Related and equivalent algorithms

* [Dual Moving-Average Crossover](dual-moving-average-crossover.md) (RK62): MACD > 0 is an EMA
  crossover.
* [Time-Series Momentum](time-series-momentum-tsmom.md) (RK1): the same linear-filter family.
* [Triple EMA Ribbon](triple-ema-moving-average-ribbon.md) (RK64).
* Q1 (quant-trading's MACD oscillator).

## Open questions

* Any use as a tie-breaker inside the turbulent regime?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Appel, G. Attribution and parameter history via secondary sources.
* "Filtering rules for MACD" on Nikkei 225 futures, *Journal of Risk and Financial Management*
  14(1), 2021 (<https://doi.org/10.3390/jrfm14010037>). Summary.
* This repository: `research/strategies/trend_regimes.py`, `research/catalog/je_suis_tm.py`,
  [ultimate-algorithm.md](../research/ultimate-algorithm.md).
