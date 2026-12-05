---
candidate: D5
name: high-frequency-tail-risk-premium
title: High-frequency tail risk premium
description: >-
  Each day, prices that day's 5-minute index returns under a minimum-discrepancy risk-neutral
  measure and takes the gap between risk-neutral and physical expected shortfall: how much
  investors pay for left-tail protection, not how large the tail is. Reach for it as a filter
  on the regime's calm re-entry (re-enter when the premium is high), from QQQ or SPY minute
  bars already here. It predicts the next day only; weekly and monthly horizons show nothing.
family: Regime / intraday tail risk
roles: [regime_filter, forecaster, entry_gate, signal]
inputs: [ohlcv_intraday, risk_free_rate, ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, stock_universe]
proposed_fit: candidate
evidence: published
related: [D2, N5, V17, RK21, RK130, C-S6, D6]
aspect: regime
discovered: "2026-12-04"
batch: 2026-12-04-tail-risk-review
status: brief
---
# High-frequency tail risk premium (D5)

Discovery brief for [algo-research](../../../../.claude/skills/algo-research/SKILL.md) ·
ledger entry D5 in [§8D](../../../algorithm_ledger.md#8d-discovery-batches) · batch
[2026-12-04-tail-risk-review](README.md)

## Why it is here

The losses the regime books still take come from flips (L7) and calm re-entry inside a bear
(L8, L12). NATR measures the size of physical volatility. Almeida et al. show that the
physical size of the day's tail has no one-day return skill, while the *premium* investors put
on it does: a high premium predicts a higher next-day return. If the premium separates a real
calm from a complacent lull inside a bear, it could gate re-entry better than the bear filter's
distance from the high. It matters if gating NATR's calm re-entry on it improves TQQQ's Calmar
and 2022 without costing more than a point of CAGR to delayed re-entry. It is ruled out if its
day-to-day noise adds flips, or if its one-day horizon carries no information about the weeks a
re-entry commits to. Every direction forecast tried here so far (TFT, Chronos-2) has failed.

## The rule as published

Almeida, Ardison, Freire, Garcia & Orłowski (2024), Section II (equations 2-3 and the
minimum-discrepancy problem); defaults from Section III.

```text
R[t,i]   = 5-minute S&P 500 index returns in the regular session of day t (N ~ 78)
s_alpha  = the alpha-quantile of day t's returns (alpha = 0.2)
ES_P[t]  = E_P[(s_alpha - R)+]       physical expected shortfall, the mean over day t's returns
m[t,i]   = minimum-discrepancy pricing kernel for day t: minimise a Cressie-Read discrepancy
           (gamma = -3) subject to pricing the index and the risk-free asset; the paper's
           baseline also restricts the day's implied equity premium to be non-negative
ES_Q[t]  = E_Q[(s_alpha - R)+]       = mean of m[t,i] * (s_alpha - R[t,i])+
DES[t]   = ES_Q[t] - ES_P[t]          the tail risk premium
Decide at day t's close; it predicts the excess return of day t+1.
```

- **Data tested on:** S&P 500 index, 5-minute (TickData), January 2004 to December 2018; excess
  returns over the 3-month T-bill (Kenneth French). Also Fama-French characteristic-sorted
  portfolios.
- **Long/short and leverage:** none in the forecasts. The out-of-sample utility test holds the
  index with weights in [0, 1] or [0, 2], the rest in the risk-free asset.
- **Costs and turnover:** not deducted in the utility test.
- **Out-of-sample design:** expanding-window forecasts from three start dates, re-estimated
  daily, monthly or annually; Clark-West tests; certainty-equivalent gains for a mean-variance
  investor with relative risk aversion 3.
- **Headline result:** one day ahead, DES has a coefficient of 7.50 (s.e. 2.90; adjusted R²
  0.73%), and 8.83 with controls (R² 2.03%). Physical ES (0.17, s.e. 0.77), the VRP, realised and
  jump variance, and option-based left-tail variance (LTV -0.10, s.e. 0.07) are insignificant.
  Out-of-sample R² is positive in most specifications (up to 1.56%), with certainty-equivalent
  gains of several percent a year (Table 3, up to 12.61%). At 5 and 21 days no variable is
  significant (Table C.1).

### Variants

| Variant | What changes | Source |
|---|---|---|
| Cross-sectional risk-neutral tail risk | the common component of tail risk across 875 stocks' 5-minute returns; predicts the equity and variance risk premia at short horizons | Almeida, Freire, Garcia & Hizmeri (2026) |
| Unrestricted kernel | no non-negative equity-premium restriction (Section IV.B) | the same paper |
| alpha = 0.10, or gamma = -2 | a deeper tail, a different discrepancy | the scout's alternatives |

## The form the owner's rules allow

As published, it is a forecast, not a trade, and it needs only the index's own minute bars, so
nothing is lost. Its uses here:

1. **Calm re-entry filter** on Ultimate's book: after a NATR regime exit, return to calm only
   when NATR is calm *and* DES is above its trailing 100-session median. This is the scout's
   proposal and the use worth a study.
2. **Buy gate**: pause grid buys when DES is low, as an entry refinement (L3).
3. **Feature** for a meta-label or the morning risk report, where a one-day horizon matches the
   decision.

## Inputs

| Input | Key | Required? | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| QQQ or SPY 5-minute returns (from minute bars) | `ohlcv_intraday` | required | day t's DES is known after its 16:00 close; act on day t+1 | present (QQQ, SPY, TQQQ in the warehouse) | - |
| 3-month T-bill rate | `risk_free_rate` | required (tiny at 5 minutes) | FRED publishes the next day: lag it one session | present (`fred_DGS3MO.csv`) | - |
| QQQ daily bars, for NATR and the comparison | `ohlcv_daily` | required | known after the close | present | - |

The paper uses the S&P 500 index. QQQ is the natural market for TQQQ's regime (L15), so run SPY
as the published case and QQQ as the transfer.

## Evidence

### For

* **Almeida, Ardison, Freire, Garcia & Orłowski (2024)**, *JFQA* 59(8): the tail risk premium
  from intraday S&P 500 returns predicts the market equity and variance risk premia and
  characteristic-sorted portfolio returns, robust to variance, tail-risk and risk-premium
  controls. The physical tail measure does not predict. Figures as in "Headline result" above.
  [checked: full text]
* **Almeida, Freire, Garcia & Hizmeri (2026)**, *Review of Finance* 30(6): the risk-neutralised
  common component of tail risk across 875 stocks' 5-minute returns predicts the equity and
  variance risk premia at short horizons, and the physical counterpart is weaker and generally
  subsumed. [checked: abstract]

### Against

* **The same paper, Table C.1**: at 5- and 21-day horizons no variable, this one included,
  predicts market returns. The signal is one day long. [checked: full text]
* **This project's lessons**: direction forecasts have not helped (the TFT's mean has rank
  correlation -0.011 to +0.011 with the outcome; Chronos-2 has no direction skill), and outside
  data used as a veto on the regime cost return (risk-governor study). A re-entry filter is a
  veto on NATR's calm reading. [checked: secondary] (this repository's studies)

### Red flags and gaps

* No independent replication found. Both papers are by overlapping authors (the scout's query
  and one search here).
* The sample ends in 2018: no 2020, 2022 or post-0DTE evidence. Dealer hedging changed intraday
  return shapes after 2022.
* The effect is small (adjusted R² under 1% alone). Daily noise in DES could add regime flips;
  the scout's 3-session EMA alternative exists to test that.
* The per-day kernel is a small convex optimisation on about 78 returns. Check its numerical
  stability on short days (13:00 closes) and days with few negative returns.

## Closest existing entries

| ID | Relationship | Why |
|---|---|---|
| D2 | distinct | the same input (5-minute index returns), but D2 measures the physical asymmetry of variance; this prices the tail under a risk-neutral kernel |
| N5 / V17 | distinct | the NATR regime: physical volatility size, which this paper finds has no one-day skill |
| RK21 | distinct | VIX-level regime: an implied measure from options, not from intraday returns |
| RK130 | distinct | an EVT tail-risk governor on the physical tail |
| C-S6 | distinct | conditional skewness of daily returns as a sizing throttle |
| D6 | distinct | option-implied left jump tail; this paper finds it has no one-day power |

## Evaluation sketch

- **Form:** exposure (long-or-cash: hold the asset on day t+1 when DES[t] is above its trailing
  100-session median), with DES computed from SPY's or QQQ's minute bars and passed as an
  `--extra` with lag 0 (known at the close it is dated). The re-entry filter itself is
  engine-only: a study on Ultimate's book, NATR calm AND DES above its median.
- **Parameters:** the published default first (alpha 0.2, gamma -3, the non-negative premium
  restriction). Alternatives: (a) alpha 0.10; (b) gamma -2; (c) a 3-session EMA of DES before
  the median test.
- **Assets:** DES from SPY (published) and QQQ (transfer), applied to TQQQ QQQ SPY IWM TLT GLD
  AAPL. NATR(10)/median-100 alone is the comparison.
- **What would count:** a moderate tier or better on the screen, then, in the study, a better
  Calmar and 2022 for the NATR+DES re-entry than for NATR alone, with no more flips and CAGR
  within a point.

## Open questions

* Implement the kernel from Section II exactly: the moment conditions, the non-negative premium
  restriction and the dual problem. The scout's dual formula is a lead, not checked against the
  paper's equations.
* Session coverage: does the warehouse hold full regular-session minute bars for SPY and QQQ
  back to 2016, and earlier for 2008 and 2011?
* Does a one-day predictor carry any information about a re-entry that commits for weeks? Test
  DES's mean over the following 5-20 sessions before building the filter.

## References

* Almeida, C., Ardison, K., Freire, G., Garcia, R., Orłowski, P. (2024). "High-Frequency Tail
  Risk Premium and Stock Return Predictability." *Journal of Financial and Quantitative
  Analysis* 59(8), 3633-3670. https://doi.org/10.1017/S0022109023001199 [checked: full text]
* Almeida, C., Freire, G., Garcia, R., Hizmeri, R. (2026). "Tail Risk and Asset Prices in the
  Short-Term." *Review of Finance* 30(6), 1895-1935. https://doi.org/10.1093/rof/rfag014
  [checked: abstract]
* Bollerslev, T., Todorov, V., Xu, L. (2015). "Tail risk premia and return predictability."
  *Journal of Financial Economics* 118(1), 113-134. https://doi.org/10.1016/j.jfineco.2015.02.010
  [checked: abstract]
