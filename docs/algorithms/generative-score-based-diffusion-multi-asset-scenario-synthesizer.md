---
name: generative-score-based-diffusion-multi-asset-scenario-synthesizer
title: Generative Score-Based Diffusion Multi-Asset Scenario Synthesizer
description: >-
  Train a denoising diffusion model on joint multi-asset returns and sample many scenario paths
  for stress testing or scenario-based allocation (minimum CVaR over generated scenarios).
  Recent preprints report it reproduces stylized facts that GANs and VAEs missed. Reach for it
  as a risk tool to stress the grid on crash paths beyond the few real ones; a block bootstrap
  and `tools/stress_paths.py` are the cheaper first steps, and generated paths inherit the
  training sample's regimes. Needs daily closes.
kind: algorithm
id: RK200
rank: 200
family: Generative / scenario synthesis
roles: [forecaster, allocator]
inputs: [multi_asset_closes, trained_model]
timeframe: monthly
asset_classes: [index_etfs, bond_etfs, commodity_etfs, leveraged_etfs, stock_universe]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:diffusion_scenarios]
code: [research.strategies.allocator_library:diffusion_scenarios, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.generative:DDPM, research.catalog.generative:scenario_portfolio]
related: [RK349, RK373, RK395, RK53, RK296]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Generative Score-Based Diffusion Multi-Asset Scenario Synthesizer

**Ledger ID RK200** · rank 200 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Train a score-based (denoising) diffusion model on multi-asset returns and macro panels, then sample many
joint scenario paths for stress testing. Diffusion models for financial series are recent: Takahashi &
Mizuno (2024) report reproducing stylized facts (fat tails, volatility clustering) that GAN and VAE
generators missed. It needs daily closes and trains a model. It is built as the `diffusion_scenarios`
allocator (a DDPM on joint daily returns, minimum CVaR over its scenarios, backtest only), unmeasured.
Verdict: reference only, a risk tool rather than a strategy; the caveat is that generated scenarios inherit
the training sample's regimes, so a crash unlike any in the data will not appear.

## The rule

```
train a DDPM (score network) on windows of joint daily returns, walk-forward
sample S scenario paths of the next H sessions
allocator form: minimum-CVaR weights over the sampled scenarios (as RK53)
stress form: run the strategy on the sampled paths and read the drawdown distribution
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| TimeGAN scenarios | adversarial generator | RK349 |
| GMMN scenarios | moment-matching generator | RK373 |
| Factor diffusion | diffusion on PCA factors | RK395 |
| Block bootstrap / stress paths | resampled real returns, scripted bears | `tools/stress_paths.py` |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | training data (required) | training window before the decision | present for core ETFs | — |
| The model | `trained_model` | sampling | fitted walk-forward | built in the allocator | — |

## How it influences the outcome

* **Channel:** a scenario `forecaster` feeding an `allocator`; as a stress tool it influences design
  decisions, not trades.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Scenario-CVaR allocator | `python -m tools.portfolio_book --allocator diffusion_scenarios` | allowed; backtest only (roadmap §1) | built, unmeasured |
| Stress-testing the grid | sampled paths through the engine | n/a | not built; `tools/stress_paths.py` is the scripted alternative |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| multi-asset universes | stylized facts reproduced | published preprints (2024, 2025) | in scope |

## Evidence

### For

* **Takahashi & Mizuno (2024)**, arXiv 2410.18897: DDPM on wavelet-transformed series reproduces stylized
  facts GAN and VAE models did not. (Abstract.)
* **Kim, Choi & Kim (2025)**, arXiv 2507.19003: geometric-Brownian noise and a Transformer score network;
  better heavy tails, clustering and leverage effect. (Abstract.)

### Against, and what it means here

* Scenarios inherit training regimes; validation needs statistics the generator was not trained to match.
* The CSV's reference, arXiv 2210.02747, is Lipman et al.'s *Flow Matching for Generative Modeling*, not a
  finance paper.

### What this repository has measured

Nothing on generated scenarios. The studies' stress method is `tools/stress_paths.py`'s three bears deeper
than 2022 and fresh accounts started at the worst moments ([docs/research/README.md](../research/README.md),
"Measuring").

## Evaluation

Not evaluated; as an allocator, compare against `min_cvar` on historical scenarios (RK53) on the core spread.

## Influence ranking

Unrated.

## Failure modes

1. **Regime inheritance:** no novel crashes.
2. **Validation gap.**

## Related and equivalent algorithms

* [TimeGAN](time-series-generative-adversarial-network-timegan.md) (RK349),
  [GMMN Simulator](generative-moment-matching-network-gmmn-portfolio-simulator.md) (RK373),
  [Factor Diffusion](generative-score-based-diffusion-macro-factor-synthesizer.md) (RK395): other generators.
* [CVaR Optimization](cvar-expected-shortfall-optimization.md) (RK53): the allocator on top.

## Open questions

* Would generated crash paths change any grid design choice that `stress_paths.py` did not?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Takahashi, T., Mizuno, T. (2024). "Generation of synthetic financial time series by diffusion models."
  <https://arxiv.org/abs/2410.18897>. Abstract.
* Kim, Choi, Kim (2025). <https://arxiv.org/abs/2507.19003>. Abstract.
