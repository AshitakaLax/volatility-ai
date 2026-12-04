---
name: low-volatility-equity
title: Low-Volatility Equity
description: >-
  Hold the least volatile (or lowest-beta) assets of a universe; they have earned about the
  market's return with much smaller drawdowns. Reach for it as a defensive allocator or as
  the defensive leg of a rotation (minimum-volatility ETFs like USMV and SPLV), held only
  while its own volatility regime is calm. Concentrated in rate-sensitive sectors, lags
  speculative rallies, and fell with the market in March 2020. Needs daily closes.
kind: algorithm
id: RK18
rank: 18
family: Equity factor / defensive
roles: [allocator]
inputs: [multi_asset_closes, realized_volatility]
timeframe: monthly
asset_classes: [index_etfs, sector_etfs, stock_universe, individual_stocks]
project_fit: worth_testing
implemented: "yes"
strategy_ids: [book:low_volatility]
code: [research.strategies.allocators:low_volatility, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, tools/rotation.py]
related: [X2, RK129, RK60, RK61, RK22]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Low-Volatility Equity

**Ledger ID RK18** · rank 18 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Hold the least volatile (or lowest-beta) stocks. They have historically earned about as much
as the market, sometimes more, with much smaller drawdowns, contradicting the textbook link
between risk and return; the most cited explanation is that benchmarked managers cannot
exploit it (Baker, Bradley & Wurgler 2011). It needs only daily closes. The relevant form here
is the minimum-volatility ETF as a defensive place to park capital, which X2 already does
(`tools/rotation.py --mode defensive`, USMV among the candidates, held only while its own NATR
regime is calm), and the portfolio-book allocator `low_volatility` ranks a universe by
trailing volatility. Both unmeasured. Verdict: worth testing as the defensive leg; the caveat
is March 2020, when defensives fell with the market, and 2022, when rate-sensitive equities did.

## The rule

### As published (Baker, Bradley & Wurgler 2011; Ang et al. 2006)

```
monthly or quarterly: rank by trailing 1–3-year volatility (or beta)
hold the lowest quintile, equal- or inverse-volatility-weighted
ETF forms: USMV (minimum-variance optimisation), SPLV (100 lowest-volatility S&P 500 names)
```

Here: `allocators.low_volatility` holds the lowest trailing-volatility members of the universe
(equal weight) in the portfolio book; X2 chooses the best calm defensive (default XLP, XLU,
USMV, GLD) when the regime is off.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Low beta | rank on beta, not volatility | Frazzini & Pedersen 2014 (betting against beta, long/short) |
| Minimum variance | optimised weights | RK60 |
| Inverse volatility | weights ∝ 1/σ over all assets | RK129 |
| Defensive rotation | defensives only while their own regime is calm | X2 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes of the universe | `multi_asset_closes` | volatility ranking (required) | completed sessions; act next session | present for the core ETFs; USMV/SPLV/XLP/XLU via the registry | Yahoo registry (ask before fetching) |
| Realized volatility | `realized_volatility` | the score (required) | trailing window | present (computed) | — |
| Stock universe | `stock_universe` | the published stock form | members as of each date | missing | ask the user |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`); in X2, where the book goes when the regime is
  off.
* **Return / drawdown:** a defensive tilt lowers drawdown in ordinary corrections; it lags in
  speculative rallies.
* **With the grid:** in X2 the TQQQ grid's regime exit hands the book to a calm defensive; the
  defensive's own grid sleeve is liquidated when it turns turbulent.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Defensive leg of the TQQQ book | `python -m tools.rotation --mode defensive --defensive USMV SPLV XLP` | allowed | built, unmeasured |
| Low-volatility allocator | `python -m tools.portfolio_book --allocator low_volatility --universe ...` | allowed; backtest only (roadmap §1) | built, unmeasured |
| Betting against beta | — | excluded: short leg, leverage | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | yes | published (Baker et al. 2011, 1968–2008) | in scope; universe missing |
| `index_etfs` | yes, via min-vol ETFs | mechanism (the ETFs hold the published portfolio) | in scope |
| `sector_etfs` | partly | mechanism (low-volatility sectors) | in scope; concentration risk |

## Evidence

### For

* **Ang, Hodrick, Xing & Zhang (2006)**: high idiosyncratic volatility earns very low average
  returns. (As described in a review.)
* **Baker, Bradley & Wurgler (2011)**: high-beta and high-volatility stocks long
  underperformed; 1968–2008 low-volatility portfolios combined high returns with small
  drawdowns; benchmark mandates discourage the arbitrage. (Abstract.)
* **Frazzini & Pedersen (2014)**: leverage constraints flatten the security market line.
  (Abstract.)

### Against, and what it means here

* **Sector and rate concentration:** low-volatility stocks behave partly like bonds. *For this
  project:* 2022 hit them.
* **Lags speculative rallies** (the CSV's caveat).
* **Not a hedge in every crash:** in March 2020 defensives fell with the market, which is why X2
  checks each defensive's own NATR regime.

### What this repository has measured

Nothing on this rule.

## Evaluation

Not evaluated yet. `allocator` mode needs a universe where volatility differs meaningfully; the
core seven (TQQQ is always the most volatile) make it trivial. Pre-register on the sector ETFs
plus SPY, against equal weight. The X2 study is the engine-layer test.

## Influence ranking

Unrated.

## Failure modes

1. **Fast crashes** where correlations go to one (2020).
2. **Rate shocks** hitting bond-like equities (2022).
3. **Speculative rallies** leaving it behind.

## Related and equivalent algorithms

* [Inverse-Volatility Allocation](inverse-volatility-allocation.md) (RK129),
  [Global Minimum-Variance Portfolio](global-minimum-variance-portfolio.md) (RK60),
  [Risk Parity](risk-parity-equal-risk-contribution.md) (RK61): variants weighting by risk.
* [Volatility Targeting](volatility-targeting-risk-scaling.md) (RK22): the same insight in time
  rather than across assets.
* X2 (defensive rotation).

## Open questions

* Does X2 with USMV/SPLV help in 2020 and 2022 scored apart?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Ang, A., Hodrick, R., Xing, Y., Zhang, X. (2006). "The Cross-Section of Volatility and
  Expected Returns." *Journal of Finance* 61(1), 259–299. Described in a review; not opened.
* Baker, M., Bradley, B., Wurgler, J. (2011). "Benchmarks as Limits to Arbitrage:
  Understanding the Low-Volatility Anomaly." *Financial Analysts Journal* 67(1), 40–54.
  Abstract.
* Frazzini, A., Pedersen, L. H. (2014). "Betting Against Beta." *Journal of Financial
  Economics* 111(1), 1–25. Abstract.
* The CSV's own references: QuantConnect strategy library; PyPortfolioOpt.
