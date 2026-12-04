---
name: grid-price-ladder-trading
title: Grid / Price-Ladder Trading
description: >-
  Place staggered buys at fixed or volatility-scaled steps below a reference and sell each lot
  at its own profit target, recycling inventory. This is the project's core: the champion
  (`hf_local_reference`) and every Ultimate-family book are grids. Under a random walk a plain
  grid has zero expected profit; its edge is mean reversion within the range and its risk is
  inventory bought in a one-way decline, which the regime exit bounds. Needs minute bars.
kind: algorithm
id: RK164
rank: 164
family: Grid / volatility harvesting
roles: [entry_level, exit_rule, sizer]
inputs: [ohlcv_intraday, realized_volatility, portfolio_state]
timeframe: intraday
asset_classes: [leveraged_etfs, index_etfs, individual_stocks, crypto, fx]
project_fit: in_use
implemented: "yes"
strategy_ids: [hf_local_reference, hf_entry_gated, ultimate, daily_ultimate]
code: [research.strategies.high_frequency_sizing:HighFrequencyLocalReferenceSizing]
related: [V5, V1, V2, V3, V4, C-G2, C-G3, C-G4, C-G6, RK319, RK246]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Grid / Price-Ladder Trading

**Ledger ID RK164** · rank 164 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Place staggered buys and sells at fixed or volatility-scaled intervals and recycle inventory. Under a random
walk a plain grid has zero expected profit before costs (Chen, Chen & Jang 2025); its returns come from mean
reversion within the range and its losses from one-way markets. This is the project's core strategy: the
champion `hf_local_reference` (V5: dollar lots on every 0.075% pullback from a local reference, each sold at
+30%; 50.8% CAGR at 71.7% max DD in the ledger batch) and every grid book since (Ultimate, Daily Ultimate,
Forecast Harvest, Daily Harvest). It needs minute bars. The project's additions address the zero-expectation
problem: per-lot targets, the no-loss guard, volatility-scaled steps, and a NATR regime that stops buying in
turbulence (Ultimate: 29.7% CAGR at 13.7% max DD). Verdict: in use; the lesson is that the edge is
harvesting volatility and the risk is inventory (L2).

## The rule

### As practised, and the champion (V5)

```
reference = a local high (champion: the local reference, reset on new highs)
buy a lot each time price falls one step below the last buy (champion: 0.075%)
each lot has its own profit target (champion: +30%); sell only at or above it
no-loss guard: no lot is ever sold below its cost basis, except through a strategy's regime exit
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Ultimate | NATR regime, bear filter, capitulation reversal lots, regime exit | [ultimate-algorithm.md](../research/ultimate-algorithm.md) |
| Daily Ultimate | 0.8% lots at 0.2% steps, +12% targets | [daily-ultimate.md](../research/daily-ultimate.md) |
| Inventory-skewed grid | Avellaneda-Stoikov reservation price | C-G2, RK246 |
| Volatility-scaled step | step ∝ volatility | C-G3 |
| Dynamic grid reset | the reference resets | C-G4; Chen et al. 2025 |
| Asymmetric grid | different up and down steps | RK319 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Minute bars | `ohlcv_intraday` | trigger levels and fills (required) | causal intrabar fill: no level from the bar it fills on | present (warehouse) | — |
| Realized volatility | `realized_volatility` | volatility-scaled steps and regimes | completed bars | present | — |
| The book's lots | `portfolio_state` | targets, the no-loss guard | at each bar | present | — |

## How it influences the outcome

* **Channel:** buy price (`entry_level`), exit timing (`exit_rule`, per-lot targets), size (`sizer`).
* **Return:** harvests oscillation; a plain grid on a random walk has about zero expected value (G4).
* **Drawdown:** every lot bought in a decline needs a larger recovery; on a 3× fund the regime gate is what
  keeps drawdown near 30% instead of 80%.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Champion grid | `strategy_id: hf_local_reference` | allowed | built, measured (V5) |
| Gated grid | `hf_entry_gated`, `hf_signal_gated`, `rk*` gates | allowed | built |
| Regime grid books | `ultimate`, `daily_ultimate`, `forecast_harvest`, `daily_harvest_dd` | allowed | built, measured, deployed |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | yes, with a regime | measured (the grid family on TQQQ, SOXL) | in scope; the design is for leveraged funds (L16) |
| `index_etfs` | gated grid halves return and drawdown together | measured (L16; RSP needed its own design) | in scope |
| `individual_stocks` | mechanism | in scope |
| `crypto`, `fx` | practitioner home | published preprint (Chen et al. 2025, crypto) | out of scope |

## Evidence

### For

* **Chen, Chen & Jang (2025)**, arXiv 2506.11921: a traditional grid has zero expectation; a dynamic reset
  grid beat it and buy-and-hold on minute crypto data, 2021–2024, in the authors' backtests (preprint).
  (Abstract.)

### Against, and what it means here

* One-way declines strand lots. *For this project:* the regime exit bounds that (L1, L2).

### What this repository has measured

* The grid family table in [docs/research/README.md](../research/README.md) ("What exists: two
  families"): champion 50.8% CAGR / 71.7% max DD; Ultimate 29.7% / 13.7%; Daily Ultimate 0.160% a session /
  29.9%; Reserve 0.101% / 18.5%; Forecast Harvest 0.144% / 24.5%; Daily Harvest 60% 0.142% / 23.0%.
* Lessons L1–L16 ([ultimate-algorithm.md](../research/ultimate-algorithm.md)).

## Evaluation

Not an isolated-screen candidate: the grid is the engine-layer baseline every other algorithm is measured
against.

## Influence ranking

Unrated (the baseline).

## Failure modes

1. **One-way declines** stranding inventory.
2. **Booking errors** if fills are not causal (ledger §1's two caveats).

## Related and equivalent algorithms

* [Vol-Harvesting Dynamic Asymmetric Grid](vol-harvesting-dynamic-asymmetric-grid.md) (RK319).
* [Inventory-Skewed Market Making](inventory-skewed-market-making.md) (RK246) and
  [Avellaneda-Stoikov](avellaneda-stoikov-market-making.md) (RK274): the buy-side level ideas.
* V1–V5, C-G2–C-G6.

## Open questions

* See [docs/research/README.md](../research/README.md), "Where something different could come from".

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Chen, K.-Y., Chen, K.-H., Jang, J.-S. R. (2025). "Dynamic Grid Trading Strategy: From Zero Expectation
  to Market Outperformance." <https://arxiv.org/abs/2506.11921>. Abstract.
* This repository: `research/strategies/high_frequency_sizing.py`, [docs/sweeps.md](../sweeps.md),
  [docs/research/](../research/README.md).
