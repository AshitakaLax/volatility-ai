---
name: inventory-skewed-market-making
title: Inventory-Skewed Market Making
description: >-
  Shift quotes against inventory: as a long position grows, lower the bid (and ask) through a
  reservation price below mid (Avellaneda-Stoikov; GLFT), so buying slows and selling speeds up.
  Two-sided market making is out of scope; reach for the buy-side half as the grid's inventory
  lever: move the next buy lower as lots accumulate (`rk246_inventory_skew`, C-G2). The sell side
  may never move below a lot's cost. Model-dependent. Needs minute bars and the book's lots.
kind: algorithm
id: RK246
rank: 246
family: Market making / inventory control
roles: [entry_level, market_making]
inputs: [ohlcv_intraday, portfolio_state, realized_volatility]
timeframe: intraday
asset_classes: [leveraged_etfs, index_etfs, individual_stocks, crypto, fx]
project_fit: worth_testing
implemented: "yes"
strategy_ids: [rk246_inventory_skew]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:InventorySkewLevel, research.strategies.inventory_control:inventory_skewed_level, research.strategies.inventory_control:as_reservation_price]
related: [RK274, RK276, RK164, C-G2, C-MM1, C-MM2]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Inventory-Skewed Market Making

**Ledger ID RK246** · rank 246 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Shift quotes against inventory: as a long position grows, lower both the bid and the ask so that buying slows
and selling speeds up. Avellaneda & Stoikov (2008) derive the shift as a reservation price below mid in
proportion to inventory, risk aversion and variance; Guéant, Lehalle & Fernandez-Tapia (2013) give closed
forms. Two-sided quoting is out of scope. The buy-side half is the grid's own inventory question (how much
lower should the next buy sit when lots are already open?) and is built as the level component
`rk246_inventory_skew` (`InventorySkewLevel`, C-G2), unmeasured. It needs minute bars, volatility and the
book's lots, all present. Verdict: worth testing on the champion; the caveat is that the sell side may never
move below cost, so only half the model applies.

## The rule

### As published (Avellaneda & Stoikov 2008)

```text
reservation r = s - q x gamma x sigma^2 x (T - t)            # q = inventory
buy level = r - spread/2; (sell level = r + spread/2 is out of scope below cost)
grid form (here): next buy level lowered by a term proportional to open inventory, never above the champion's own level
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Avellaneda-Stoikov quotes | both sides | RK274 |
| Queue-reactive | order-book state | RK276 |
| GLFT closed form | inventory limits | C-MM2 |
| Volatility-scaled step | spacing ∝ σ, not inventory | C-G3 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Minute bars | `ohlcv_intraday` | mid and levels (required) | causal intrabar fills | present | — |
| Open lots | `portfolio_state` | q (required) | at the decision bar | present | — |
| Realized volatility | `realized_volatility` | σ² | trailing | present | — |

## How it influences the outcome

* **Channel:** buy price (`entry_level`); as published, `market_making`.
* **With the grid:** deeper buys as inventory builds means fewer, cheaper lots in a decline and less harvest
  in shallow dips; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Inventory-skewed buy level | `strategy_id: rk246_inventory_skew` | allowed | built, unmeasured |
| Buy policy in composition | `composed`, `buy: rk246_inventory_skew` | allowed | built, unmeasured |
| Two-sided quoting | — | excluded: sells below cost, short inventory | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs`, `index_etfs`, `individual_stocks` | buy-side level | mechanism | in scope |
| `crypto`, `fx` | market making | published practice | out of scope |

## Evidence

### For

* **Avellaneda & Stoikov (2008)**, *Quantitative Finance* 8(3): reservation price and spread trading off
  inventory risk against order arrival. (Standard reference; the CSV's.)
* **Guéant, Lehalle & Fernandez-Tapia (2013)**: closed forms with inventory limits. (Not re-checked.)

### Against, and what it means here

* Model-dependent skew; adverse selection, stale data and queue position matter (the CSV's caveat).

### What this repository has measured

Nothing on the skew.

## Evaluation

Not screened: a level has no standalone exposure analogue. Engine test: `rk246_inventory_skew` against
`hf_entry_gated` with `signal: off` on TQQQ, 2020 and 2022 apart.

## Influence ranking

Unrated.

## Failure modes

1. **Too much skew** starves the grid in ordinary dips.
2. **Too little** changes nothing.

## Related and equivalent algorithms

* [Avellaneda-Stoikov Market Making](avellaneda-stoikov-market-making.md) (RK274), [Queue-Reactive Market
  Making](queue-reactive-market-making.md) (RK276), [Grid Trading](grid-price-ladder-trading.md) (RK164).
* C-G2, C-MM1, C-MM2.

## Open questions

* Does skewing the next buy by inventory cut 2022's inventory without costing 2020's rebound?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Avellaneda, M., Stoikov, S. (2008). "High-frequency trading in a limit order book." *Quantitative Finance*
  8(3), 217–224.
* Guéant, O., Lehalle, C.-A., Fernandez-Tapia, J. (2013). "Dealing with the inventory risk." *Mathematics
  and Financial Economics* 7. Not re-checked.
* This repository: `research/strategies/inventory_control.py`, ledger C-G2, C-MM1.
