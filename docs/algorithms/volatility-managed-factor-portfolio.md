---
name: volatility-managed-factor-portfolio
title: Volatility-Managed Factor Portfolio
description: >-
  Scale a factor portfolio (market, value, momentum) by the inverse of its recent variance;
  in-sample it raises Sharpe ratios and nearly removes momentum crashes. Out of scope on
  long/short factors; the mechanism is the same as volatility targeting on this project's own
  book (S4, RK22), and the downside-volatility variant is a cheap extension of its
  estimators. Real-time versions across 103 strategies generally lost to the unmanaged ones.
  Needs daily returns of the portfolio being scaled.
kind: algorithm
id: RK54
rank: 54
family: Exposure scaling
roles: [sizer]
inputs: [ohlcv_daily, realized_volatility, factor_returns]
timeframe: monthly
asset_classes: [stock_universe, index_etfs, leveraged_etfs, fx]
project_fit: reference_only
implemented: partial
strategy_ids: [hf_entry_gated]
code: [research.strategies.gated_local_reference_sizing:GatedLocalReferenceSizing]
related: [RK22, RK2, RK6, S4, S3]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Volatility-Managed Factor Portfolio

**Ledger ID RK54** · rank 54 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Scale a factor portfolio by the inverse of its recent variance. Moreira & Muir (2017) found this
raises Sharpe ratios for most factors because volatility rises without a matching rise in expected
return; for momentum, scaling by its own volatility nearly doubles the Sharpe ratio and removes most
crashes (Barroso & Santa-Clara 2015). The out-of-sample critique is serious: implemented in real
time across 103 strategies it generally did not beat the unmanaged versions (Cederburg et al. 2020).
It needs the scaled portfolio's daily returns; factor returns are not in the repository. Long/short
factors are out of scope; the mechanism is built only for the grid (S4's `vol_target`, RK22).
Verdict: reference only; the one idea worth carrying is Wang & Yan's downside-volatility scaling as
an S3 estimator.

## The rule

### As published (Moreira & Muir 2017)

```
w_t = c / sigma^2_{t-1}           # previous month's realized variance of the factor
managed return = w_t x factor return_t; c chosen so the managed and unmanaged volatilities match
variants: scale by volatility (not variance); by downside volatility; cap the leverage
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Risk-managed momentum | momentum's own forecast σ | Barroso & Santa-Clara 2015 |
| Downside volatility | semi-variance instead of variance | Wang & Yan 2021 |
| Dynamic scaling | forecast mean and variance | Daniel & Moskowitz 2016; Hanauer & Windmüller 2023 |
| On this book | lots × target / realised σ | S4 (RK22) |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| The portfolio's daily returns | `ohlcv_daily` | realised variance (required) | last month's, known at month end | present for ETFs and the grid's own equity | — |
| Realized volatility | `realized_volatility` | σ² | trailing window | present | — |
| Factor returns | `factor_returns` | the published factor portfolios | known at period end | missing | Ken French / AQR (ask the user) |

## How it influences the outcome

* **Channel:** size (`sizer`).
* **Return / drawdown:** cuts exposure after volatility spikes; misses rebounds.
* **With the grid:** only through S4 (lot size), which never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Volatility-scaled grid lots | `hf_entry_gated` `vol_target` (S4) | allowed | built, measured (RK22) |
| Downside-volatility estimator | a semi-variance option in `volatility_estimators.py` | allowed | not built |
| Scaled long/short factors | — | excluded | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe` (factors) | in sample yes | published (Moreira & Muir 2017) | long/short out of scope |
| `index_etfs`, `leveraged_etfs` | as volatility targeting | measured (S4, V18) | in scope |
| `fx` | yes (carry) | published (Moreira & Muir 2017) | out of scope |

## Evidence

### For

* **Moreira & Muir (2017)**, *Journal of Finance* 72(4): managed market, value, momentum,
  profitability, ROE, investment, BAB and FX carry produce large alphas. (Abstract.)
* **Barroso & Santa-Clara (2015)**: risk-managed momentum nearly doubles the Sharpe ratio and
  practically eliminates crashes. (Abstract.)
* **Wang & Yan (2021)**, *JBF* 131: downside-volatility scaling beats total-volatility scaling.
  (Abstract.)
* **Hanauer & Windmüller (2023)**, *JBF* 148, 106712 (the CSV's reference): volatility-scaled,
  semi-volatility-scaled and dynamically scaled momentum all reduce crashes, Sharpe ratios roughly
  double plain momentum's, US and international. (Record and secondary summaries.)

### Against, and what it means here

* **Cederburg, O'Doherty, Wang & Yan (2020)**, *JFE* 138(1): across 103 strategies, real-time
  versions generally earn lower certainty equivalents and Sharpe ratios; the spanning regressions are
  unstable. (Abstract.)
* Misses rebounds after spikes (the CSV's caveat).

### What this repository has measured

The mechanism on this book: S4 on TQQQ (see [RK22](volatility-targeting-risk-scaling.md)) moved
return and drawdown together more than it improved their ratio.

## Evaluation

Not evaluated as a factor rule (out of scope; `factor_returns` missing). The in-scope mechanism is
RK22's.

## Influence ranking

Unrated.

## Failure modes

1. **Real-time instability** of the scaling constant and weights.
2. **Missed rebounds.**

## Related and equivalent algorithms

* [Volatility Targeting](volatility-targeting-risk-scaling.md) (RK22): equivalent mechanism on one
  asset.
* [Volatility-Scaled Trend Following](volatility-scaled-trend-following.md) (RK2).
* [12-1 Momentum](12-1-momentum-skip-month.md) (RK6): the factor scaled in Barroso & Santa-Clara.

## Open questions

* Does a downside-volatility estimator improve S4 on TQQQ?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Moreira, A., Muir, T. (2017). "Volatility-Managed Portfolios." *Journal of Finance* 72(4),
  1611–1644. NBER w22208. Abstract.
* Barroso, P., Santa-Clara, P. (2015). "Momentum Has Its Moments." *Journal of Financial Economics*
  116(1), 111–120. Abstract.
* Wang, F., Yan, X. (2021). Downside-volatility-managed portfolios. *Journal of Banking & Finance*
  131, 106198. Abstract.
* Cederburg, S., O'Doherty, M. S., Wang, F., Yan, X. (2020). "On the Performance of
  Volatility-Managed Portfolios." *Journal of Financial Economics* 138(1), 95–117. Abstract.
* Hanauer, M. X., Windmüller, S. (2023). "Enhanced momentum strategies." *Journal of Banking &
  Finance* 148, 106712. <https://doi.org/10.1016/j.jbankfin.2022.106712> (the CSV's reference).
  Record and summaries.
