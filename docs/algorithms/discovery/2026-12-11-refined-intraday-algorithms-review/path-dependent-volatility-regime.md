---
candidate: D50
name: path-dependent-volatility-regime
title: Path-Dependent Volatility Regime
description: >-
  Guyon and Lekeufack's path-dependent volatility: tomorrow's volatility as a linear function of
  a kernel-weighted sum of past daily returns (the leverage effect) and the square root of a
  kernel-weighted sum of past squared returns. Reach for it as a daily volatility forecast for the
  regime's measure or the grid's step, built from close-to-close returns so the overnight gap
  counts. Needs only daily closes; published as a volatility forecast, never tested as a trading
  regime.
family: Regime / volatility forecasting
roles: [forecaster, regime_filter]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
proposed_fit: candidate
evidence: published
related: [N5, V17, RK195, D16, D20, RK22, S4]
aspect: regime
discovered: "2026-12-11"
batch: 2026-12-11-refined-intraday-algorithms-review
status: brief
---
# Path-Dependent Volatility Regime (D50)

Discovery brief for [algo-research](../../../../.claude/skills/algo-research/SKILL.md) ·
ledger entry D50 in [§8D](../../../algorithm_ledger.md#8d-discovery-batches) · batch
[2026-12-11-refined-intraday-algorithms-review](README.md)

## Why it is here

Every intraday challenger to NATR failed for the same stated reason: it missed the overnight gap
and flipped more (D16, D20, D35; market-state signals). PDV is built from daily close-to-close
returns, so the gap is in it, and it adds what NATR lacks: an asymmetric response, volatility
rising after falls (the trend term) and decaying on power-law kernels rather than a 10-session
window. The authors report it explains up to 90% of index implied-volatility variance and 65% of
future realised volatility's, beating the usual models out of sample. It matters if, as the
regime's measure (against its own trailing median, NATR's construction), it beats NATR(10) on
Calmar and 2022 with no more flips. It is ruled out if it agrees with NATR on nearly every
session, or if its trend term makes it a direction regime by another name (L1: direction
regimes reached Calmar 0.06-0.63).

## The rule as published

Guyon & Lekeufack (2023), *Quantitative Finance* 23(9), 1221-1258. Abstract read; the form
below is the list's summary of the model, not checked against the full text.

```text
r[i]     = daily return of the index (close to close)
R1[t]    = sum_{i<=t} K1(t - t_i) * r[i]               trend (leverage) feature
Sigma[t] = sqrt( sum_{i<=t} K2(t - t_i) * r[i]^2 )      volatility feature
sigma_hat[t+1] = b0 + b1 * R1[t] + b2 * Sigma[t]        (b1 < 0)
K1, K2   = power-law kernels in the paper (the list proposes two-exponential approximations,
           the paper's 4-factor Markovian form)
fit by least squares on a training set; the list refits every 21 sessions, walk-forward

Here: x[t] = sigma_hat[t+1] of QQQ (or the fund); regime turbulent when x[t] is above its
trailing 100-session median, as NATR's rule; decide at close t, act at t+1
```

- **Data tested on:** equity indexes (S&P 500 and others), implied and realised volatility
  (abstract); periods not read.
- **Long/short and leverage:** none; a forecasting study.
- **Costs and turnover:** not applicable.
- **Out-of-sample design:** train/test splits across indexes (abstract).
- **Headline result:** up to 90% of implied-volatility variance and up to 65% of (noisy) future
  daily realised volatility's explained by past returns; outperforms existing models across
  indexes and train/test sets (abstract).

### Variants

| Variant | What changes | Source |
|---|---|---|
| Implied-volatility target | fit to VIX/VXN rather than realised volatility | Guyon & Lekeufack 2023 |
| GJR-GARCH(1,1) | the classical asymmetric forecast; the list's fallback | Glosten, Jagannathan & Runkle 1993 (RK195's family) |
| Grid-step forecaster | sigma_hat feeds C-G3's step instead of the regime | the list |

## The form the owner's rules allow

A volatility measure for the regime (the trigger for the regime exit, as NATR is) or a forecast
for the step and for S4's sizing. No instrument or sale rule changes.

## Inputs

| Input | Key | Required? | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes of QQQ (and the fund) | `ohlcv_daily` | required | features through close t; coefficients fitted on data before the refit date | present on the owner's machine (warehouse; Yahoo closes in `data/external/`); absent in this cloud checkout | `python tools/fetch_market_inputs.py --provider yahoo ...` or the warehouse |
| VXN or VIX (implied variant) | `ohlcv_daily` | optional | known at the close | present on the owner's machine (`data/external/`, the VIX family) | - |

## Evidence

### For

* **Guyon & Lekeufack (2023)**, *Quantitative Finance* 23(9): see above. [checked: abstract]
* **Nutz & Riveros Valdevenito (2024)**, *Finance and Stochastics*, and Andrès & Jourdain
  (arXiv 2408.02477) study the model's mathematics (existence, uniqueness): evidence of uptake,
  not of trading value. [checked: secondary]

### Against

* No out-of-sample replication by other authors on realised volatility was found in one search.
* The trend term is a weighted sum of past returns, a time-series-momentum-like feature; as a
  regime it may inherit the whipsaws of direction regimes (L1).

### Red flags and gaps

* A volatility forecast is not a drawdown forecast: the regime needs the measure to separate
  bad periods better than NATR.
* NATR includes the intraday range; PDV uses closes only. Check that it does not lag NATR on
  intraday-driven crashes.

## Closest existing entries

| ID | Relationship | Why |
|---|---|---|
| N5 / V17 | variant | the NATR regime; D50 swaps in a forecast with asymmetry and long memory |
| RK195 | variant | GARCH forecast for mean-reversion bands and the step; PDV is a different, regression-based model |
| D16, D20 | distinct | intraday HAR and bipower regimes, rejected for missing the overnight gap; D50 uses close-to-close returns |
| RK22 / S4 | distinct | volatility targeting of size; PDV could be its forecast |

## Evaluation sketch

- **Form:** exposure (long-or-cash on the regime) as the screen; the regime exit on Daily
  Ultimate's TQQQ book as the study.
- **Parameters:** two-exponential kernels fitted walk-forward every 21 sessions on an expanding
  window (252-session minimum), regime against the 100-session median. Alternatives: (a) Sigma
  term only (no trend term), which isolates the asymmetry's contribution; (b) the 252-session
  median; (c) GJR-GARCH in the same slot.
- **Assets:** regime from QQQ applied to TQQQ, QQQ, SPY; each fund's own regime beside it.
- **What would count:** Calmar and 2022 better than NATR with no more flips, and variant (a)
  worse than the full model (so the asymmetry is what helps).

## Open questions

* Read the full text: the kernels' fitted parameters, whether realised-volatility forecasts use
  close-to-close or intraday targets, and the test periods.
* Agreement with NATR: count the sessions where the regimes differ before spending a study.

## References

* Guyon, J., Lekeufack, J. (2023). "Volatility is (mostly) path-dependent." *Quantitative
  Finance* 23(9), 1221-1258. https://doi.org/10.1080/14697688.2023.2221281 [checked: abstract]
* Glosten, L. R., Jagannathan, R., Runkle, D. E. (1993). "On the relation between the expected
  value and the volatility of the nominal excess return on stocks." *Journal of Finance* 48(5),
  1779-1801. [checked: cited only]
