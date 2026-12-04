---
name: vol-harvesting-dynamic-asymmetric-grid
title: Vol-Harvesting Dynamic Asymmetric Grid
description: >-
  Buy a fixed-dollar lot each time price falls one step below a rolling reference, hold each lot
  independently, and sell each at its own target above cost, never below it; steps down and
  targets up differ and can scale with volatility. This is volatility-ai's own design (the
  champion, V5, and every grid book since). A static grid has about zero expected value on a
  random walk; the binding risk is a long decline that fills every rung, which the regime exit
  and drawdown controls bound. Needs minute bars.
kind: algorithm
id: RK319
rank: 319
family: Grid / volatility harvesting
roles: [entry_level, exit_rule, sizer]
inputs: [ohlcv_intraday, realized_volatility, portfolio_state]
timeframe: intraday
asset_classes: [leveraged_etfs, index_etfs, individual_stocks, crypto]
project_fit: in_use
implemented: "yes"
strategy_ids: [hf_local_reference, ultimate, daily_ultimate, forecast_harvest]
code: [research.strategies.high_frequency_sizing:HighFrequencyLocalReferenceSizing, research.strategies.harvest_sleeve_sizing:HarvestSleeveSizing]
related: [RK164, V5, V3, C-G3, C-G4, C-G6, RK246, RK22]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Vol-Harvesting Dynamic Asymmetric Grid

**Ledger ID RK319** · rank 319 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Buy a fixed-dollar lot each time the price falls one step below a reference, hold each lot independently, and
sell each at its own profit target above its cost, never below it. The steps down and the targets up differ
(the asymmetry), and both can scale with volatility. On a leveraged ETF this harvests the oscillation that
volatility decay erodes for a buy-and-hold owner (Avellaneda & Zhang 2010). It is volatility-ai's own design:
the champion `hf_local_reference` (V5) and the regime books built on it (Ultimate, Daily Ultimate, Forecast
Harvest, Daily Harvest). It needs minute bars, volatility and the book's lots. A static grid has roughly zero
expected value on a random walk (Chen et al. 2025); the edge must come from mean reversion at the step's scale
and from surviving trends. Verdict: in use; the binding risk is a long decline that fills every rung (L2).

## The rule

```text
reference = max(last buy price, rolling high over lookback_days)      # V5
buy one lot when price <= reference x (1 - live.step)
each lot sells at cost x (1 + live.profit_target); never below cost (no_loss_guard)
optional: step scaled by short-term volatility (C-G3); lot scaled by RSI (V3) or vol ratio (V7)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Regime-gated grid | NATR calm/turbulent, regime exit | Ultimate |
| Harvest sleeves | sleeves with age-decay targets | `HarvestSleeveSizing` |
| Dynamic reset | the reference resets out of range | C-G4; Chen et al. 2025 |
| Inventory skew | next buy lower as lots build | RK246 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Minute bars | `ohlcv_intraday` | levels and fills (required) | causal intrabar fill | present | — |
| Volatility | `realized_volatility` | scaled steps | trailing | present | — |
| The book's lots | `portfolio_state` | targets and the guard | at each bar | present | — |

## How it influences the outcome

* **Channel:** buy price (`entry_level`), exits (`exit_rule`), lot size (`sizer`).
* **Return / drawdown:** harvests oscillation; inventory bought in a decline needs ever larger recoveries.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Champion grid | `hf_local_reference` | allowed | built, measured |
| Regime grid books | `ultimate`, `daily_ultimate`, `forecast_harvest`, `daily_harvest_dd` | allowed | built, measured, deployed |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | yes, with a regime | measured (TQQQ, SOXL) | in scope |
| `index_etfs` | gated grid halves return and drawdown | measured (L16) | in scope |
| `individual_stocks` | mechanism | in scope |
| `crypto` | preprint | published (Chen et al. 2025) | out of scope |

## Evidence

### For

* **This repository's best known configuration** (`config/best_known_2026-08-24.yaml`): 25.38% CAGR, 45.57% max
  drawdown, 86,087 trades; a retune 38.61% CAGR at 82.4%; high-frequency sweeps at 73–82% drawdown (level
  fills, no cash yield; ledger V5 caveats).
* **Avellaneda & Zhang (2010)**: a leveraged fund's return is the multiple of the index's minus a term
  proportional to realised variance, confirmed on 56 funds. (Abstract.)
* **Hallerbach (2014)**: rebalancing return = volatility return minus a dispersion discount. (Abstract and
  summary.)
* **Chen, Chen & Jang (2025)**: static grids have about zero expectation; dynamic resets beat them on minute
  crypto data (preprint). (Abstract.)

### Against, and what it means here

* A persistent decline fills every rung; a persistent rise leaves the grid without lots (the rolling
  reference is V5's answer).
* Results depend on the fill model and cash yield.

### What this repository has measured

* The grid family table in [docs/research/README.md](../research/README.md) and lessons L1–L16.

## Evaluation

Not an isolated-screen candidate: it is the baseline every other algorithm is measured against.

## Influence ranking

Unrated (the baseline).

## Failure modes

1. **One-way declines** stranding inventory.
2. **Booking optimism** without causal fills.

## Related and equivalent algorithms

* [Grid / Price-Ladder Trading](grid-price-ladder-trading.md) (RK164): equivalent, the generic form.
* [Inventory-Skewed Market Making](inventory-skewed-market-making.md) (RK246),
  [Volatility Targeting](volatility-targeting-risk-scaling.md) (RK22).
* V3, V5, C-G3, C-G4, C-G6.

## Open questions

* See [docs/research/README.md](../research/README.md), "Where something different could come from".

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Chen, K.-Y., Chen, K.-H., Jang, J.-S. R. (2025). "Dynamic Grid Trading Strategy." arXiv 2506.11921.
  Abstract.
* Avellaneda, M., Zhang, S. (2010). "Path-dependence of leveraged ETF returns." *SIAM J. Financial Math.* 1,
  586–603.
* Hallerbach, W. G. (2014). "Disentangling rebalancing return." *Journal of Asset Management* 15(5),
  301–316. Abstract.
* This repository: `research/strategies/high_frequency_sizing.py` (V5), `harvest_sleeve_sizing.py`,
  `grid_spacing.py` (C-G3), `grid_lifecycle.py`, `engine/trading/no_loss_guard.py`,
  `config/best_known_2026-08-24.yaml`.
