---
name: sparse-bayesian-learning-dynamic-factor-model
title: Sparse Bayesian Learning Dynamic Factor Model
description: >-
  Put sparsity (automatic relevance determination) priors on a dynamic factor model so
  irrelevant factors shrink to zero and only active ones remain; the strongest related
  evidence is Bayesian averaging over a factor zoo. Reach for it as a factor-selection tool for
  a cross-sectional stock book; the built allocator applies it to ETFs' return factors, a weak
  setting for factor selection. Priors and dynamics add tuning. Needs daily closes.
kind: algorithm
id: RK218
rank: 218
family: Bayesian / factor models
roles: [forecaster, allocator]
inputs: [multi_asset_closes, factor_returns]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks, index_etfs, sector_etfs]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:sparse_bayesian_factor]
code: [research.strategies.allocator_library:sparse_bayesian_factor, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.allocation:ard_factor_loadings, research.catalog.allocation:dynamic_ard_loadings]
related: [RK9, RK16, RK217]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Sparse Bayesian Learning Dynamic Factor Model

**Ledger ID RK218** · rank 218 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Put sparsity priors (automatic relevance determination) on a dynamic factor model so that irrelevant factors
shrink to zero and only active ones remain. The strongest related evidence is Bayesian: averaging over 2.25
quadrillion candidate factor models produced a stochastic discount factor that beat existing models in and out
of sample (Bryzgalova, Huang & Julliard 2023). It needs returns of the assets and of candidate factors. It is
built as the `sparse_bayesian_factor` allocator (ARD loadings on the universe's own return factors, holding
the top half, backtest only), unmeasured. Verdict: reference only; it is a stock-selection tool and this
project has no stock universe or factor data.

## The rule

```text
r_i,t = sum_k beta_i,k,t f_k,t + e_i,t,  beta_i,k ~ N(0, 1/alpha_k)  (ARD: alpha_k -> inf prunes factor k)
dynamic form: betas follow a random walk, filtered over time
allocate: rank assets by expected return implied by the active factors; hold the top share
```

Here: `allocation.ard_factor_loadings`, `dynamic_ard_loadings`; `allocator_library.sparse_bayesian_factor
(closes, lookback=252, q=0.5)`.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Bayesian model averaging | average over factor subsets | Bryzgalova et al. 2023 |
| Fixed five-factor model | no selection | RK9 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Asset returns | `multi_asset_closes` | the regression (required) | trailing window | present for core ETFs | — |
| Candidate factor returns | `factor_returns` | the published setting | known at period end | missing | Ken French / AQR (ask the user) |

## How it influences the outcome

* **Channel:** a factor `forecaster` feeding an `allocator`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF allocator | `python -m tools.portfolio_book --allocator sparse_bayesian_factor` | allowed; backtest only (roadmap §1) | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe` | yes (factor selection) | published (Bryzgalova et al. 2023) | universe missing |
| ETF universes | unknown | mechanism | in scope |

## Evidence

### For

* **Bryzgalova, Huang & Julliard (2023)**, *Journal of Finance* 78(1): BMA over 2.25 quadrillion linear
  factor models; flags weakly identified factors; the averaged SDF beats existing models in and out of sample.
  (Abstract.)
* **Tipping (2001)**, *JMLR*: sparse Bayesian learning and ARD. (Not re-checked.)

### Against, and what it means here

* Cross-sectional stock tool; priors and dynamics need tuning.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; an ETF screen would test little of the published idea.

## Influence ranking

Unrated.

## Failure modes

1. **Wrong factor set** in, wrong selection out.

## Related and equivalent algorithms

* [Fama–French Five-Factor](fama-french-five-factor-model-portfolio.md) (RK9), [Residual Momentum](residual-momentum.md)
  (RK16), [BSTS Causal Impact](bayesian-structural-time-series-bsts-causal-impact-macro-strategy.md) (RK217).

## Open questions

* None for this project.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Bryzgalova, S., Huang, J., Julliard, C. (2023). "Bayesian Solutions for the Factor Zoo." *Journal of
  Finance* 78(1), 487–557. Abstract.
* Tipping, M. E. (2001). "Sparse Bayesian Learning and the Relevance Vector Machine." *JMLR* 1. Not
  re-checked.
