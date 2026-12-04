---
name: residual-momentum
title: Residual Momentum
description: >-
  Rank assets on the trailing return of their factor-model residuals (36-month regressions,
  months t-12 to t-2, scaled by residual volatility) and hold the top group (Blitz, Huij &
  Martens). Reach for it as a long-only momentum allocator that strips out factor reversals;
  about twice the risk-adjusted profit of total-return momentum in stocks. Depends on the
  factor model and window; the stock form needs a universe, the built ETF form only daily
  closes.
kind: algorithm
id: RK16
rank: 16
family: Trend / momentum (cross-sectional)
roles: [allocator]
inputs: [multi_asset_closes, stock_universe, factor_returns]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks, sector_etfs]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:residual_momentum]
code: [research.strategies.allocator_library:residual_momentum, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:residual_momentum]
related: [RK6, RK7, RK9, RK33]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Residual Momentum

**Ledger ID RK16** · rank 16 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Instead of ranking stocks on total return, regress each on the Fama-French factors and rank
on the trailing return of the *residual*. Total-return momentum loads on whatever factor just
won and inherits that factor's reversals; residual momentum strips that out. Blitz, Huij &
Martens (2011) report roughly twice the risk-adjusted profit of ordinary momentum, more
consistent over time. The published form needs a stock universe and factor returns, neither
held. The built allocator `residual_momentum` regresses on the universe's own equal-weight
average instead of the Fama-French factors, so it runs on daily closes alone (for example on
sector ETFs); unmeasured. Verdict: candidate; the caveat is that with a handful of ETFs and a
one-factor market, the residual is a different object from the published one.

## The rule

### As published (Blitz, Huij & Martens 2011)

```
for each stock i, monthly:
    regress r_i on (MKT, SMB, HML) over the prior 36 months -> residuals e_i
    score_i = sum of e_i over months t-12 .. t-2, divided by std(e_i) over the same window
long the top decile, short the bottom decile (academic form); hold one month
```

Here: `allocator_library.residual_momentum(closes, formation=36, q=0.2)` takes month-end
returns (the current month dropped), regresses each instrument on the universe's equal-weight
mean over 36 months, scores the t−12..t−2 residual sum over its standard deviation, and holds
the top 20% equal weight.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Three-factor residuals | the published model | Blitz et al. 2011 |
| One-factor (universe mean) | runs without factor data | this repository |
| Global universes | out-of-sample replication | Huij & Lansdorp 2017 (summary) |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes of the universe | `multi_asset_closes` | returns and the built one-factor form (required) | month-end, act next session | present for ETFs | — |
| Stock universe | `stock_universe` | the published stock form | members as of each date | missing | ask the user (roadmap §5) |
| Factor returns | `factor_returns` | the published three-factor residuals | known at month end | missing | Ken French library (ask the user) |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`).
* **Return / drawdown:** a momentum tilt with less factor-reversal risk; still hurt by panic
  rebounds, less than total-return momentum.
* **With the grid:** none; a separate book.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF rotation (one-factor) | `python -m tools.portfolio_book --allocator residual_momentum --preset sectors --rebalance monthly` | allowed; backtest only (roadmap §1) | built, unmeasured |
| Stock basket (three-factor) | needs a universe and `factor_returns` | allowed | not built |
| Long/short | — | excluded | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | yes | published (Blitz et al. 2011; global replication) | in scope; universe missing |
| `sector_etfs` | unknown | mechanism only (residuals against the sector average) | in scope; the built form's natural home |

## Evidence

### For

* **Blitz, Huij & Martens (2011)**: risk-adjusted profits about twice those of total-return
  momentum, more consistent, less concentrated in extremes; not explained by priced risk or
  microstructure. Residuals from 36-month three-factor regressions, ranking on t−12..t−2.
  (Abstract and summary.)
* **Huij & Lansdorp (2017)**: robust across global universes and out of sample.
  (Search-result summary only.)

### Against, and what it means here

* **Model dependence:** different factor models give different residuals. *For this project:*
  the built one-factor form is not the published rule.
* **Estimation noise** for young or thin names; 36 months of history filters the universe.
* Still momentum: panic rebounds hurt it.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet. The one-factor ETF form is runnable: `allocator` mode over the sector ETFs
against equal weight and against `momentum_12_1` on the same universe (the comparison is the
point). The core seven are too few and too unlike for residuals to mean much.

## Influence ranking

Unrated.

## Failure modes

1. **Too few assets:** residuals against an average of seven funds are mostly the funds'
   differences from each other.
2. **Rebounds after panics.**
3. **Short histories** excluded by the 36-month formation window.

## Related and equivalent algorithms

* [12-1 Momentum](12-1-momentum-skip-month.md) (RK6) and
  [Cross-Sectional Momentum](cross-sectional-momentum.md) (RK7): the total-return form.
* [Fama–French Five-Factor](fama-french-five-factor-model-portfolio.md) (RK9): the factor model.
* [Market-Neutral Residual Mean Reversion](market-neutral-residual-mean-reversion.md) (RK33):
  residuals traded the other way, at short horizons.

## Open questions

* On sector ETFs, does the one-factor residual beat plain 12-1 momentum?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Blitz, D., Huij, J., Martens, M. (2011). "Residual Momentum." *Journal of Empirical Finance*
  18(3), 506–521. <https://repub.eur.nl/pub/22252>. Abstract and summary.
* Huij, J., Lansdorp, S. (2017). Residual momentum revisited. Search-result summary only; not
  opened.
