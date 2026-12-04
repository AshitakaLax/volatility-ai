---
name: generative-moment-matching-network-gmmn-portfolio-simulator
title: Generative Moment Matching Network (GMMN) Portfolio Simulator
description: >-
  A generator that maps noise to samples by minimising maximum mean discrepancy to the data (a
  simpler objective than a GAN's); fed quasi-random points it samples dependent risks with lower
  variance for tail estimates such as expected shortfall. Built as a scenario-CVaR allocator
  (`book:gmmn_scenarios`). Reach for it as a risk-sampling tool; it cannot produce a dependence
  structure the sample lacks, and this book's risk is one instrument. Needs daily closes.
kind: algorithm
id: RK373
rank: 373
family: Generative / scenario synthesis
roles: [forecaster, allocator]
inputs: [multi_asset_closes, trained_model]
timeframe: monthly
asset_classes: [index_etfs, bond_etfs, commodity_etfs, leveraged_etfs]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:gmmn_scenarios]
code: [research.strategies.allocator_library:gmmn_scenarios, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.generative:GMMN, research.catalog.generative:mmd2, research.catalog.generative:expected_shortfall]
related: [RK200, RK349, RK395, RK53, RK296]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Generative Moment Matching Network (GMMN) Portfolio Simulator

**Ledger ID RK373** · rank 373 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

A generative moment matching network maps uniform noise to samples by minimising the maximum mean discrepancy
to the data (Li, Swersky & Zemel 2015). In risk management it can turn a quasi-random point set into samples
from a fitted multivariate (copula) model, giving lower-variance estimates of tail measures such as expected
shortfall than plain Monte Carlo (Hofert, Prasad & Zhu 2021). It needs daily closes. It is built as the
`gmmn_scenarios` allocator (minimum CVaR over GMMN scenarios, backtest only), unmeasured. Verdict: reference
only, a risk-sampling tool; it cannot exceed the sample's dependence, and stress tests here use
`tools/stress_paths.py`.

## The rule

```text
generator G: u ~ U[0,1]^d (or RQMC points) -> x = G(u); train by minimising MMD^2(G(u), data) with a Gaussian kernel
sample S scenarios; allocator here: minimum CVaR over them (as RK53); expected_shortfall for risk estimates
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| TimeGAN | adversarial, sequential | RK349 |
| Diffusion | denoising score model | RK200, RK395 |
| Vine copula | parametric dependence | RK296 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | training (required) | training window before the decision | present for core ETFs | — |
| The generator | `trained_model` | sampling | walk-forward | built in the allocator | — |

## How it influences the outcome

* **Channel:** a scenario `forecaster` feeding an `allocator`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Scenario-CVaR allocator | `python -m tools.portfolio_book --allocator gmmn_scenarios` | allowed; backtest only (roadmap §1) | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| dependent-risk portfolios | variance reduction | published (Hofert et al. 2021) | in scope |

## Evidence

### For

* **Li, Swersky & Zemel (2015)**, ICML: the method (the CSV's reference). (Standard reference.)
* **Hofert, Prasad & Zhu (2021)**, *JCGS*: RQMC-fed GMMNs sample any copula with variance reduction;
  expected-shortfall examples. (Abstract.)

### Against, and what it means here

* A generator fitted to the sample cannot produce unseen dependence.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; compare with RK53 in `allocator` mode.

## Influence ranking

Unrated.

## Failure modes

1. **In-sample dependence only.**

## Related and equivalent algorithms

* [Diffusion Scenarios](generative-score-based-diffusion-multi-asset-scenario-synthesizer.md) (RK200),
  [TimeGAN](time-series-generative-adversarial-network-timegan.md) (RK349),
  [Factor Diffusion](generative-score-based-diffusion-macro-factor-synthesizer.md) (RK395),
  [CVaR Optimization](cvar-expected-shortfall-optimization.md) (RK53),
  [Vine-Copula Allocation](dynamic-copula-vine-regularized-factor-allocation.md) (RK296).

## Open questions

* None beyond RK200's.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Li, Y., Swersky, K., Zemel, R. (2015). "Generative Moment Matching Networks." ICML.
  <https://arxiv.org/abs/1502.02761>.
* Hofert, M., Prasad, A., Zhu, M. (2021). "Quasi-random sampling for multivariate distributions via
  generative neural networks." *JCGS*. <https://arxiv.org/abs/1811.00683>. Abstract.
