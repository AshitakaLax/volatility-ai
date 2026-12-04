---
name: adversarial-domain-generalization-cross-market-momentum
title: Adversarial Domain Generalization Cross-Market Momentum
description: >-
  Train a neural network to predict momentum returns while an adversary tries to identify the
  market or regime each sample came from, pushing the model toward features that generalise.
  Built as a long-only allocator over ETFs, but no study applies it to momentum, and
  DomainBed found carefully tuned ordinary training matched domain-generalisation methods.
  Adversarial training is unstable, and there are few independent regimes to learn from.
  Needs daily closes of the universe.
kind: algorithm
id: RK98
rank: 98
family: Machine learning / momentum
roles: [allocator, forecaster]
inputs: [multi_asset_closes, trained_model]
timeframe: monthly
asset_classes: [index_etfs, sector_etfs, stock_universe]
project_fit: not_useful
implemented: "yes"
strategy_ids: [book:domain_adversarial_momentum]
code: [research.strategies.allocator_library:domain_adversarial_momentum, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.cross_section:DomainAdversarialForecaster, research.catalog.cross_section:momentum_features]
related: [RK7, RK6, RK214, RK290]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Adversarial Domain Generalization Cross-Market Momentum

**Ledger ID RK98** · rank 98 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Train a neural network to predict cross-sectional momentum returns while an adversary tries to tell which
market or regime each sample came from; penalising what the adversary can detect pushes the network toward
features that work everywhere. The CSV cites Invariant Risk Minimization and DomainBed; no study applying
this to momentum was found, and DomainBed's own result was that tuned ordinary training matched the
domain-generalisation algorithms. It needs daily closes of the universe (present) and trains a model on
them. It is built as the `domain_adversarial_momentum` allocator (`cross_section.DomainAdversarialForecaster`,
refitted on the past only, backtest only), unmeasured. Verdict: not useful: no evidence justifies the
machinery over plain cross-sectional momentum.

## The rule

### The CSV's construction (after Ganin-style gradient reversal; IRM)

```
features x (past returns, fundamentals, macro) from several markets (domains d)
network f(x) predicts next-month return; adversary g(f's representation) predicts d; train f to fool g (gradient reversal)
rank by f(x) in each market; hold the top (long-only form)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Plain ERM forecaster | no adversary | DomainBed's baseline |
| Plain cross-sectional momentum | no model | RK7 |
| Learning to rank | gradient-boosted ranking | RK214 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | features and labels (required) | labels from the future only in training windows before the decision | present for core ETFs | — |
| A model fitted walk-forward | `trained_model` | the forecaster | fitted on past data only | built in the allocator | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) from a learned `forecaster`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF allocator | `python -m tools.portfolio_book --allocator domain_adversarial_momentum` | allowed; backtest only (roadmap §1) | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `sector_etfs`, `stock_universe` | unknown | mechanism only | in scope |

## Evidence

### For

* **Arjovsky et al. (2019)**, IRM: the invariance principle. (Recalled.)
* **Li, Dai & Zheng (2021)**: adversarial transfer for stock-movement prediction across markets (direction,
  not momentum returns). (Summary.)

### Against, and what it means here

* **Gulrajani & Lopez-Paz (2021)**, DomainBed: tuned ERM matched the methods. (Recalled.)
* **No momentum study found**; adversarial training is unstable; few independent regimes.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated. If ever screened, compare against `cross_sectional_momentum` on the same universe; that
comparison is the only question.

## Influence ranking

Unrated.

## Failure modes

1. **Unstable training** and seed dependence.
2. **Overfitting** with few domains.

## Related and equivalent algorithms

* [Cross-Sectional Momentum](cross-sectional-momentum.md) (RK7) and [12-1 Momentum](12-1-momentum-skip-month.md)
  (RK6): the model-free baselines.
* [XGBoost Cross-Sectional Ranking](xgboost-cross-sectional-ranking.md) (RK214),
  [Random Forest](random-forest-return-classification.md) (RK290).

## Open questions

* None worth the compute.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Arjovsky, M., Bottou, L., Gulrajani, I., Lopez-Paz, D. (2019). "Invariant Risk Minimization."
  <https://arxiv.org/abs/1907.02893>. Recalled, not re-checked.
* Gulrajani, I., Lopez-Paz, D. (2021). "In Search of Lost Domain Generalization." DomainBed. Recalled,
  not re-checked.
* Li, Y., Dai, H.-N., Zheng, Z. (2021). "Selective transfer learning with adversarial training for stock
  movement prediction." Summary.
