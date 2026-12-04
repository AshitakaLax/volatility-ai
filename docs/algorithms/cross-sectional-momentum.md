---
name: cross-sectional-momentum
title: Cross-Sectional Momentum
description: >-
  Rank a universe by trailing return (typically 12 months, skipping the last) and hold the
  top k, optionally shorting the laggards. Reach for it as a long-only rotation allocator
  over ETFs or as the rule that picks which fund a grid sleeve runs in. The published
  premium comes from breadth and a short leg; a few-ETF version is a specification bet, and
  each switch out of a grid sleeve is a regime exit. Needs daily closes of the universe.
kind: algorithm
id: RK7
rank: 7
family: Trend / momentum (relative)
roles: [allocator, signal]
inputs: [multi_asset_closes]
timeframe: monthly
asset_classes: [sector_etfs, index_etfs, stock_universe, individual_stocks, bond_etfs, commodity_etfs, futures, fx]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:cross_sectional_momentum]
code: [research.strategies.allocators:cross_sectional_momentum, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, tools/rotation.py]
related: [RK6, RK19, RK65, RK3, RK16, X3]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Cross-Sectional Momentum

**Ledger ID RK7** · rank 7 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Rank a set of assets by trailing return and hold the leaders, optionally shorting the
laggards. It is the general form of which 12–1 stock momentum (RK6), sector rotation (RK19)
and factor momentum (RK65) are instances. It needs only daily closes of the universe, which
are present for ETFs. The academic premium is a long/short spread across many assets; the
long-only, few-asset version this project can run keeps the "own what is leading" half and
is closer to a tactical rotation than to the factor. Built as the portfolio-book allocator
`cross_sectional_momentum` (top 3, 252/21 sessions, equal weight) and as X3's top-1 rotation
of grid sleeves; both unmeasured. Verdict: candidate; the caveat is that with few assets the
result is decided by which assets were chosen (ReSolve's point about RK3).

## The rule

### As published (Jegadeesh & Titman 1993; Asness, Moskowitz & Pedersen 2013)

```
universe U, lookback k (3–12 months), skip s (0–1 month), top-k count n
every rebalance t:
    score_i = P_i(t-s) / P_i(t-k) - 1
    hold the n highest scores (equal or inverse-volatility weights)
    [academic form: short the n lowest]
```

Here: `allocators.cross_sectional_momentum(closes, lookback=252, skip=21, k=3)` scores the
return from 252 to 21 sessions before the last close and holds the top 3 equally, long-only;
X3 (`tools/rotation.py --mode relative_strength`) holds the single best by a 63-session
return, with cash when even the best is negative.

### Variants

| Variant | What changes | Source |
|---|---|---|
| 12–1 stock momentum | stocks, deciles | RK6 |
| Industry / sector momentum | industries or sector ETFs | Moskowitz & Grinblatt 1999; RK19 |
| Factor momentum | rank factor portfolios | Ehsani & Linnainmaa 2022; RK65 |
| Dual momentum | add an absolute (T-bill) hurdle | Antonacci; RK3 |
| Risk-weighted leaders | inverse-volatility weights on the top n | practitioner |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes of the universe | `multi_asset_closes` | the score (required) | known after the close; act next session | present for the core ETFs and the warehouse funds | Yahoo registry for more (ask first) |
| Stock universe | `stock_universe` | the stock form (optional) | members as of each date | missing | ask the user (roadmap §5) |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`).
* **Return:** tilts to recent leaders; long-only it keeps market beta.
* **Drawdown:** holds last year's leaders into a turn; rebound crashes come when laggards lead.
* **Turnover:** set by the rebalance cadence and the universe's dispersion.
* **With the grid and the no-loss guard:** in X3 each switch liquidates a grid sleeve through
  the regime exit, so switches cost realised losses; in the portfolio book sales go through
  the no-loss guard unless `--allow-loss`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF rotation book | `python -m tools.portfolio_book --allocator cross_sectional_momentum --universe ... --rebalance monthly` | allowed; backtest only (roadmap §1) | built, unmeasured |
| Choose the grid's fund | `python -m tools.rotation --mode relative_strength` (X3) | allowed (regime exits) | built, unmeasured |
| Long/short spread | — | excluded: short leg | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `sector_etfs` | yes | published (Moskowitz & Grinblatt 1999) | in scope |
| `index_etfs` | yes, country indices | published (AMP 2013) | in scope |
| `stock_universe`, `individual_stocks` | yes | published (Jegadeesh & Titman 1993) | in scope; universe missing |
| `bond_etfs`, `commodity_etfs` | partly | published for the underlying markets (AMP 2013) | in scope |
| `futures`, `fx` | yes | published (AMP 2013) | out of scope |

## Evidence

### For

* **Jegadeesh & Titman (1993)**: 3–12-month winners beat losers over 3–12-month holding
  periods. (Abstract.)
* **Asness, Moskowitz & Pedersen (2013)**: the premium in eight markets and asset classes,
  negatively correlated with value. (Abstract.)
* **Moskowitz & Grinblatt (1999)**: much of stock momentum is industry momentum. (Abstract.)

### Against, and what it means here

* **Daniel & Moskowitz (2016)**: crashes after panics, concentrated in the short leg's
  rebound. *For this project:* smaller long-only, but present.
* **Few assets, little premium.** *For this project:* ranking four ETFs is a rotation bet on
  those four; fix the universe in advance and score the family.
* **Whipsaw and rebalance timing** in narrow universes.

### What this repository has measured

Nothing on this rule.

## Evaluation

Not evaluated yet. `allocator` mode over the core spread (seven assets, k = 2) is runnable
now; the sector-ETF universe is the better test (RK19). Pre-register lookbacks 252/21
(published), 126/21 and 63/0 (X3's), against equal weight.

## Influence ranking

Unrated.

## Failure modes

1. **Panic-state rebounds:** last year's leaders lag the bounce.
2. **Specification luck** in a small universe.
3. **Switch cost on the grid:** every rotation out of a sleeve realises its open lots.

## Related and equivalent algorithms

* [12-1 Momentum](12-1-momentum-skip-month.md) (RK6),
  [Sector Momentum Rotation](sector-momentum-rotation.md) (RK19),
  [Cross-Sectional Factor Momentum Rotation](cross-sectional-factor-momentum-rotation.md)
  (RK65): equivalent rule on different universes.
* [Dual Momentum](dual-momentum-absolute-relative.md) (RK3): adds the absolute leg.
* [Residual Momentum](residual-momentum.md) (RK16): variant on residuals.
* [Top-K with Dropout](top-k-with-dropout-portfolio-rotation.md) (RK216): variant that limits
  turnover.

## Open questions

* Does holding the top two instead of one reduce X3's switch cost?
* Is a fixed universe of QQQ, RSP, XLP, USMV, GLD better than the sector set?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Jegadeesh, N., Titman, S. (1993). *Journal of Finance* 48(1), 65–91. Abstract.
* Asness, C., Moskowitz, T., Pedersen, L. H. (2013). "Value and Momentum Everywhere."
  *Journal of Finance* 68(3), 929–985. Abstract.
* Moskowitz, T., Grinblatt, M. (1999). "Do Industries Explain Momentum?" *Journal of
  Finance* 54(4), 1249–1290. Abstract.
* Daniel, K., Moskowitz, T. (2016). "Momentum Crashes." *Journal of Financial Economics*
  122(2), 221–247. Abstract.
