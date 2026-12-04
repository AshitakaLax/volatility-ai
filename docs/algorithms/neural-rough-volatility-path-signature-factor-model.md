---
name: neural-rough-volatility-path-signature-factor-model
title: Neural Rough Volatility Path Signature Factor Model
description: >-
  Describe each asset's recent path, including its volatility's roughness, by its path signature
  (iterated integrals from rough path theory) and use those features as factors or as inputs to a
  signature-linear trading rule with a dynamic mean-variance solution (Futter, Horvath & Wiese).
  As a factor model it needs a stock universe; as a single-asset input it would be one more weak
  ML feature. Signature dimension grows fast with depth. Research code only. Needs daily closes.
kind: algorithm
id: RK328
rank: 328
family: Rough paths / factor models
roles: [forecaster, allocator]
inputs: [multi_asset_closes, realized_volatility, trained_model]
timeframe: daily
asset_classes: [stock_universe, individual_stocks, index_etfs]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.cross_section:signature_trading, research.catalog.cross_section:rough_hurst]
related: [RK103, RK291, RK9]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Neural Rough Volatility Path Signature Factor Model

**Ledger ID RK328** · rank 328 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Describe each asset's recent path, including its volatility's roughness, by its signature and use those
features as factors. The firmest result in this direction is signature trading (Futter, Horvath & Wiese
2023): a strategy linear in the signature of the joint signal-price path, with an explicit dynamic
mean-variance solution that can include drawdown control, tested on synthetic and market data. Volatility is
"rough" (log realised volatility behaves like fractional Brownian motion with H near 0.1; Gatheral, Jaisson &
Rosenbaum 2018). It needs daily closes and fitting. `cross_section.signature_trading` and `rough_hurst` are
research code. Verdict: not useful here: the factor form needs a stock universe, and a single-asset signature
input would share V13's weak-signal problem. The CSV's reference (arXiv 2102.05678) is an astrophysics paper.

## The rule

```text
path X_t = (time, log price, signal) over a trailing window; signature S(X) truncated at depth m
strategy: position_t = <l, S(X)_[0,t]>, l solved in closed form for a dynamic mean-variance objective (with drawdown control)
factor form: cross-sectional regressions of returns on signature features
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Kernel learning | signature kernels | Futter, Muca Cirone & Horvath 2025 |
| Rough-volatility Hurst | H of log realised volatility | `rough_hurst`; Gatheral et al. 2018 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Closes | `multi_asset_closes` | paths (required) | trailing window | present for ETFs | — |
| Realized volatility | `realized_volatility` | roughness | trailing | present | — |
| Fitted functional | `trained_model` | l | walk-forward | research code | — |

## How it influences the outcome

* **Channel:** a path-feature `forecaster`; in factor form, an `allocator`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Signature trading on one fund | `cross_section.signature_trading` | allowed | research code |
| Signature factor model | — | needs a stock universe | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | market examples | published (Futter et al. 2023) | in scope; universe missing |
| `index_etfs` | mechanism | in scope |

## Evidence

### For

* **Futter, Horvath & Wiese (2023)**, arXiv 2308.15135: signature trading with explicit mean-variance and
  drawdown control; momentum and pairs examples. (Abstract.)
* **Futter, Muca Cirone & Horvath (2025)**: kernel and signature approaches beat Markovian methods for
  path-dependent dynamics. (Abstract.)
* **Gatheral, Jaisson & Rosenbaum (2018)**, *Quantitative Finance* 18(6): volatility is rough. (Standard
  reference.)

### Against, and what it means here

* Feature dimension grows with depth; long samples needed.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; not a candidate.

## Influence ranking

Unrated.

## Failure modes

1. **Overfitting** high-dimensional features on short histories.

## Related and equivalent algorithms

* [Hurst Regime Gate](hurst-exponent-trend-mean-reversion-regime-gate.md) (RK103),
  [Gradient-Boosted Trees](gradient-boosted-trees-return-prediction.md) (RK291),
  [Fama–French Five-Factor](fama-french-five-factor-model-portfolio.md) (RK9).

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Futter, O., Horvath, B., Wiese, M. (2023). "Signature Trading." <https://arxiv.org/abs/2308.15135>.
  Abstract.
* Futter, O., Muca Cirone, N., Horvath, B. (2025). "Kernel Learning for Mean-Variance Trading Strategies."
  Abstract.
* Gatheral, J., Jaisson, T., Rosenbaum, M. (2018). "Volatility is rough." *Quantitative Finance* 18(6).
  <https://arxiv.org/abs/1410.3394>.
