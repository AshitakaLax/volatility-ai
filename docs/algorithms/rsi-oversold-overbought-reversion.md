---
name: rsi-oversold-overbought-reversion
title: RSI Oversold/Overbought Reversion
description: >-
  Buy when RSI drops below a low threshold (30, or 10 for faster settings) and recovers; exit at
  a high one. On its own the evidence is mixed and prone to data snooping. Here RSI is already a
  sizing input to the grid (V3, the registered `rsi` strategy) and a researched gate (Q10's RSI
  pattern), so a separate RSI reversion strategy would duplicate them. Oversold persists in
  trends. Needs daily or intraday closes.
kind: algorithm
id: RK160
rank: 160
family: Mean reversion / oscillator
roles: [sizer, entry_gate, signal]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, fx, crypto]
project_fit: in_use
implemented: "yes"
strategy_ids: [rsi]
code: [research.strategies.size_calculators:RsiMomentumSizing, research.catalog.je_suis_tm:rsi_overbought_oversold]
related: [V3, Q10, RK146, RK147, RK161]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# RSI Oversold/Overbought Reversion

**Ledger ID RK160** · rank 160 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Buy when RSI drops below a low threshold and recovers; sell or exit at a high threshold. On its own the
evidence is the technical-analysis literature's: mixed in stocks and prone to data snooping (Park & Irwin
2007). It needs closes. Here RSI is not a stand-alone strategy but a sizing input to the grid: the
registered `rsi` strategy (`RsiMomentumSizing`, V3) sizes lots by RSI, and Q10's RSI pattern gate was part
of the entry-gate batch that moved CAGR about ±0.5 points (L3). quant-trading's rule is research code.
Verdict: in use (V3); a separate RSI reversion strategy would duplicate it, and oversold readings persist
in trends.

## The rule

```
RSI_n = 100 - 100 / (1 + avg gain_n / avg loss_n)        # Wilder smoothing, n = 14
buy when RSI crosses back above 30 (or 10); exit above 70 (or 90)
V3 (here): lot size scaled by RSI (larger when oversold)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| RSI-2 with a trend filter | 2-period RSI above SMA200 | RK146 |
| RSI head-and-shoulders gate | pattern on RSI | Q10 (`entry_gates.RsiHeadShouldersGate`) |
| Z-score / Bollinger | band-based oversold | RK147, RK161 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Closes | `ohlcv_daily` (or intraday) | RSI (required) | completed bars | present | — |

## How it influences the outcome

* **Channel:** lot size (`sizer`, V3) or buy permission (`entry_gate`, Q10).
* **With the grid:** bigger lots when oversold, i.e. more inventory into declines; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| RSI lot sizing | `strategy_id: rsi` (V3) | allowed | built |
| RSI pattern gate | `hf_entry_gated` Q10 gate | allowed | built, measured (batch) |
| Standalone RSI trade | `je_suis_tm.rsi_overbought_oversold` | allowed | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `individual_stocks` | mixed | published (Park & Irwin 2007) | in scope |
| `leveraged_etfs` | as a sizer/gate | built here | in scope |
| `fx`, `crypto` | practitioner use | practitioner | out of scope |

## Evidence

### For

* RSI is a standard oscillator (Wilder 1978).

### Against, and what it means here

* **Park & Irwin (2007)**: technical rules mixed in stocks; most tests data-snooped. (Abstract.)
* Thresholds tuned after the fact; oversold persists in trends.

### What this repository has measured

* Gate batch including Q10: ±0.5 points of CAGR on most funds ([ultimate-algorithm.md](../research/ultimate-algorithm.md) L3).
* V3's measurements are in the original sizer sweeps (ledger V1–V4).

## Evaluation

Not screened; screen with RK146 and RK147 as one oversold family if the family is evaluated.

## Influence ranking

Unrated.

## Failure modes

1. **Persistent oversold** in crashes builds inventory.
2. **Tuned thresholds.**

## Related and equivalent algorithms

* [Connors RSI-2](connors-rsi-2-mean-reversion.md) (RK146), [Z-Score Reversion](moving-average-z-score-reversion.md)
  (RK147), [Bollinger Reversion](bollinger-band-mean-reversion.md) (RK161).
* V3, Q10.

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Park, C.-H., Irwin, S. H. (2007). *Journal of Economic Surveys* 21(4), 786–826. Abstract.
* This repository: `research/strategies/size_calculators.py` (V3), `research/catalog/je_suis_tm.py`,
  `research/strategies/entry_gates.py` (Q10).
