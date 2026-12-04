---
name: generative-score-based-diffusion-macro-factor-synthesizer
title: Generative Score-Based Diffusion Macro Factor Synthesizer
description: >-
  Generate joint scenarios of factors with a score-based diffusion model whose score network has
  an explicit low-dimensional factor structure, for stress tests or scenario-based allocation.
  Built as a scenario-CVaR allocator on PCA factors of the universe's returns
  (`book:factor_diffusion_scenarios`). RK200's tool on a different panel; factor-structured
  diffusion has recent theory but no macro application, and macro series are too short to train
  one well. Needs daily closes.
kind: algorithm
id: RK395
rank: 395
family: Generative / scenario synthesis
roles: [forecaster, allocator]
inputs: [multi_asset_closes, macro_releases, trained_model]
timeframe: monthly
asset_classes: [index_etfs, bond_etfs, commodity_etfs, stock_universe]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:factor_diffusion_scenarios]
code: [research.strategies.allocator_library:factor_diffusion_scenarios, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.generative:FactorDiffusion, research.catalog.generative:DDPM]
related: [RK200, RK349, RK373, RK53]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Generative Score-Based Diffusion Macro Factor Synthesizer

**Ledger ID RK395** · rank 395 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Generate joint scenarios of macro factors with a score-based diffusion model for stress testing. Diffusion
models with an explicit factor structure have recent theory for high-dimensional returns (Chen, Xu, Xu & Zhang
2025: error bounds depend on the factor dimension, not the number of assets); no macro-factor application was
found. It needs daily closes (and macro series for the macro form). It is built as the
`factor_diffusion_scenarios` allocator (PCA factors of the universe's returns, a DDPM on the factors, minimum
CVaR over scenarios, backtest only), unmeasured. Verdict: reference only, RK200's tool on a different panel;
a few hundred monthly macro points cannot train a diffusion model well.

## The rule

```text
factors F_t = PCA(returns) (or macro series); train a DDPM on F with a factor-structured score network
sample factor scenarios; map to asset returns through loadings + idiosyncratic noise
allocator here: minimum CVaR over the mapped scenarios (as RK53)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Asset-level diffusion | no factor structure | RK200 |
| TimeGAN / GMMN | other generators | RK349, RK373 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | factors (required) | training window before the decision | present for core ETFs | — |
| Macro series | `macro_releases` | the macro-factor form | lagged by publication delay | present (FRED) | — |
| The model | `trained_model` | sampling | walk-forward | built in the allocator | — |

## How it influences the outcome

* **Channel:** a scenario `forecaster` feeding an `allocator`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Scenario-CVaR allocator | `python -m tools.portfolio_book --allocator factor_diffusion_scenarios` | allowed; backtest only (roadmap §1) | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| high-dimensional returns | theory and simulation | published preprint (Chen et al. 2025) | in scope |

## Evidence

### For

* **Chen, Xu, Xu & Zhang (2025)**, arXiv 2504.06566: diffusion factor models with bounds depending on the
  factor dimension; theory and simulations (empirical results not read). (Abstract.)
* **Takahashi & Mizuno (2024)**: diffusion series reproduce stylized facts (RK200). (Abstract.)

### Against, and what it means here

* Short, low-frequency macro samples.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; compare with RK53 in `allocator` mode.

## Influence ranking

Unrated.

## Failure modes

1. **Too little data** for a diffusion model.

## Related and equivalent algorithms

* [Diffusion Scenarios](generative-score-based-diffusion-multi-asset-scenario-synthesizer.md) (RK200),
  [TimeGAN](time-series-generative-adversarial-network-timegan.md) (RK349),
  [GMMN](generative-moment-matching-network-gmmn-portfolio-simulator.md) (RK373),
  [CVaR Optimization](cvar-expected-shortfall-optimization.md) (RK53).

## Open questions

* None beyond RK200's.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Chen, M., Xu, R., Xu, Y., Zhang, R. (2025). "Diffusion Factor Models: Generating High-Dimensional Returns
  with Factor Structure." <https://arxiv.org/abs/2504.06566>. Abstract.
