---
name: triple-ema-moving-average-ribbon
title: Triple EMA / Moving-Average Ribbon
description: >-
  Treat a trend as confirmed only while several moving averages are stacked in order (Guppy's
  six short and six long EMAs). Reach for it as a slow trend gate (`rk64_ribbon`,
  `catalog_exposure:ema_ribbon`) only knowing that it is mostly off in chop, which is where this
  project's grid earns most. A lagged member of the crossover family with no academic evidence
  of its own and many parameters. Needs daily closes.
kind: algorithm
id: RK64
rank: 64
family: Trend / moving average
roles: [entry_gate, regime_filter, signal]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, fx, futures]
project_fit: candidate
implemented: "yes"
strategy_ids: [rk64_ribbon, catalog_exposure:ema_ribbon]
code: [research.strategies.signal_gates:RibbonGate, research.strategies.signal_gated_sizing:SignalGatedSizing, research.strategies.indicator_library]
related: [RK62, RK46, RK1, RK78, V15]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Triple EMA / Moving-Average Ribbon

**Ledger ID RK64** · rank 64 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Plot several moving averages and treat the trend as confirmed only when they are stacked in order. The
best-known version is Daryl Guppy's Multiple Moving Average: six short EMAs (3–15) for traders and six
long EMAs (30–60) for investors, with a trend when both groups agree. ("Triple EMA" sometimes means a
three-average stack and sometimes TEMA, Mulloy's lag-reduced single average; the CSV describes the
stack.) There is no academic evidence specific to ribbons; Levine & Pedersen (2016) make any such
combination a weighted TSMOM. It needs daily closes. Built and unmeasured as the grid gate
`rk64_ribbon` (`RibbonGate`, `ribbon_gate=bearish` on `hf_signal_gated`) and as
`catalog_exposure:ema_ribbon`. Verdict: candidate with low expectations: a ribbon is mostly off in
chop, where the grid earns most.

## The rule

### As practised (Guppy)

```
EMAs at lengths L1 < L2 < ... < Lk (Guppy: 3,5,8,10,12,15 and 30,35,40,45,50,60)
risk-on while EMA_L1 > EMA_L2 > ... > EMA_Lk  (optionally: all rising, groups separated)
risk-off when the order breaks (or when the short group falls into the long group)
```

Here: `RibbonGate` blocks new grid lots while the ribbon is bearish; `catalog_exposure`'s
`ema_ribbon` holds the fund while every short EMA is above every long one (`mode: stacked`) or by the
share that are (`mode: average`).

### Variants

| Variant | What changes | Source |
|---|---|---|
| GMMA oscillator | spread between the groups | practitioner |
| TEMA | one lag-reduced average | Mulloy 1994 (not re-checked) |
| Dual crossover | two averages | RK62 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | the EMAs (required) | after the close; act next session | present | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`) or exposure (`regime_filter`).
* **Return / drawdown:** fewer, later signals than a crossover; mostly shut in ranges.
* **With the grid:** a gate never sells, but a ribbon gate shuts the grid in the choppy markets it
  harvests best.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk64_ribbon` | allowed | built, unmeasured |
| Long-or-cash exposure book | `catalog_exposure`, `catalog_signal: ema_ribbon` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `leveraged_etfs`, `individual_stocks` | unknown | mechanism (trend persistence) | in scope |
| `fx`, `futures` | practitioner use | practitioner | out of scope |

## Evidence

### For

* Practitioner descriptions of Guppy's GMMA are consistent; lengths are conventions. (Search results.)
* **Levine & Pedersen (2016)**: any moving-average combination is a weighted sum of past returns.
  (Abstract.)

### Against, and what it means here

* More averages add lag and parameters ("parameter-mining risk", the CSV's caveat).
* Brock et al. (1992), offered for this family elsewhere, test single and dual averages, not ribbons.
* *For this project:* the grid earns in chop; L1 says direction regimes cost more than they save.

### What this repository has measured

Nothing on ribbons; single TA-Lib averages were screened in V15 with the same-session lookahead.

## Evaluation

Not evaluated yet; data present. Pre-register `exposure` mode with Guppy's lengths (stacked) and
(10, 20, 50, 100, 200), on the core spread.

## Influence ranking

Unrated.

## Failure modes

1. **Shut in chop**, starving the grid.
2. **Very late** at turns.

## Related and equivalent algorithms

* [Dual Moving-Average Crossover](dual-moving-average-crossover.md) (RK62), [MACD](macd-signal-line-crossover.md)
  (RK46), [TSMOM](time-series-momentum-tsmom.md) (RK1): the family.
* [Multi-Timeframe Trend Agreement](multi-timeframe-trend-agreement.md) (RK78): agreement across
  horizons, a close cousin.

## Open questions

* None that the general direction-regime result does not already answer, unless the screen surprises.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Guppy Multiple Moving Average (Daryl Guppy). Practitioner and broker descriptions found by search.
* Levine, A., Pedersen, L. H. (2016). "Which Trend Is Your Friend?" *Financial Analysts Journal*
  72(3), 51–66. Abstract.
* The CSV's own references: QuantConnect indicators; je-suis-tm/quant-trading.
