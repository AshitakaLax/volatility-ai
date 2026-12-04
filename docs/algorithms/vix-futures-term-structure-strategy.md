---
name: vix-futures-term-structure-strategy
title: VIX Futures Term-Structure Strategy
description: >-
  Short VIX futures in contango and buy them in backwardation, hedged with equity futures; the
  basis forecasts VIX futures returns. The futures trade is excluded; reach for the signal: a
  VIX/VIX3M inversion as a stress flag that pauses the grid's buys (`rk168_vix_term`,
  `term_gate=backwardation`) or feeds the regime. Short-volatility blowups (February 2018) are
  the published trade's failure mode. Needs daily VIX and VIX3M closes.
kind: algorithm
id: RK168
rank: 168
family: Volatility / term structure
roles: [entry_gate, regime_filter, relative_value]
inputs: [vix_term_structure, vix_family]
timeframe: daily
asset_classes: [volatility_etps, futures, index_etfs, leveraged_etfs]
project_fit: worth_testing
implemented: "yes"
strategy_ids: [rk168_vix_term]
code: [research.strategies.signal_gates:TermStructureGate, research.strategies.signal_gated_sizing:SignalGatedSizing, research.catalog.leads:vix_term_structure_regime]
related: [RK21, V12, X8]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# VIX Futures Term-Structure Strategy

**Ledger ID RK168** · rank 168 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Short VIX futures in contango and buy them in backwardation, hedged with equity futures. Simon & Campasano
(2014) find the basis forecasts VIX futures returns (not spot VIX), and the hedged strategy profitable after
costs, 2006–2011. The futures trade is out of scope (futures, volatility products). The information in the
term structure is not: VIX against VIX3M inverts in stress. It needs daily VIX and VIX3M closes, both
present. It is built as the grid buy gate `rk168_vix_term` (`TermStructureGate`, `term_gate=backwardation`
on `hf_signal_gated`), unmeasured; `leads.vix_term_structure_regime` is research code. Verdict: worth
testing as a stress gate beside NATR; the caveat is that an inversion usually confirms a selloff already
visible in realised volatility.

## The rule

### As published (Simon & Campasano 2014)

```
basis = VIX futures price - spot VIX (front month), per day to settlement
short VIX futures when basis > threshold (contango); long when < -threshold (backwardation); hedge with ES
signal form (here): stress = VIX / VIX3M > 1 (backwardation); pause new grid lots while stressed
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| VIX level bands | VIX percentile | RK21 (`vix_bands`) |
| Implied-vol lot scaling | size by implied vol | V12 |
| Long-volatility sleeve | hold a VIX ETP | X8 (excluded) |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| VIX and VIX3M | `vix_term_structure` | the ratio (required) | Cboe closes, used the next session | present (`cboe_VIX.csv`, `cboe_VIX3M.csv`) | `tools/fetch_market_inputs.py` |
| VIX futures | `futures_curve` | the published basis trade | — | missing; out of scope | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`) or regime (`regime_filter`); the published trade is
  `relative_value` in volatility products.
* **With the grid:** pauses buying in stress; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Stress gate on the grid | `strategy_id: rk168_vix_term` | allowed | built, unmeasured |
| Regime input | `leads.vix_term_structure_regime` | allowed | research code |
| VIX futures basis trade | — | excluded: futures, volatility products | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `volatility_etps`, `futures` | yes (the trade) | published (Simon & Campasano 2014) | out of scope |
| `index_etfs`, `leveraged_etfs` | as a stress signal | mechanism | in scope |

## Evidence

### For

* **Simon & Campasano (2014)**, *Journal of Derivatives* 21(3): the basis predicts VIX futures returns;
  hedged roll strategies profitable and robust to costs, 2006–2011. (Summaries.)

### Against, and what it means here

* Short VIX futures lose catastrophically in spikes (February 2018).
* *For this project:* outside data helped only as a broad consensus pause, not alone
  ([risk-governor.md](../research/risk-governor.md)).

### What this repository has measured

Nothing on this gate. The risk governor's consensus pause (implied volatility among five warnings) is
measured: about two points of the reserve's drawdown.

## Evaluation

Not evaluated yet; data present. Pre-register `exposure` mode, decision = 1 while VIX/VIX3M ≤ 1, on the core
spread; the engine test is `rk168_vix_term` against `signal: off`.

## Influence ranking

Unrated.

## Failure modes

1. **Late confirmation** of a selloff NATR already sees.
2. **Short-lived inversions** shutting the grid briefly at good buys.

## Related and equivalent algorithms

* [VIX-Regime Conditional Equity Exposure](vix-regime-conditional-equity-exposure.md) (RK21): the level
  form.
* V12 (implied-vol lots), X8 (long-volatility sleeve, excluded).

## Open questions

* Does an inversion add anything to NATR on TQQQ?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Simon, D. P., Campasano, J. (2014). "The VIX Futures Basis: Evidence and Trading Strategies." *Journal of
  Derivatives* 21(3). Summaries.
* This repository: `research/catalog/leads.py`, `research/strategies/signal_gates.py`,
  [risk-governor.md](../research/risk-governor.md).
