---
name: 12-1-momentum-skip-month
title: 12–1 Momentum (Skip-Month)
description: >-
  Each month, rank assets by their return from 12 months ago to 1 month ago (skipping the
  latest month's reversal) and hold the top group. Reach for it as a long-only rotation
  allocator over a set of ETFs or a stock universe; it is the standard equity momentum
  factor. Crashes in panic rebounds, mostly through the short leg; the stock form needs a
  survivorship-free universe the repository lacks, the ETF form needs only daily closes.
kind: algorithm
id: RK6
rank: 6
family: Trend / momentum (cross-sectional, stocks)
roles: [allocator, signal]
inputs: [multi_asset_closes, stock_universe]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks, sector_etfs, index_etfs, futures, fx, commodity_etfs]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:momentum_12_1]
code: [research.strategies.allocator_library:momentum_12_1, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:momentum_12_1, research.catalog.factors:quantile_weights]
related: [RK7, RK19, RK3, RK14, RK16, RK5, X3]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# 12–1 Momentum (Skip-Month)

**Ledger ID RK6** · rank 6 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Each month, rank stocks by their return over the past twelve months *excluding the most
recent month*, buy the winners (and, in the academic form, short the losers), and hold for a
month. Skipping the last month removes the one-month reversal that would otherwise
contaminate the signal. It is the standard definition of the equity momentum factor and one
of the best-documented anomalies. The stock form needs a survivorship-free universe the
repository does not hold; the same rule over a set of ETFs needs only daily closes, which
are present. It is built as the long-only `momentum_12_1` allocator in the portfolio book
(top 20%, equal weight, backtest only), unmeasured. Verdict: candidate, as an ETF rotation
allocator; the caveat is momentum crashes in panic-state rebounds (Daniel & Moskowitz 2016),
which this project's NATR regime measures by construction.

## The rule

### As published (Jegadeesh & Titman 1993; the Fama–French UMD factor)

```
every month end t:
    score_i = P_i(t-1) / P_i(t-12) - 1          # skip month t-1 to t
    long  = top decile by score (value- or equal-weighted)
    short = bottom decile (academic form only)
    hold one month, rebalance
```

Here: `allocator_library.momentum_12_1(closes, lookback=252, skip=21, q=0.2)` scores the
return from 252 to 21 sessions before the last close and holds the top `q` share equal
weight; `--rebalance monthly` on `tools/portfolio_book.py`.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Intermediate momentum | the 12–7-month window alone | Novy-Marx 2012 |
| Residual momentum | rank on factor-model residuals | Blitz, Huij & Martens 2011 (RK16) |
| Volatility-scaled momentum | scale the portfolio by its forecast σ | Barroso & Santa-Clara 2015 |
| 52-week-high nearness | rank on price / 52-week high | George & Hwang 2004 (RK14) |
| ETF relative strength | 63 sessions, no skip, best one held | X3 here |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes of the universe | `multi_asset_closes` | the score (required) | known after the close; act next session | present for the core ETFs and the warehouse funds | Yahoo registry for more symbols (ask first) |
| Survivorship-free stock universe | `stock_universe` | the published stock form | membership as of each date | missing | ask the user (roadmap §5) |

The ETF form runs on what is here. The stock form is blocked; not asked in this pass.

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`); per asset, a relative-strength `signal`.
* **Return:** tilts toward recent winners; long-only it keeps market beta.
* **Drawdown:** holds last year's winners into a market turn; crashes come in rebounds after
  a decline, when past losers lead.
* **Turnover:** high for stock deciles, low for a few ETFs.
* **With the grid:** none directly; a separate book. Used to choose which ETF a grid sleeve
  runs in (X3), each switch is a regime exit.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF rotation book | `python -m tools.portfolio_book --allocator momentum_12_1 --preset sectors --rebalance monthly` | allowed; backtest only (roadmap §1) | built, unmeasured |
| Stock basket | the same with a stock universe | allowed | blocked on data |
| Choose the grid's ETF | `tools/rotation.py --mode relative_strength --rs-days 252` (no skip month) | allowed | built, unmeasured |
| Crash-regime study | Ken French momentum deciles against the NATR regime on QQQ | n/a | not done |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe` | yes | published (Jegadeesh & Titman 1993) | in scope; data missing |
| `individual_stocks` | as members | published | in scope |
| `sector_etfs` | yes | published for industries (Moskowitz & Grinblatt 1999; RK19) | in scope |
| `index_etfs` | yes, country indices | published (AMP 2013; Novy-Marx 2012 international indices) | in scope |
| `futures`, `fx` | yes | published (AMP 2013; Novy-Marx 2012) | out of scope |
| `commodity_etfs` | partly | published for commodity futures (Novy-Marx 2012) | in scope |

## Evidence

### For

* **Jegadeesh & Titman (1993)**: buying 3–12-month winners and selling losers earns
  significant returns over 3–12 months, not explained by systematic risk; part of the gain
  dissipates over the next two years. (Abstract.)
* **Novy-Marx (2012)**: the effect comes mainly from returns 12 to 7 months before formation,
  in US stocks, international indices, commodities and currencies. (Abstract.)
* **Asness, Moskowitz & Pedersen (2013)**: momentum premia in eight markets and asset
  classes, negatively correlated with value. (Abstract.)

### Against, and what it means here

* **Daniel & Moskowitz (2016)**: momentum crashes follow declines in high-volatility panic
  states and coincide with the rebound; in March–May 2009 past losers rose about 163% against
  about 8% for winners. *For this project:* mostly a short-leg loss; long-only still holds
  last year's winners into the rotation.
* **Turnover and costs** of monthly decile rebalancing.
* **Data:** a universe without delisting returns inflates the result.

### What this repository has measured

Nothing on this rule.

## Evaluation

Not evaluated yet. The ETF form is unblocked: `allocator` mode over the core spread is too
small a cross-section (seven assets, one of them TQQQ); use the 11 SPDR sector ETFs
(`--preset sectors`, ask before fetching any missing ones) plus the core as extras, against
equal weight. The stock form waits on a universe.

## Influence ranking

Unrated.

## Failure modes

1. **Panic-state rebounds** (2009, 2020): winners lag sharply.
2. **Small cross-section:** with a few ETFs, the "top 20%" is one fund, and the result is a
   concentrated bet.
3. **Survivorship bias** in any stock test without delistings.

## Related and equivalent algorithms

* [Cross-Sectional Momentum](cross-sectional-momentum.md) (RK7) and
  [Sector Momentum Rotation](sector-momentum-rotation.md) (RK19): equivalent family,
  different universes and windows.
* [Residual Momentum](residual-momentum.md) (RK16) and
  [52-Week High Momentum](52-week-high-momentum.md) (RK14): variants.
* [Dual Momentum](dual-momentum-absolute-relative.md) (RK3): adds an absolute leg.
* [Value-Momentum Composite](value-momentum-composite.md) (RK5): this rule as one leg.

## Open questions

* Does the causal NATR regime on QQQ, lagged a month, separate momentum's good and crash
  months in Ken French's decile data?
* Does the skip month matter on ETFs, where the short-term reversal is weaker?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Jegadeesh, N., Titman, S. (1993). "Returns to Buying Winners and Selling Losers:
  Implications for Stock Market Efficiency." *Journal of Finance* 48(1), 65–91. Abstract.
* Novy-Marx, R. (2012). "Is Momentum Really Momentum?" *Journal of Financial Economics*
  103(3), 429–453. Abstract.
* Asness, C., Moskowitz, T., Pedersen, L. H. (2013). "Value and Momentum Everywhere."
  *Journal of Finance* 68(3), 929–985. Abstract.
* Daniel, K., Moskowitz, T. (2016). "Momentum Crashes." *Journal of Financial Economics*
  122(2), 221–247. Abstract; the 2009 figures from the working paper as summarised.
* Kenneth R. French data library (momentum factor, prior 2–12 returns). The CSV's own
  reference.
