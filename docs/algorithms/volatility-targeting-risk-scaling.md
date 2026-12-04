---
name: volatility-targeting-risk-scaling
title: Volatility Targeting / Risk Scaling
description: >-
  Scale each new position by target volatility over recent realized volatility, so calm
  markets get bigger lots and wild ones smaller. Reach for it as the grid's lot sizer on a
  leveraged ETF, where drag grows with σ²; built as `vol_target` on `hf_entry_gated` and
  measured on TQQQ: it moves return and drawdown together more than it improves their ratio.
  Real-time volatility management often fails to beat the unmanaged book, and it never
  protects against gaps. Needs daily OHLC bars.
kind: algorithm
id: RK22
rank: 22
family: Exposure scaling
roles: [sizer, risk_overlay]
inputs: [ohlcv_daily, realized_volatility]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, bond_etfs, commodity_etfs, sector_etfs, futures, fx]
project_fit: in_use
implemented: "yes"
strategy_ids: [hf_entry_gated]
code: [research.strategies.gated_local_reference_sizing:GatedLocalReferenceSizing, research.strategies.volatility_estimators:SessionVolatility]
related: [RK2, RK54, RK67, S4, S3, V18, V7, V12]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Volatility Targeting / Risk Scaling

**Ledger ID RK22** · rank 22 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Scale exposure so the book's expected volatility stays near a target: more when markets are
calm, less when they are wild. It is the scaling half of RK2 used on its own. For equities it
has a structural reason to work (volatility rises when prices fall, so smaller positions arrive
before the worst days), and for TQQQ a reason to matter more (daily-reset drag of about 3σ² a
year). It needs only daily bars. It is built as S4 (`vol_target` on `hf_entry_gated`, Yang-Zhang
realised volatility from completed sessions) and measured on TQQQ under causal booking: control
25.02% CAGR / 44.88% max DD; best return-over-drawdown at target 0.60, Yang-Zhang 10 sessions,
28.06% / 53.24%; correction-optimal at target 0.45, 25.81% / 44.38%. On RSP it cut drawdown 54%
(V18) but lowered Calmar on top of the Ultimate-RSP votes (A4). Verdict: in use as a lever; the
caveat is that it changes lot size, not the shape of a correction.

## The rule

### As published (Harvey et al. 2018; Moreira & Muir 2017)

```
sigma_hat_t = annualised realized volatility over the last N completed sessions (N = 10-60)
exposure_t  = clamp(sigma_target / sigma_hat_t, lo, hi)        # hi <= 1 for an unlevered book
grid form (S4): every new lot's size x exposure_t; existing lots untouched
```

S4's parameters: `vol_target` (annualised), `vol_target_days`, `vol_target_estimator`
(close-to-close, Parkinson, Garman-Klass, Rogers-Satchell, Yang-Zhang), `vol_target_min` /
`vol_target_max` (0.25 / 2.0).

### Variants

| Variant | What changes | Source |
|---|---|---|
| Inverse variance, monthly | scale by 1 / last month's variance | Moreira & Muir 2017 (RK54) |
| Trend × scaling | a trend gate on top | RK2 |
| Fast/slow ratio | σ_slow / σ_fast | V7 |
| Implied volatility | scale by implied, not realised | V12 (RK21) |
| ATR sizing | range-based σ | RK67 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily OHLC | `ohlcv_daily` | the estimators (required) | completed sessions only | present | — |
| Realized volatility | `realized_volatility` | σ̂ (required) | trailing window | present (`volatility_estimators.py`) | — |
| The market's bars | `benchmark_closes` | σ̂ from QQQ (optional, L15) | as above | present | — |

## How it influences the outcome

* **Channel:** size (`sizer`); applied to the book's total exposure it is a `risk_overlay`.
* **Return:** higher in calm rallies (lots up to 2×), lower after spikes.
* **Drawdown:** a higher target raised CAGR to about 29.4% but pushed max drawdown to about 60–64%
  (target 0.75); the correction-optimal target cut drawdown slightly.
* **With the grid and the no-loss guard:** it never sells; it changes how much inventory a decline
  accumulates, not when lots exit. It cannot change a correction's shape.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid lot sizer | `hf_entry_gated`, `vol_target: 0.45`, `vol_target_days: 10`, `vol_target_estimator: yang_zhang` | allowed | built, measured on TQQQ |
| Exposure book target | `catalog_exposure:tsmom` (with the trend gate) | allowed | built, unmeasured |
| Exposure scaling on RSP | V18 | allowed | measured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | yes | published (Harvey et al. 2018); measured (V18 on RSP) | in scope |
| `leveraged_etfs` | yes | measured (S4 on TQQQ) | in scope |
| `bond_etfs`, `commodity_etfs` | partly | published (Harvey et al.: tails thinner, Sharpe unchanged) | in scope |
| `sector_etfs` | partly | mechanism (volatility clustering) | in scope |
| `futures`, `fx` | yes | published | out of scope |

## Evidence

### For

* **Harvey et al. (2018)**, *JPM* 45(1): Sharpe ratios rise for equities and credit; extreme
  returns fall in every asset class. (Abstract.)
* **Moreira & Muir (2017)**: inverse-variance scaling raises Sharpe ratios for the market and most
  factors. (Abstract.)

### Against, and what it means here

* **Cederburg et al. (2020)**, 103 strategies: real-time volatility management generally did not
  beat the unmanaged portfolio. (Abstract.)
* De-risks after a fall and re-risks after calm; no gap protection.

### What this repository has measured

* **S4 on TQQQ** (2026-10-28, `config/probe_vol_target.yaml`, `intrabar_fill=causal`, 12
  combinations, 2,720 sessions): control 25.02% / 44.88% / ret-DD 22.68; target 0.60 YZ-10
  28.06% / 53.24% / 25.35; target 0.45 YZ-10 25.81% / 44.38% / 24.73. Yang-Zhang beat
  close-to-close (overnight gaps) and 10 sessions beat 20 (ledger RK22).
* **V18 on RSP:** drawdown −54%, edge in February–June 2020; **A4:** on top of the Ultimate-RSP
  votes it lowered Calmar in every case.
* No side-by-side with V11's drawdown throttle on equal footing yet (different base configs).

## Evaluation

Not evaluated with the isolated screen. A constant multiplier has no timing, so the screen's
exposure-matched null would report its timing skill only; use `exposure` mode with decision =
min(2, σ_target / σ̂) and `--max-exposure 2`, targets 0.45 and 0.60, Yang-Zhang 10. The engine
measurement above is the one to quote.

## Influence ranking

Unrated. The engine measurement above is a study-level result.

## Failure modes

1. **Gap at low volatility:** the biggest lots are held when a surprise hurts most.
2. **Re-risking too early** after a spike decays.
3. **Selection:** the best of 12 combinations is flattered; deflate.

## Related and equivalent algorithms

* [Volatility-Scaled Trend Following](volatility-scaled-trend-following.md) (RK2): this plus a
  trend gate.
* [Volatility-Managed Factor Portfolio](volatility-managed-factor-portfolio.md) (RK54): the same
  scaling on factors.
* [ATR-Based Position Sizing](atr-based-position-sizing.md) (RK67): equivalent with a range-based σ.
* S3 (estimators), S4 (implementation), V7, V12, V18.

## Open questions

* Does it beat V11's drawdown throttle on the same base config?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., Van Hemert, O. (2018).
  "The Impact of Volatility Targeting." *Journal of Portfolio Management* 45(1), 14–33.
  Abstract.
* Moreira, A., Muir, T. (2017). "Volatility-Managed Portfolios." *Journal of Finance* 72(4),
  1611–1644. Abstract.
* Cederburg, S., O'Doherty, M. S., Wang, F., Yan, X. (2020). *Journal of Financial Economics*
  138(1), 95–117. Abstract.
* RK2's page has the full discussion and the leveraged-ETF drag formula.
