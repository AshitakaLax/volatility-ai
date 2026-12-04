---
name: bond-duration-momentum
title: Bond Duration Momentum
description: >-
  Hold duration (bond futures or a long Treasury fund) while bonds' own trailing return beats
  cash, flat or short otherwise; a curve form overweights the maturity buckets that have led.
  Reach for its long-or-cash form on a Treasury ETF as a gated defensive leg, the question
  being whether it would have stepped out of 2022's bond bear. Short duration and futures are
  out of scope; edges are small and policy pivots end trends. Needs daily Treasury ETF closes.
kind: algorithm
id: RK20
rank: 20
family: Fixed-income trend
roles: [signal, regime_filter, allocator]
inputs: [ohlcv_daily, risk_free_rate, rates_curve]
timeframe: monthly
asset_classes: [bond_etfs, futures]
project_fit: candidate
implemented: research
strategy_ids: [catalog_exposure:tsmom]
code: [research.catalog.carry_rates:duration_momentum]
related: [RK1, RK28, RK3, X2, X5]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Bond Duration Momentum

**Ledger ID RK20** · rank 20 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Go long duration when bonds' own trailing return is positive and short or flat when it is
negative, usually volatility-scaled: RK1's time-series momentum on the bond leg. A curve form
ranks maturity buckets along one curve (Durham 2015). It needs daily closes of a Treasury ETF
and a T-bill series, both present. For this project the question is narrow: whether a trend
rule would have kept a Treasury ETF out of the 2022 bond bear, which is why TLT was rejected as
an ungated hedge (X5). The curve rule is research code (`duration_momentum`); the long-or-cash
form on TLT or IEF can run today as `catalog_exposure:tsmom`, unmeasured. Verdict: candidate,
as an X2 defensive candidate gated by its own trend; the caveat is that policy pivots end rate
trends abruptly.

## The rule

### As published

```
time-series form: position_t = sign(R_bond[t-12m, t] - R_cash) x target_vol / sigma_t
long-only form:   hold the Treasury ETF while its 12-month return beats T-bills, else T-bills
curve form (Durham): rank Treasury maturity buckets by trailing return; overweight the leaders, duration-neutral
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Bond TSMOM | futures, long/short | MOP 2012; Hurst et al. 2017 |
| Curve momentum | duration-neutral across buckets | Durham 2015 |
| Yield-curve momentum | momentum in yield changes | Sihvonen (working paper) |
| Carry and roll-down | rank maturities by carry | RK28 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Treasury ETF closes | `ohlcv_daily` | the signal (required) | after the close; act next session | present (TLT); IEF/SHY via the registry | Yahoo registry (ask first) |
| T-bill rate | `risk_free_rate` | the hurdle | daily, lag a day | present | — |
| Treasury yields | `rates_curve` | the curve form | daily FRED, lag a day | present (DGS2, DGS10, …) | — |

## How it influences the outcome

* **Channel:** exposure timing on the bond leg (`signal`, `regime_filter`); bucket weights in the
  curve form (`allocator`).
* **Return / drawdown:** would have exited TLT in early 2022 only if the 12-month return had
  turned negative early enough; late re-entry after a pivot.
* **With the grid:** as an X2 defensive, a gated TLT only receives the book while its own trend
  is up.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-or-cash TLT / IEF | `catalog_exposure`, `catalog_signal: tsmom` on the Treasury fund | allowed | runnable, unmeasured |
| Gated defensive candidate in X2 | an absolute-momentum condition on the defensive in `tools/rotation.py --mode defensive` | allowed | not built |
| Curve rotation across Treasury ETFs | `duration_momentum` as a portfolio-book allocator over SHY IEF TLT | allowed | research code |
| Futures TSMOM, short duration | — | excluded | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `bond_etfs` | yes | published for the underlying (Durham 2015; bond futures in MOP) | in scope |
| `futures` | yes | published (MOP 2012) | out of scope |

## Evidence

### For

* **Bond futures in TSMOM** (MOP 2012; Hurst et al. 2017, 15 of 67 markets). (Abstracts.)
* **Durham** (NY Fed SR 657; FAJ 2015): duration-neutral, long-only curve momentum, December
  1996–July 2013, up to about 120 bp a year excess with information ratios up to 0.79; a blended
  lookback about 34 bp and 0.46. (Report abstract.)
* **Sihvonen**: yield-curve momentum comes from autocorrelation in yield changes, not carry.
  (Abstract.)

### Against, and what it means here

* **Policy turns** end rate trends abruptly.
* **Small edges** (tens of basis points) are consumed by costs at retail scale.
* *For this project:* a bond position helps a TQQQ book only if it does not fall at the same
  time; 2022 is the counter-example (X5).

### What this repository has measured

Nothing on this rule. X5 rejected ungated TLT as a hedge because it fell with stocks in 2022.

## Evaluation

Not evaluated yet; data present. Pre-register `exposure` mode on TLT (core) with lookbacks 252
(published), 126 and 63, T-bill hurdle; report 2022 apart.

## Influence ranking

Unrated.

## Failure modes

1. **Pivot whipsaw:** the trend turns at a central-bank meeting, after the move.
2. **Stock-bond correlation turning positive** (2022): the gated bond leg protects nothing on the
   days the equity book needs it.

## Related and equivalent algorithms

* [Time-Series Momentum](time-series-momentum-tsmom.md) (RK1): equivalent rule on bonds.
* [Fixed-Income Carry and Roll-Down](fixed-income-carry-and-roll-down.md) (RK28): the curve's
  other signal.
* [Dual Momentum](dual-momentum-absolute-relative.md) (RK3): uses bonds as the safe asset.
* X2 (defensive rotation), X5 (TLT rejected as an ungated hedge).

## Open questions

* How early in 2022 would a 63- or 126-session absolute-momentum gate have moved TLT to cash?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Durham, J. B. "Momentum and the Term Structure of Interest Rates." Federal Reserve Bank of New
  York Staff Report 657; *Financial Analysts Journal* 71(5), 57–74 (2015). Abstract.
* Moskowitz, T., Ooi, Y. H., Pedersen, L. H. (2012); Hurst, B., Ooi, Y. H., Pedersen, L. H.
  (2017). See RK1.
* Sihvonen, M. "Yield Curve Momentum." Working paper (AEA 2022 program). Abstract.
