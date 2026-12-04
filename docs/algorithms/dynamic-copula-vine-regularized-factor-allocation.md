---
name: dynamic-copula-vine-regularized-factor-allocation
title: Dynamic Copula-Vine Regularized Factor Allocation
description: >-
  Model dependence between assets with regularised vine copulas, which capture asymmetric tail
  dependence, simulate scenarios from the fit, and choose minimum-CVaR weights on them. A Clayton
  canonical vine was best for min-CVaR portfolios of 3 to 12 assets in one study. Reach for it as
  a tail-aware allocator variant of RK53 in a multi-ETF backtest book; vine selection and
  estimation grow quickly with dimension. Needs daily closes of the universe.
kind: algorithm
id: RK296
rank: 296
family: Portfolio construction / copula
roles: [allocator, forecaster]
inputs: [multi_asset_closes]
timeframe: monthly
asset_classes: [index_etfs, sector_etfs, bond_etfs, commodity_etfs, stock_universe]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:vine_copula_cvar]
code: [research.strategies.allocator_library:vine_copula_cvar, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.allocation:vine_cvar_weights]
related: [RK53, RK88, RK95, RK200]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Dynamic Copula-Vine Regularized Factor Allocation

**Ledger ID RK296** · rank 296 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Model the dependence between factor or asset returns with regularised vine copulas, which capture
asymmetric tail dependence, and allocate on that model. For minimum-CVaR portfolios of 3 to 12 assets, a
Clayton canonical vine gave the best outcomes among elliptical and asymmetric copulas (Low, Alcock, Faff &
Brailsford 2013). It needs daily closes, present for the core ETFs. It is built as the `vine_copula_cvar`
allocator (C-vine scenarios, minimum CVaR, backtest only), unmeasured. Verdict: reference only, a variant of
RK53 for a future multi-ETF book; the CSV's reference (arXiv 1908.01234) is an unrelated biomedical paper.

## The rule

### As published (Low et al. 2013)

```text
fit marginals (e.g. skewed-t GARCH) per asset; transform to uniforms
fit a canonical vine copula (Clayton pair copulas for lower-tail dependence), regularised / truncated
simulate S joint scenarios; choose long-only weights minimising CVaR_alpha over them (as RK53)
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Historical-scenario CVaR | no copula | RK53 |
| DRO CVaR | Wasserstein ball | RK88 |
| Generative scenarios | diffusion models | RK200 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | marginals and copula (required) | trailing window | present for core ETFs | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) from a dependence `forecaster`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF allocator | `python -m tools.portfolio_book --allocator vine_copula_cvar` | allowed; backtest only (roadmap §1) | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| small multi-asset universes | yes | published (Low et al. 2013, 3–12 assets) | in scope |

## Evidence

### For

* **Low, Alcock, Faff & Brailsford (2013)**, *JBF* 37(8): min-CVaR portfolios of 3–12 assets; the Clayton
  canonical vine best on statistical and economic measures for larger portfolios. (Abstract.)
* **Stübinger, Mangold & Krauss (2018)**: vine copulas in statistical arbitrage (RK74, ledger only).

### Against, and what it means here

* Structure selection and estimation grow quickly with dimension; regularisation adds tuning.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; screen beside RK53 in `allocator` mode on the core spread.

## Influence ranking

Unrated.

## Failure modes

1. **Estimation error** in the vine on a short sample.

## Related and equivalent algorithms

* [CVaR Optimization](cvar-expected-shortfall-optimization.md) (RK53), [DRO CVaR](distributionally-robust-cvar-allocation.md)
  (RK88), [Tail-Risk Parity](asymmetric-tail-risk-parity-allocation.md) (RK95),
  [Diffusion Scenarios](generative-score-based-diffusion-multi-asset-scenario-synthesizer.md) (RK200).

## Open questions

* Does copula-based CVaR beat historical CVaR on the core spread?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Low, R. K. Y., Alcock, J., Faff, R., Brailsford, T. (2013). "Canonical vine copulas in the context of
  modern portfolio management: Are they worth it?" *Journal of Banking & Finance* 37(8), 3085–3099.
  Abstract.
