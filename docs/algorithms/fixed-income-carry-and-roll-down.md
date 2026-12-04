---
name: fixed-income-carry-and-roll-down
title: Fixed-Income Carry and Roll-Down
description: >-
  Hold the bond maturities with the best yield plus roll-down (the gain from ageing along an
  unchanged curve) net of financing; bond carry predicts returns. Out of scope as a levered,
  duration-neutral curve trade; reach for its long-only form only to choose a Treasury ETF's
  maturity for idle capital, where it competes with cash at the money-market yield, which
  carries no duration risk. Rate shocks like 2022 erase years of carry. Needs Treasury yields.
kind: algorithm
id: RK28
rank: 28
family: Fixed income / carry
roles: [allocator]
inputs: [rates_curve, risk_free_rate, ohlcv_daily]
timeframe: monthly
asset_classes: [bond_etfs, futures]
project_fit: reference_only
implemented: research
strategy_ids: []
code: [research.catalog.carry_rates:bond_carry_rolldown]
related: [RK20, RK32, X5, X2]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Fixed-Income Carry and Roll-Down

**Ledger ID RK28** · rank 28 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

A bond earns its yield, and on an upward-sloping curve that does not move it also gains as it
ages into a shorter, lower-yielding maturity (roll-down). Carry plus roll-down is the return if
nothing happens; holding the maturities with the most of it, net of financing, is a classic
allocation, and Koijen et al. (2018) show bond carry predicts returns. It needs Treasury yields
and a T-bill rate, both present. The levered, duration-neutral form is out of scope; the
long-only form chooses a Treasury ETF maturity for idle capital, which this project parks in
cash at the money-market yield with no duration risk; idle-cash yield was the one slow-day lever
that paid (Daily Harvest). Research code only. Verdict: reference only; the caveat is 2022, when
the whole curve repriced and long Treasuries fell with stocks (X5).

## The rule

### As published (Koijen, Moskowitz, Pedersen & Vrugt 2018)

```
for each maturity bucket (or bond ETF):
    carry     = yield - financing rate (repo / T-bill)
    roll-down = (y(T) - y(T - h)) x duration(T - h)        # gain if the curve is unchanged over horizon h
    expected  = carry + roll-down
long-only form: hold the bucket with the best expected return per unit of duration
academic form: long high-carry, short low-carry, duration-neutral
```

Here: `carry_rates.bond_carry_rolldown` computes carry plus roll-down from a curve; it is not
wired into any book.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Curve momentum | rank buckets by trailing return | RK20 |
| Cross-asset carry | carry in every asset class | Koijen et al. 2018 (RK4, ledger only) |
| Commodity roll yield | the same idea on futures curves | RK32 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Treasury constant-maturity yields | `rates_curve` | carry and roll-down (required) | daily FRED, lag a day | present (DGS1MO … DGS30) | `research/ml/sources.fetch_fred` |
| T-bill rate | `risk_free_rate` | the financing rate | as above | present | — |
| Treasury ETF closes | `ohlcv_daily` | holding returns | after the close | present (TLT); SHY/IEF via the registry | ask first |

## How it influences the outcome

* **Channel:** cross-asset weights among bond maturities (`allocator`) for idle capital.
* **Return / drawdown:** a small extra yield over cash in stable-rate years; large losses in rate
  shocks.
* **With the grid:** only through what the regime book holds while out of TQQQ; today that is cash.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Maturity choice for idle capital | SHY / IEF / TLT by carry + roll as an X2 defensive | allowed | not built |
| Cash at the money-market yield | `execution.cash_yield_pct` | allowed | built; measured to help |
| Levered curve trade | — | excluded: shorts, futures, financing | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `bond_etfs` | partly | published for the underlying bonds (Koijen et al. 2018) | in scope |
| `futures` | yes | published | out of scope |

## Evidence

### For

* **Koijen, Moskowitz, Pedersen & Vrugt (2018)**: carry predicts returns in global bonds and US
  Treasuries, as in other asset classes. (Abstract.)
* **Litterman & Scheinkman (1991)**: most yield variation is a level shift, the risk carry earns a
  premium for. (Summaries.)

### Against, and what it means here

* **Rate shocks:** 2022 repriced the curve and erased years of carry; long Treasuries fell with
  stocks (X5).
* Needs financing, roll and convexity assumptions (the CSV's caveat).

### What this repository has measured

Nothing on this rule. Related: a yield on idle cash was the only slow-day lever that paid (+1.2
points CAGR, drawdown 24.5% → 23.0%; [daily-harvest.md](../research/daily-harvest.md)).

## Evaluation

Not evaluated; the isolated screen's timing null does not fit a maturity choice. A study would
compare SHY / IEF / TLT by carry-plus-roll against cash at the engine's yield, scored on 2020 and
2022.

## Influence ranking

Unrated.

## Failure modes

1. **Rate shocks** (2022).
2. **Curve inversion** turns roll-down negative.

## Related and equivalent algorithms

* [Bond Duration Momentum](bond-duration-momentum.md) (RK20): the curve's momentum signal.
* [Commodity Futures Roll Yield](commodity-futures-roll-yield.md) (RK32): carry on futures.
* X5 (TLT rejected as a hedge), X2 (defensive rotation).

## Open questions

* Would a short-maturity Treasury ETF beat the money-market yield enough to matter for a regime
  book's idle cash?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H., Vrugt, E. B. (2018). "Carry." *Journal
  of Financial Economics* 127(2), 197–225. Abstract.
* Litterman, R., Scheinkman, J. (1991). "Common Factors Affecting Bond Returns." *Journal of
  Fixed Income* 1(1), 54–61. Summaries.
* The CSV's own references: CME education; AQR research.
