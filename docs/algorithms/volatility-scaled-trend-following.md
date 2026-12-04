---
name: volatility-scaled-trend-following
title: Volatility-Scaled Trend Following
description: >-
  A trend signal (TSMOM or a moving-average crossover) sized by target volatility over
  forecast volatility, so calm markets get more exposure and turbulent ones less. Reach for
  the scaling half as a lot or exposure sizer on a leveraged ETF, where volatility drag grows
  with σ²; the trend half adds little here. Out of sample, volatility-managed portfolios
  often fail to beat unmanaged ones, and forecasts lag jumps. Needs daily OHLC bars.
kind: algorithm
id: RK2
rank: 2
family: Trend / risk scaling
roles: [sizer, signal, regime_filter]
inputs: [ohlcv_daily, realized_volatility]
timeframe: daily
asset_classes: [futures, fx, index_etfs, leveraged_etfs, bond_etfs, commodity_etfs, sector_etfs]
project_fit: worth_testing
implemented: partial
strategy_ids: [catalog_exposure:tsmom, hf_entry_gated]
code: [research.catalog.trend_following:tsmom_weights, research.catalog.trend_following:pytrendfollow_position, research.strategies.gated_local_reference_sizing:GatedLocalReferenceSizing, research.strategies.catalog_exposure_sizing:CatalogExposureSizing]
related: [RK1, RK22, RK54, S4, S3, V18, V7, C-G3, X7, S2]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Volatility-Scaled Trend Following

**Ledger ID RK2** · rank 2 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Take a trend signal (RK1's, or a moving-average crossover) and size the position by
`target volatility / forecast volatility`. The time-series-momentum literature turns out to
be largely a literature on this scaling: remove it and the trend signal's alpha mostly
disappears (Kim, Tse & Wald 2016). The scaling has an independent case for **equities**
(volatility rises when prices fall) and a stronger one for a **3× daily-reset ETF**, whose
drag grows with the square of volatility (about 3σ² a year). It needs only daily bars. In
this repository the two halves are separate: the scaling is the `vol_target` lever on
`hf_entry_gated` (S4), measured on TQQQ under causal booking at 28.06% CAGR / 53.24% max
DD for the best return-over-drawdown setting against the control's 25.02% / 44.88%; the
combined long-or-cash rule runs as `catalog_exposure:tsmom`, unmeasured. Verdict: worth
testing as an exposure book; the caveat is Cederburg et al. (2020): real-time
volatility-managed portfolios usually fail to beat the unmanaged one.

## The rule

### As published (Moskowitz, Ooi & Pedersen 2012; Carver 2015)

```
position_t = signal_t × clamp( σ_target / σ̂_{t−1}, min, max )

signal_t   ∈ {+1, 0}        long-or-cash (this project); {+1, −1} as published
σ̂_{t−1}    volatility forecast from data through the previous session
σ_target   chosen once (40% per instrument in MOP; 10–12.5% for a portfolio)
```

| Choice | Published values | In this repository |
|---|---|---|
| Signal | sign of the 12-month return (MOP); EWMAC crossovers 8/32 … 64/256 (Carver) | `tsmom_weights`, `ewmac_forecasts` (research code) |
| Volatility forecast | EWMA variance, centre of mass 60 days (MOP); EWMA std, span 36 (Carver) | S3 estimators: close-to-close, Parkinson, Garman-Klass, Rogers-Satchell, **Yang-Zhang (default)** |
| Target | 40% per instrument (MOP), 12.5% portfolio (PyTrendFollow), 10% (Harvey et al.) | `vol_target`, annualised |
| Caps | leverage limits, position rounding (`chunk_trades`) | `vol_target_min` / `vol_target_max` (default 0.25 / 2.0); `max_exposure` on `catalog_exposure` |
| Rebalance | monthly (MOP), daily with a ~10% buffer (Carver) | per lot (S4); once a session (`catalog_exposure`, `rebalance_band`) |

### Why the scaling matters most for a leveraged ETF

A daily-reset fund with leverage *L* on an index with volatility σ returns, in logs and
ignoring fees and financing,

```
log(F_T / F_0) = L · log(S_T / S_0) − L(L − 1)/2 · ∫ σ_t² dt
```

(Avellaneda & Zhang 2010). For TQQQ the drag is **3σ² a year**: about 12% when the
Nasdaq-100 runs at 20% volatility, about 37% at 35%. Gayed & Bilello (2016) make the same
point empirically: leverage pays in low-volatility environments.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Scaling only (no trend gate) | always long, size = σ_target / σ̂ | Harvey et al. 2018; S4 here |
| Volatility-managed factors | scale by inverse last-month realised variance | Moreira & Muir 2017 (RK54) |
| Momentum scaled by its own volatility | scale a momentum portfolio by its forecast σ | Barroso & Santa-Clara 2015 |
| Ratio of fast to slow volatility | size by σ_slow / σ_fast instead of a fixed target | V7 here |
| Volatility-scaled grid step | widen the grid's step instead of shrinking lots | C-G3 here |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily OHLC bars | `ohlcv_daily` | the trend signal and range-based volatility (required) | known after the close; act next session | present | — |
| Realized volatility | `realized_volatility` | σ̂ (required) | from completed sessions only | present (`research/strategies/volatility_estimators.py`) | — |
| The market's bars | `benchmark_closes` | σ̂ and the signal from QQQ rather than TQQQ (optional, L15) | as daily closes | present | — |
| Implied volatility | `vix_family` | a forward-looking σ̂ (optional; V12 uses an implied-vol series) | lag one day | present (`cboe_VIX.csv`, `cboe_VXN.csv`) | — |

Everything needed is here; nothing was asked of the user.

## How it influences the outcome

* **Channel:** size (`sizer`) first; exposure timing (`signal`, `regime_filter`) through the
  trend half.
* **Return:** in calm markets it holds more than 1× of the target (capped), so it earns more
  in steady rallies; after volatility spikes it holds less and misses part of the rebound.
* **Drawdown:** thins the left tail (large losses arrive when volatility is already high and
  the position already small), but does nothing for a crash that starts from calm.
* **Turnover:** daily rescaling trades small amounts; a buffer cuts it.
* **With the grid and the no-loss guard:** as a lot sizer (S4) it never sells; it buys smaller
  lots when volatility is high, so the grid accumulates less inventory in a decline and
  harvests less on the rebound. As an exposure book, an excess over target is sold through a
  signal exit, which can realise a loss; that is why `catalog_exposure` requires
  `allow_signal_exit`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Lot sizer on the TQQQ grid | `hf_entry_gated` with `vol_target`, `vol_target_window`, `vol_target_estimator` (S4) | allowed | built; measured (below) |
| Long-or-cash vol-scaled exposure book | `catalog_exposure`, `catalog_signal: tsmom`, `catalog_params: "vol_target=0.4"` | allowed (signal exits) | built, unmeasured |
| Scaling on top of the Ultimate-RSP votes | volatility target on RSP's exposure (A4) | allowed | measured: lowered Calmar |
| Regime: trend half gating the grid | a `tsmom` trend regime (RK1) | allowed; each flip liquidates | not built |
| Published long/short futures portfolio | `tsmom_weights`, `pytrendfollow_position` | excluded: shorts, futures (X7, S2) | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `futures` | yes | published (MOP 2012; Hurst et al. 2017) | out of scope |
| `fx` | yes | published (MOP 2012) | out of scope |
| `index_etfs` | yes | published (Harvey et al. 2018: equities gain Sharpe from the leverage effect) | in scope |
| `leveraged_etfs` | yes, for the scaling | mechanism (3σ² drag) and measured (S4 on TQQQ) | in scope; the main case for it here |
| `bond_etfs` | partly | published (Harvey et al.: tails thinner, Sharpe unchanged for bonds) | in scope |
| `commodity_etfs` | partly | published (commodity futures in MOP; Harvey et al.) | in scope |
| `sector_etfs` | partly | mechanism (volatility clustering) | in scope |

## Evidence

### For

* **Kim, Tse & Wald (2016)**: MOP's alpha comes from the volatility-scaled returns; unscaled,
  TSMOM and buy-and-hold have similar returns and alphas. (Abstract and summaries.)
* **Harvey et al. (2018)**, 60+ assets back to 1926, 10% target, costs included: Sharpe ratios
  rise for equities and credit (the leverage effect) and extreme returns become rarer in every
  asset class. (Abstract and summaries.)
* **Moreira & Muir (2017)**: inverse-variance scaling raises Sharpe ratios for the market and
  most equity factors. **Barroso & Santa-Clara (2015)**: scaling momentum by its forecast
  volatility nearly doubles its Sharpe ratio and removes most of its crashes. (Abstracts.)
* **Baltas & Kosowski**: better estimators and a continuous signal cut turnover by over a
  third with no significant loss of performance. (Abstract.)

### Against, and what it means here

* **Cederburg, O'Doherty, Wang & Yan (2020)**, 103 equity strategies: in-sample alphas
  replicate, but real-time volatility-managed portfolios generally earn lower certainty
  equivalents and Sharpe ratios than the unmanaged ones. *For this project:* deflate every
  target × window × estimator tried; the in-sample winner is flattered.
* **Forecasts lag jumps.** A crash from a calm market (February 2018, February 2020) arrives
  at full size. *For this project:* `vol_target_max` caps the calm-market size.
* **RSP:** volatility targeting cut drawdown 54% (V18) with the edge in February–June 2020, and
  on top of the Ultimate-RSP votes it lowered Calmar in every case
  ([ultimate-rsp.md](../research/ultimate-rsp.md), A4).

### What this repository has measured

* **S4 on TQQQ, causal booking (2026-10-28, `config/probe_vol_target.yaml`):** control 25.02%
  CAGR / 44.88% max DD (return/DD 22.68); best return-over-drawdown at target 0.60, Yang-Zhang
  10 sessions: 28.06% / 53.24% (25.35); correction-optimal at target 0.45, Yang-Zhang 10:
  25.81% / 44.38% (24.73) (`implementation_status.csv`, RK22). The scaling moved return and
  drawdown together more than it improved their ratio.
* **V18 / A4 on RSP:** above.
* No measurement of the combined trend × scaling rule exists.

## Evaluation

Not evaluated yet; the data is present. The plan:

* **Form:** `exposure` mode, decision = 1{trailing 252-session return > 0} × min(1, 0.40 / σ̂),
  and the scaling alone (always-long × min(1, σ_target/σ̂)) as a second form, so the screen
  separates the two halves. Parameters: MOP's defaults first; σ_target 0.20 and 0.60.
* **Spread:** core seven; TQQQ also with σ̂ from QQQ.
* **A study, if earned:** `catalog_exposure:tsmom` on QQQ and TQQQ against buy-and-hold, the
  scaling alone and the NATR regime, measured as `docs/research/README.md` says, with the
  realised 3σ² drag avoided reported alongside (`research/catalog/excluded.py:daily_reset_path`).

## Influence ranking

Unrated.

## Failure modes

1. **Gap at low volatility.** Maximum exposure is held when the forecast is lowest, which is
   when a surprise does the most damage; the cap is the guard.
2. **Re-risking too early.** After a spike the forecast decays and exposure rises while the
   decline may still be running; a slow estimator or the trend gate delays it.
3. **Turnover and costs.** Daily rescaling trades every day; a buffer (`rebalance_band`,
   `chunk_trades`) is standard.
4. **Estimator error at regime breaks.** Overnight gaps defeat range-only estimators; S3
   defaults to Yang-Zhang for that reason.

## Related and equivalent algorithms

* [Time-Series Momentum](time-series-momentum-tsmom.md) (RK1): the trend half; the same
  published construction.
* [Volatility Targeting / Risk Scaling](volatility-targeting-risk-scaling.md) (RK22):
  equivalent to the scaling half alone; S4 is its implementation.
* [Volatility-Managed Factor Portfolio](volatility-managed-factor-portfolio.md) (RK54):
  variant, the same scaling on a factor portfolio.
* [ATR-Based Position Sizing](atr-based-position-sizing.md) (RK67): variant, sizing by a
  range-based volatility.
* V7 (vol-ratio lots), C-G3 (volatility-scaled step), V12 (implied-vol lots): variants on the
  grid.

## Open questions

* Scale on TQQQ's volatility or QQQ's (L15)? The ratio is the same up to *L*; the drag argument
  is about the index's σ.
* Cap at 1.0, or let grid lots exceed it in calm markets as `vol_target_max = 2.0` does?
* Is the trend gate worth its flips once the scaling is in place? Kim, Tse & Wald suggest its
  marginal value is small; A4 suggests the scaling's is small too on RSP.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Moskowitz, T., Ooi, Y. H., Pedersen, L. H. (2012). "Time Series Momentum." *Journal of
  Financial Economics* 104(2), 228–250. <https://doi.org/10.1016/j.jfineco.2011.11.003>.
  Abstract; the construction as transcribed in `research/catalog/trend_following.py`.
* Kim, A. Y., Tse, Y., Wald, J. K. (2016). "Time Series Momentum and Volatility Scaling."
  *Journal of Financial Markets* 30, 103–124. <https://doi.org/10.1016/j.finmar.2016.05.003>.
  Abstract and summaries.
* Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., Van Hemert, O. (2018).
  "The Impact of Volatility Targeting." *Journal of Portfolio Management* 45(1), 14–33.
  <https://doi.org/10.3905/jpm.2018.45.1.014>. Abstract and summaries.
* Moreira, A., Muir, T. (2017). "Volatility-Managed Portfolios." *Journal of Finance* 72(4),
  1611–1644. NBER w22208. Abstract.
* Cederburg, S., O'Doherty, M. S., Wang, F., Yan, X. (2020). "On the Performance of
  Volatility-Managed Portfolios." *Journal of Financial Economics* 138(1), 95–117. Abstract
  and summaries.
* Barroso, P., Santa-Clara, P. (2015). "Momentum Has Its Moments." *Journal of Financial
  Economics* 116(1), 111–120. Abstract.
* Baltas, N., Kosowski, R. "Demystifying Time-Series Momentum Strategies." SSRN 2140091.
  Abstract.
* Avellaneda, M., Zhang, S. (2010). "Path-Dependence of Leveraged ETF Returns." *SIAM Journal
  on Financial Mathematics* 1, 586–603. Abstract and the formula as restated in later work.
* Gayed, M., Bilello, C. (2016). "Leverage for the Long Run." Charles H. Dow Award paper.
  Summary.
* Carver, R. (2015). *Systematic Trading.* Harriman House; as implemented in
  chrism2671/PyTrendFollow (ledger S2).
* This repository: `research/strategies/gated_local_reference_sizing.py` (S4),
  `research/strategies/volatility_estimators.py` (S3),
  `research/strategies/catalog_exposure_sizing.py`, `config/probe_vol_target.yaml`,
  [ultimate-rsp.md](../research/ultimate-rsp.md) (A4).
