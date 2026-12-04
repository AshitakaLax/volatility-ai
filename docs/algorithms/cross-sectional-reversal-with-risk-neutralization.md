---
name: cross-sectional-reversal-with-risk-neutralization
title: Cross-Sectional Reversal with Risk Neutralization
description: >-
  Buy last week's or month's losers (and sell winners) after stripping out market, industry
  and cash-flow-news components; the residual reversal earns about four times the standard
  one's risk-adjusted return, and reversal pays like liquidity provision, more when volatility
  is high. Reach for its long-only half as a separate stock allocator; the grid is already a
  single-asset short-horizon reversal bet. Turnover is high and profits sit in illiquid names
  and the short leg. Needs daily closes of the universe.
kind: algorithm
id: RK215
rank: 215
family: Mean reversion / cross-sectional
roles: [allocator, relative_value]
inputs: [multi_asset_closes, stock_universe, benchmark_closes]
timeframe: weekly
asset_classes: [stock_universe, individual_stocks, sector_etfs]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:risk_neutral_reversal]
code: [research.strategies.allocators:risk_neutral_reversal, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.strategies.mean_reversion:contrarian_weights, research.strategies.mean_reversion:decayed_reversal_scores]
related: [C-MR1, RK33, RK90, RK7]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Cross-Sectional Reversal with Risk Neutralization

**Ledger ID RK215** · rank 215 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Buy last week's or last month's losers and sell the winners after removing market, industry and liquidity
exposure. The raw one-month reversal is a classic (Jegadeesh 1990; Lehmann 1990); stripping out industry moves
and cash-flow news makes it much stronger: Da, Liu & Schaumburg's (2014) residual reversal earns about four
times the standard strategy's risk-adjusted return. Reversal profits behave like pay for providing liquidity,
higher when volatility is high (Nagel 2012, C-MR1). It needs daily closes of a universe (ETFs present, stocks
not). It is built as the long-only `risk_neutral_reversal` allocator (backtest only), unmeasured. Verdict:
candidate, as a separate stock book; the caveat is that most gross profit is in illiquid names and the short
leg.

## The rule

### As published (Da, Liu & Schaumburg 2014)

```text
r_resid = r_i,(t-1) - beta' x factors (market, industry) - expected cash-flow news (analyst revisions)
long the lowest residual decile, short the highest; rebalance weekly or monthly
```

Here: `allocators.risk_neutral_reversal` ranks market-neutralised recent returns and holds the losers
long-only (`mean_reversion.contrarian_weights`, `decayed_reversal_scores`).

### Variants

| Variant | What changes | Source |
|---|---|---|
| VIX-conditioned reversal | scale with volatility | Nagel 2012 (C-MR1) |
| Long-term industry reversal | years, not weeks | RK90 |
| Residual s-score | OU on residuals | RK33 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Closes of the universe | `multi_asset_closes` | returns (required) | completed sessions | present for ETFs | — |
| The market | `benchmark_closes` | neutralisation | as above | present | — |
| Stock universe | `stock_universe` | the published stock form | members as of each date | missing | ask the user |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`); the published form is `relative_value`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only reversal allocator | `python -m tools.portfolio_book --allocator risk_neutral_reversal --rebalance weekly` | allowed; backtest only (roadmap §1) | built, unmeasured |
| Long/short | — | excluded | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | yes | published (Da et al. 2014; Jegadeesh 1990) | in scope; universe missing |
| `sector_etfs` | unknown | mechanism (weaker reversal in diversified ETFs) | in scope |

## Evidence

### For

* **Da, Liu & Schaumburg (2014)**, *Management Science* 60(3): residual reversal about four times the
  standard risk-adjusted return; long side tied to liquidity shocks, short side to sentiment. (Abstract.)
* **Nagel (2012)**: reversal as liquidity provision, rising with the VIX. (See C-MR1.)

### Against, and what it means here

* Turnover and costs; profits in illiquid names and the short leg.
* Momentum overwhelms reversal when news drives the move (the CSV's caveat).

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; the sector-ETF form can run in `allocator` mode weekly, against equal weight.

## Influence ranking

Unrated.

## Failure modes

1. **Costs** at weekly turnover.
2. **News-driven moves** that keep going.

## Related and equivalent algorithms

* [Market-Neutral Residual Mean Reversion](market-neutral-residual-mean-reversion.md) (RK33),
  [Long-Term Industry Reversal](long-term-industry-reversal-with-valuation-confirmation.md) (RK90).
* [Cross-Sectional Momentum](cross-sectional-momentum.md) (RK7): the opposite at 12 months.
* C-MR1.

## Open questions

* Is there any reversal among sector ETFs at weekly horizons?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Da, Z., Liu, Q., Schaumburg, E. (2014). "A Closer Look at the Short-Term Return Reversal." *Management
  Science* 60(3), 658–674. Abstract.
* Nagel, S. (2012). "Evaporating Liquidity." *Review of Financial Studies* 25(7). See C-MR1.
* Jegadeesh, N. (1990), *Journal of Finance* 45(3); Lehmann, B. N. (1990), *Quarterly Journal of Economics*
  105(1). Not re-checked.
