---
name: bollinger-band-mean-reversion
title: Bollinger Band Mean Reversion
description: >-
  Fade excursions outside volatility bands expecting a return toward the moving average.
  Lento, Gradojevic and Wright found the conventional Bollinger rule did not beat buy
  and hold after costs, while the contrarian reading (the mean-reversion form) improved
  results.
kind: algorithm
id: RK161
rank: 161
family: Mean reversion
roles: [entry_gate, signal]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, fx, crypto, futures, individual_stocks]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk161_bollinger]
code: [research.strategies.signal_gates:BandReversionGate, research.strategies.signal_gated_sizing:SignalGatedSizing, research.strategies.entry_gates:BollingerWGate, research.catalog.je_suis_tm:bollinger_w_trades]
related: [Q9, X4, RK147]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Bollinger Band Mean Reversion

**Ledger ID RK161** · rank 161 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-30

| | |
|---|---|
| Family | Mean reversion |
| Potential effectiveness rank | 161 (1 = strongest) |
| AI implementability rank | 29 (1 = easiest) |
| Retail advantage rank | 89 (1 = strongest) |
| Fit with this project | 🧪 reference only |
| Useful for volatility-ai | **Reference only.** Researched as a grid buy gate (X4); the plain rule fails after costs, the contrarian one does better. |
| Implemented in volatility-ai | **Yes.** Tradeable as an entry gate on the `hf_signal_gated` strategy: `band_gate=lower_band` (`research/strategies/signal_gates.py`, `BandReversionGate`). Off by default; unmeasured. Before this change: **Partly.** `research.strategies.entry_gates`: `BollingerWGate`; `research.catalog.je_suis_tm`: `bollinger_w_trades`. |
| Related ledger entries | Q9, X4, RK147 |

## In one paragraph

Fade excursions outside volatility bands expecting a return toward the
moving average. Lento, Gradojevic and Wright found the conventional
Bollinger rule did not beat buy and hold after costs, while the
contrarian reading (the mean-reversion form) improved results.

## Evidence

* **Lento, Gradojevic & Wright (2007), *Applied Financial Economics
  Letters* 3(4).** (Abstract.)
* **This repository:** `entry_gates.BollingerWGate` (X4) and
  `je_suis_tm.bollinger_bands` (Q9).

## Against, and failure modes

* Bands widen in crises exactly when fading them is most dangerous.

## Fit with volatility-ai

Researched as a buy gate on the grid (X4); nothing new to test.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Lento, C., Gradojevic, N., Wright, C. S. (2007). *Applied Financial
  Economics Letters* 3(4), 263–267. Abstract.
