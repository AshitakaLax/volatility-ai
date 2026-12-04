---
name: vix-regime-conditional-equity-exposure
title: VIX-Regime Conditional Equity Exposure
description: >-
  Change equity exposure when the VIX crosses percentiles of its own history; the evidence
  supports the contrarian direction (higher returns after the VIX is above about its 80th
  percentile). Reach for the VIX as data: an implied-vol lot scaler, a buying pause in a
  consensus of outside warnings, or a permission for capitulation buys. Part of a high-VIX
  premium is just the rebound after losses, and the VIX prices the S&P, not the Nasdaq-100.
  Needs daily VIX (or VXN) closes; volatility ETFs stay excluded.
kind: algorithm
id: RK21
rank: 21
family: Volatility regime
roles: [sizer, entry_gate, regime_filter]
inputs: [vix_family, ohlcv_daily, implied_vol_single]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, sector_etfs]
project_fit: in_use
implemented: "yes"
strategy_ids: [hf_entry_gated, rk168_vix_term]
code: [research.strategies.vix_bands:vix_band, research.catalog.leads:vix_term_structure_regime]
related: [V12, RK168, RK22, RK2, Q15]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# VIX-Regime Conditional Equity Exposure

**Ledger ID RK21** · rank 21 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Change equity exposure when the VIX crosses historical percentiles. The rule can point either
way, and the evidence supports the contrarian direction: excess returns after the VIX is above
roughly its 80th–85th percentile have been much higher at 1- to 12-month horizons (Bansal &
Stivers 2023), which matches this project's finding that capitulation buying inside turbulent
regimes pays (L11). It needs daily VIX or VXN closes, both present. It is partly in use: V12
scales the champion's lots by an implied-volatility series (`implied_vol_exponent`), and the
risk governor's buying pause (four of five outside warnings, implied volatility among them)
is a deployed profile. VIX bands and the VIX/VIX3M term-structure lead are research code.
Verdict: in use as data; the caveat is the CSV's own: the VIX is a risk-neutral price of
volatility, not a forecast of direction, and part of its premium is the rebound after a fall.

## The rule

### As published (Copeland & Copeland 1999; Bansal & Stivers 2023)

```
p_t = percentile of VIX_t in its trailing 1-5-year history (data known at t)
defensive form:   exposure = high when p_t is low, reduced when p_t is high
contrarian form:  add exposure (or allow buying) when p_t > ~0.8, i.e. after spikes
always: act at the next session; the VIX is data only (no VIX futures or volatility ETFs)
```

Here: `vix_bands.bands_by_session(vix_close, edges, lag=1)` maps each session to a VIX band
applying the next session; V12's `implied_vol_exponent` scales lot size by the implied-vol
series' session change; `leads.vix_term_structure_regime` reads VIX against VIX3M.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Style / size rotation | large over small, value over growth after VIX rises | Copeland & Copeland 1999 |
| Term-structure regime | VIX / VIX3M backwardation as stress | RK168 (`rk168_vix_term`) |
| Implied-vol lot scaling | lots × (implied-vol change)^exponent | V12 |
| Consensus pause | one vote among five outside warnings | risk governor |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| VIX / VXN closes | `vix_family` | the percentile (required) | Cboe close, used the next session | present (`cboe_VIX.csv`, `cboe_VXN.csv`) | `tools/fetch_market_inputs.py` |
| The traded fund's bars | `ohlcv_daily` | the book | after the close | present | — |
| The fund's own implied vol | `implied_vol_single` | V12's scaling (optional) | session-over-session change | present (`engine/data/implied_vol_signal.py`; VIXY proxy) | — |
| VIX3M | `vix_term_structure` | the term-structure variant | as VIX | present | — |

## How it influences the outcome

* **Channel:** size (`sizer`, V12), buy permission (`entry_gate`, the governor's pause), or whole-
  book exposure (`regime_filter`).
* **Return / drawdown:** the defensive direction cuts exposure after spikes and misses rebounds;
  the contrarian direction buys into spikes, which needs the no-loss guard's patience.
* **With the grid:** a pause never sells; V12 changes new lots only. A VIX regime used as an exit
  would liquidate lots near panic lows, the direction the evidence argues against.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Implied-vol lot scaling | `implied_vol_exponent` on the HF strategies (V12) | allowed | built, measured in the champion lineage |
| Consensus buying pause | risk governor (`config/daily_ultimate_governed_tqqq.yaml`) | allowed | built, measured |
| VIX term-structure gate | `rk168_vix_term` on `hf_entry_gated` | allowed | built, unmeasured |
| Contrarian permission for reversal buys | Ultimate's turbulent sleeve only when VIX > its 80th percentile | allowed | not built |
| VIX futures or volatility ETFs | — | excluded | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | yes | published (Bansal & Stivers 2023, US equity premium) | in scope |
| `leveraged_etfs` | partly | measured (V12, risk governor on TQQQ) | in scope; VXN matches the Nasdaq-100 better |
| `sector_etfs` | partly | published for style/size rotation (Copeland & Copeland) | in scope |

## Evidence

### For

* **Copeland & Copeland (1999)**, *FAJ* 55(2): VIX changes lead style and size returns; a later
  replication (1990–2008) finds the style effect significant only at 30 days or more. (Abstract
  and summary.)
* **Bansal & Stivers (2023)**, SSRN: much higher excess equity returns follow implied volatility
  above a threshold near its 80th–85th percentile, at 1-, 3-, 6- and 12-month horizons,
  1990–2022. (Summary via Quantpedia.)

### Against, and what it means here

* A high VIX usually follows a fall, so part of the premium is the rebound (an actuarial
  commentary).
* Spikes cluster: the first spike in a crash is not the bottom (2008).
* The VIX measures S&P 500 options; VXN matches TQQQ's index.

### What this repository has measured

* **Contrarian mechanism on volatility, not the VIX:** inside detected turbulent spells, cash plus
  capitulation-close reversal buys was positive in 47 of 47 spells, 94–100% of reversal trades
  reaching target (ultimate-algorithm.md L11, L13).
* **Risk governor:** outside data, implied volatility among it, helps only as a broad buying pause
  (about two points of the reserve's drawdown, from one episode; nothing on Daily Ultimate); as a
  veto or override of the regime it cost return ([risk-governor.md](../research/risk-governor.md)).

## Evaluation

Not evaluated yet; data present. Pre-register `exposure` mode, decision = 1 while the VIX's
trailing 252-session percentile is below 0.8 (defensive) and its inverse (contrarian), on the
core spread; VXN for QQQ and TQQQ as a second form.

## Influence ranking

Unrated.

## Failure modes

1. **Defensive direction sells the bottom:** it cuts exposure exactly when forward returns are
   highest.
2. **Clustered spikes:** the contrarian buy arrives early in 2008-like crashes.
3. **Index mismatch:** S&P implied volatility for a Nasdaq-100 fund.

## Related and equivalent algorithms

* [VIX Futures Term-Structure Strategy](vix-futures-term-structure-strategy.md) (RK168): the
  term-structure variant (data only here).
* [Volatility Targeting](volatility-targeting-risk-scaling.md) (RK22): realised instead of
  implied volatility.
* V12 (implied-vol lot scaling), Q15 (VIX calculator, for a VXN from option quotes).

## Open questions

* Does a contrarian VIX permission improve Ultimate's turbulent-sleeve reversal buys?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Copeland, M. M., Copeland, T. E. (1999). "Market Timing: Style and Size Rotation Using the
  VIX." *Financial Analysts Journal* 55(2), 73–81. Abstract.
* Bansal, N., Stivers, C. (2023). "Time-Varying Equity Premia with a High-VIX Threshold." SSRN
  working paper. Summary via Quantpedia.
* This repository: ledger V12, Q15; `research/strategies/vix_bands.py`;
  `research/catalog/leads.py`; `research/strategies/risk_governor.py`;
  [ultimate-algorithm.md](../research/ultimate-algorithm.md);
  [risk-governor.md](../research/risk-governor.md).
