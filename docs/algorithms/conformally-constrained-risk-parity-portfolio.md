---
name: conformally-constrained-risk-parity-portfolio
title: Conformally Constrained Risk Parity Portfolio
description: >-
  Equal-risk-contribution weights plus a constraint that a conformal prediction bound on the
  portfolio's loss stays below a limit, scaling toward cash when it does not. Reach for it as a
  distribution-free tail cap on a risk-parity allocator, or more practically on the single
  grid's total exposure. Each half is published; no method combining them was found, and
  plain conformal coverage fails for non-exchangeable returns without an adaptive variant.
  Needs daily closes.
kind: algorithm
id: RK99
rank: 99
family: Portfolio construction / conformal risk
roles: [allocator, risk_overlay]
inputs: [multi_asset_closes, trained_model]
timeframe: monthly
asset_classes: [index_etfs, bond_etfs, commodity_etfs, sector_etfs, leveraged_etfs]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:conformal_risk_parity]
code: [research.strategies.allocators:conformal_risk_parity, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.strategies.position_sizing:split_conformal_interval, research.strategies.position_sizing:conformal_long_size]
related: [RK61, RK127, RK132, RK295, RK95]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Conformally Constrained Risk Parity Portfolio

**Ledger ID RK99** · rank 99 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Take an equal-risk-contribution portfolio (RK61) and add a constraint that a conformal prediction interval
for the portfolio's loss stays below a limit, so the tail bound holds without assuming a distribution.
Each half exists in the literature (conformal portfolio selection, Kato 2024; conformal VaR under
nonstationarity, Schmitt 2026); no published method combining them with ERC was found. It needs daily
closes, present for the core ETFs. It is built as the `conformal_risk_parity` allocator (backtest only),
unmeasured; conformal interval and sizing helpers exist in `position_sizing`. Verdict: candidate; the
caveat is the CSV's own: plain conformal prediction assumes exchangeable data, which returns are not, so
in a crash the calibration window is stale exactly when the bound matters.

## The rule

### The CSV's construction

```
1. w_ERC from the covariance matrix (RK61)
2. calibration: residuals of a loss forecaster on a held-out window -> conformal quantile q_alpha
3. constraint: forecast loss(w) + q_alpha <= L_max; if violated, scale w toward cash
4. adapt alpha online (adaptive conformal inference) as coverage drifts
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Conformal allocation | conformal bounds on a dynamic allocator | RK132 |
| Conformal alpha stacking | bounds on stacked forecasts | RK127 |
| Conformal wrapper | MAPIE intervals around any model | RK295 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `multi_asset_closes` | covariance and losses (required) | calibration window strictly before the decision | present for core ETFs | — |
| A loss forecaster | `trained_model` | the conformal residuals | fitted on past data | built in the allocator | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) with a tail cap acting like a `risk_overlay`.
* **With the grid:** none built; the practical use would be a conformal cap on the grid's total exposure.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF allocator | `python -m tools.portfolio_book --allocator conformal_risk_parity` | allowed; backtest only (roadmap §1) | built, unmeasured |
| Tail cap on the grid's exposure | `position_sizing.conformal_long_size` as a risk overlay | allowed | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| multi-asset ETF universes | unknown | mechanism (each half published) | in scope |

## Evidence

### For

* **Kato (2024)**, arXiv 2410.16333: conformal intervals around predicted portfolio returns; maximising
  the lower bound did best on US and Japanese stocks. (Abstract.)
* **Schmitt (2026)**, arXiv 2602.03903: regime-weighted conformal calibration for nonstationary VaR on
  the CRSP US portfolio. (Abstract.)

### Against, and what it means here

* **No source combining ERC with conformal bounds**; the rule is the CSV's construction. The
  owner-supplied answer cites only foundations (Vovk, Gammerman & Shafer 2005).
* Coverage breaks under nonstationarity unless adaptive (Gibbs & Candès 2021, not verified here); two
  layers of estimation.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; screen against plain ERC (RK61) on the core spread in `allocator` mode, the conformal cap
being the only difference.

## Influence ranking

Unrated.

## Failure modes

1. **Stale calibration** in a crash.
2. **Compounded estimation error.**

## Related and equivalent algorithms

* [Risk Parity](risk-parity-equal-risk-contribution.md) (RK61): the base.
* [Conformal Risk-Bounded Allocation](conformal-risk-bounded-dynamic-portfolio-allocation.md) (RK132),
  [Conformal Alpha Stacking](conformal-prediction-risk-bounded-alpha-stacking.md) (RK127),
  [Conformal Wrapper](conformal-prediction-uncertainty-wrapper-cp-mapie.md) (RK295).

## Open questions

* Does the conformal cap change ERC's 2020/2022 drawdowns at all?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Kato, M. (2024). "Conformal Predictive Portfolio Selection." arXiv 2410.16333. Abstract.
* Schmitt, M. (2026). "Taming Tail Risk in Financial Markets: Conformal Risk Control for Nonstationary
  Portfolio VaR." arXiv 2602.03903. Abstract.
* Gibbs, I., Candès, E. (2021). "Adaptive Conformal Inference Under Distribution Shift." NeurIPS 2021.
  Not verified here.
* The CSV's own references: Riskfolio-Lib; MAPIE.
