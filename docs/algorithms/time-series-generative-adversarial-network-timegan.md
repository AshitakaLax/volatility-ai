---
name: time-series-generative-adversarial-network-timegan
title: Time-Series Generative Adversarial Network (TimeGAN)
description: >-
  Generate realistic multivariate time series by training an embedding network, a supervised
  next-step loss in latent space and an adversarial loss together (Yoon et al.), and use the
  paths as scenarios: built as a scenario-CVaR allocator (`book:timegan_scenarios`). Reach for it
  as a stress-testing tool; GAN training is unstable, mode collapse drops the rare crash paths a
  stress test needs, and diffusion models now claim better stylized facts. Needs daily closes.
kind: algorithm
id: RK349
rank: 349
family: Generative / scenario synthesis
roles: [forecaster, allocator]
inputs: [multi_asset_closes, trained_model]
timeframe: monthly
asset_classes: [index_etfs, bond_etfs, commodity_etfs, leveraged_etfs]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:timegan_scenarios]
code: [research.strategies.allocator_library:timegan_scenarios, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.generative:TimeGAN]
related: [RK200, RK373, RK395, RK53]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Time-Series Generative Adversarial Network (TimeGAN)

**Ledger ID RK349** · rank 349 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

TimeGAN generates realistic multivariate time series by training an embedding and recovery network, a
supervised next-step loss in the latent space, and an adversarial loss together, so generated series keep
their step-to-step dynamics. It beat earlier sequence GANs on similarity and on how well models trained on
synthetic data predict real data (Yoon, Jarrett & van der Schaar 2019). It needs daily closes. It is built as
the `timegan_scenarios` allocator (TimeGAN on session paths, minimum CVaR over generated scenarios, backtest
only), unmeasured. Verdict: reference only, a scenario generator; mode collapse drops crash paths, and
`tools/stress_paths.py` plus a block bootstrap are the cheaper stress tests.

## The rule

```text
train embedder E, recovery R, generator G, discriminator D, supervisor S jointly on windows of real returns
losses: reconstruction (R(E(x)) ~ x), supervised next-step in latent space, adversarial (D vs G)
sample S scenario paths; allocator here: minimum CVaR over them (as RK53)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Diffusion scenarios | denoising diffusion | RK200 |
| GMMN | moment matching | RK373 |
| Factor diffusion | PCA factors | RK395 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | training (required) | training window before the decision | present for core ETFs | — |
| The model | `trained_model` | sampling | walk-forward | built in the allocator | — |

## How it influences the outcome

* **Channel:** a scenario `forecaster` feeding an `allocator`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Scenario-CVaR allocator | `python -m tools.portfolio_book --allocator timegan_scenarios` | allowed; backtest only (roadmap §1) | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| multivariate series | similarity / predictive scores | published (Yoon et al. 2019) | in scope |

## Evidence

### For

* **Yoon, Jarrett & van der Schaar (2019)**, NeurIPS 32: consistently outperforms earlier benchmarks on
  similarity and predictive measures. (Abstract.)

### Against, and what it means here

* Unstable training; mode collapse drops rare crash paths.
* **Takahashi & Mizuno (2024)**: diffusion models reproduce stylized facts GANs missed (RK200).

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; compare with RK53 on historical scenarios in `allocator` mode.

## Influence ranking

Unrated.

## Failure modes

1. **Mode collapse** removes the tail.

## Related and equivalent algorithms

* [Diffusion Scenarios](generative-score-based-diffusion-multi-asset-scenario-synthesizer.md) (RK200),
  [GMMN Simulator](generative-moment-matching-network-gmmn-portfolio-simulator.md) (RK373),
  [Factor Diffusion](generative-score-based-diffusion-macro-factor-synthesizer.md) (RK395),
  [CVaR Optimization](cvar-expected-shortfall-optimization.md) (RK53).

## Open questions

* None beyond RK200's.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Yoon, J., Jarrett, D., van der Schaar, M. (2019). "Time-series Generative Adversarial Networks." NeurIPS 32.
  Abstract.
