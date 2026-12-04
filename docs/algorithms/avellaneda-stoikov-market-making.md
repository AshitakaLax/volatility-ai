---
name: avellaneda-stoikov-market-making
title: Avellaneda–Stoikov Market Making
description: >-
  The standard market-making model: quote around a reservation price that sits below mid when
  long, with a spread set by risk aversion, volatility, time left and fill-intensity decay.
  Two-sided quoting is out of scope; reach for the bid side as a level that lowers the grid's
  next buy as inventory builds (`rk274_avellaneda_stoikov`, never above the champion's own
  level). A model reference: latency, adverse selection and fees decide real results. Needs
  minute bars and the book's lots.
kind: algorithm
id: RK274
rank: 274
family: Market making
roles: [entry_level, market_making]
inputs: [ohlcv_intraday, portfolio_state, realized_volatility]
timeframe: intraday
asset_classes: [leveraged_etfs, index_etfs, individual_stocks, crypto, fx, futures]
project_fit: candidate
implemented: "yes"
strategy_ids: [rk274_avellaneda_stoikov]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:AvellanedaStoikovLevel, research.strategies.inventory_control:as_quotes, research.strategies.inventory_control:as_reservation_price]
related: [RK246, RK276, RK164, C-MM1, C-G2]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Avellaneda–Stoikov Market Making

**Ledger ID RK274** · rank 274 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

The standard market-making model: quote around a reservation price below mid when long and above when short,
with a spread set by risk aversion, volatility, time left and how quickly fill probability decays with
distance (Avellaneda & Stoikov 2008). It is a model, not a production strategy; Menkveld (2013) shows a real
HFT market maker's inventory losses offset by spread income, sensitive to the cost of capital. It needs
minute bars, volatility and the book's lots. Only the bid side applies: it is built as the level component
`rk274_avellaneda_stoikov` (`AvellanedaStoikovLevel`, C-MM1), which moves the grid's buy level down by the
reservation-price shift, never above the champion's own level; unmeasured. Verdict: candidate, as RK246's
sibling; the ask side would sell below cost or short.

## The rule

### As published (Avellaneda & Stoikov 2008)

```text
r = s - q gamma sigma^2 (T - t); total spread = gamma sigma^2 (T - t) + (2 / gamma) ln(1 + gamma / k)
bid = r - spread/2; ask = r + spread/2
grid form (here): buy level = min(champion level, bid)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Inventory skew only | reservation price without the spread term | RK246, C-G2 |
| GLFT | closed form with inventory limits | C-MM2 |
| Queue-reactive | book-state-dependent | RK276 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Minute bars | `ohlcv_intraday` | mid (required) | causal fills | present | — |
| Inventory | `portfolio_state` | q (required) | at the decision bar | present | — |
| Volatility | `realized_volatility` | σ² | trailing | present | — |

## How it influences the outcome

* **Channel:** buy price (`entry_level`); as published, `market_making`.
* **With the grid:** deeper buys as lots accumulate; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Bid-side level on the grid | `strategy_id: rk274_avellaneda_stoikov` | allowed | built, unmeasured |
| Two-sided market making | — | excluded | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs`, `index_etfs`, `individual_stocks` | bid-side level | mechanism | in scope |
| `crypto`, `fx`, `futures` | market making | published practice | out of scope |

## Evidence

### For

* **Avellaneda & Stoikov (2008)**, *Quantitative Finance* 8(3): reservation price and spread from inventory
  risk and order-arrival intensity. (Standard reference; the CSV's.)
* **Menkveld (2013)**, *JFM* 16(4): a large HFT market maker earns the spread (€1.55 a trade net of fees in
  the working paper) against position losses (€0.68). (Abstract and working paper.)

### Against, and what it means here

* A model reference; latency, adverse selection, fees and inventory limits decide results.

### What this repository has measured

Nothing.

## Evaluation

Engine layer only (a level): `rk274_avellaneda_stoikov` against `hf_entry_gated` with `signal: off`, beside
`rk246_inventory_skew`.

## Influence ranking

Unrated.

## Failure modes

1. **Parameter sensitivity** (γ, k).
2. **Starved grid** if the shift is too deep.

## Related and equivalent algorithms

* [Inventory-Skewed Market Making](inventory-skewed-market-making.md) (RK246): near-equivalent bid-side use.
* [Queue-Reactive Market Making](queue-reactive-market-making.md) (RK276), [Grid Trading](grid-price-ladder-trading.md)
  (RK164).
* C-MM1, C-G2.

## Open questions

* Does the spread term add anything over RK246's plain skew?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Avellaneda, M., Stoikov, S. (2008). "High-frequency trading in a limit order book." *Quantitative Finance*
  8(3), 217–224.
* Menkveld, A. J. (2013). "High frequency trading and the new market makers." *Journal of Financial
  Markets* 16(4), 712–740. Abstract and working paper.
* This repository: `research/strategies/inventory_control.py`, ledger C-MM1.
