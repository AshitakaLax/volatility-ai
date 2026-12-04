---
name: vpin-flow-toxicity-filter
title: VPIN Flow-Toxicity Filter
description: >-
  Estimate order-flow toxicity from the imbalance of buy- and sell-classified volume in
  equal-volume buckets (VPIN) and pause liquidity provision when it is high. Built from bars as
  a grid buy gate (`rk247_vpin`), but its predictive value is disputed: critics found it peaked
  after the 2010 flash crash and adds nothing once volume and volatility are controlled for,
  which the champion already uses. Low priority. Needs minute bars with volume (ticks as
  published).
kind: algorithm
id: RK247
rank: 247
family: Microstructure / toxicity
roles: [entry_gate, risk_overlay, forecaster]
inputs: [ohlcv_intraday, trades_tick]
timeframe: intraday
asset_classes: [futures, index_etfs, leveraged_etfs, individual_stocks]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk247_vpin]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:VpinGate, research.strategies.microstructure:vpin]
related: [C-MM4, RK253, RK59, RK243]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# VPIN Flow-Toxicity Filter

**Ledger ID RK247** · rank 247 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

VPIN estimates order-flow toxicity, the risk that liquidity providers trade with better-informed
counterparties, from the imbalance between buy- and sell-classified volume in equal-volume buckets. Easley,
López de Prado & O'Hara (2012) proposed it as a warning of toxicity-induced volatility; Andersen &
Bondarenko (2014) found it peaked after the 2010 flash crash and adds nothing once volume and volatility are
controlled for. It needs minute bars with volume (bulk volume classification), present; ticks as published
are not. It is built as the grid gate `rk247_vpin` (`VpinGate` over `microstructure.vpin`, C-MM4),
unmeasured. Verdict: reference only; its content duplicates the volume and volatility levers the champion
already has (V7, V8, the NATR regime).

## The rule

### As published (Easley, López de Prado & O'Hara 2012)

```text
split volume into buckets of V shares; within each, buy share = Phi(dp / sigma) (bulk volume classification)
VPIN = mean over the last n buckets of |V_buy - V_sell| / V; flag toxicity above a percentile
gate here: pause grid buys while VPIN is above its trailing percentile
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Volume-clock imbalance | trade on imbalance direction | RK253 |
| Amihud / Kyle lambda | price impact per volume | RK59 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Minute bars with volume | `ohlcv_intraday` | BVC and buckets (required here) | completed bars | present (TQQQ QQQ SPY IWM) | — |
| Ticks | `trades_tick` | trade-level classification as published | exchange time | missing | ask the user (roadmap §9) |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`) or a toxicity alert (`risk_overlay`).
* **With the grid:** pauses buying in one-sided, high-volume flow; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk247_vpin` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `futures` | disputed | published (E-mini; both sides of the dispute) | out of scope |
| `index_etfs`, `leveraged_etfs`, `individual_stocks` | unknown | mechanism | in scope |

## Evidence

### For

* **Easley, López de Prado & O'Hara (2012)**, *RFS* 25(5): VPIN in volume time with bulk classification, an
  indicator of short-term toxicity-induced volatility. (Abstract.)

### Against, and what it means here

* **Andersen & Bondarenko (2014)**, *JFM* 17: a poor predictor of short-run volatility; peaked after the
  crash; mechanically correlated with volume and volatility; adds nothing once controlled. The authors'
  rejoinder disputes it. (Abstracts.)

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; if screened, compare against a plain volume-and-volatility gate on the same bars.

## Influence ranking

Unrated.

## Failure modes

1. **Redundant** with volume and volatility.
2. **Classification-dependent** results.

## Related and equivalent algorithms

* [Volume-Clock Imbalance Momentum](information-driven-volume-clock-imbalance-momentum.md) (RK253),
  [Liquidity Factor](liquidity-factor.md) (RK59), [Anomaly Detection](price-volume-anomaly-detection.md)
  (RK243).
* C-MM4.

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Easley, D., López de Prado, M., O'Hara, M. (2012). "Flow Toxicity and Liquidity in a High-frequency
  World." *Review of Financial Studies* 25(5), 1457–1493. Abstract.
* Andersen, T. G., Bondarenko, O. (2014). "VPIN and the Flash Crash" and "Reflecting on the VPIN dispute."
  *Journal of Financial Markets* 17. Abstracts.
* This repository: `research/strategies/microstructure.py`, ledger C-MM4.
