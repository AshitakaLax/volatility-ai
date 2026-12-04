---
name: state-filtered-momentum
title: State-Filtered Momentum
description: >-
  Run a momentum strategy only while the market is in a state where momentum has paid: up
  over the prior 36 months (Cooper, Gutierrez & Hameed) and not in a high-volatility panic
  (Daniel & Moskowitz); cash otherwise. Reach for it as a regime switch on a long-only
  momentum rotation or single-fund trend book; the volatility half matches this project's
  own finding that volatility regimes work. Few states and many thresholds invite data
  mining. Needs daily closes of the universe and a market series.
kind: algorithm
id: RK10
rank: 10
family: Factor / regime-aware momentum
roles: [regime_filter, allocator, signal]
inputs: [multi_asset_closes, benchmark_closes, realized_volatility]
timeframe: monthly
asset_classes: [stock_universe, sector_etfs, index_etfs, leveraged_etfs, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:state_filtered_momentum, catalog_exposure:state_momentum]
code: [research.strategies.allocators:state_filtered_momentum, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.strategies.natr_regime:calm_by_date, tools/rotation.py]
related: [RK6, RK7, RK1, X3, N5, V16]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# State-Filtered Momentum

**Ledger ID RK10** · rank 10 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Run a momentum strategy only when the market is in a state where momentum has historically
paid. The founding result: US stock momentum earned about 0.93% a month after the market had
risen over the prior three years and about −0.37% after it had fallen (Cooper, Gutierrez &
Hameed 2004). A later strand uses volatility: momentum crashes happen in high-volatility
"panic" states after declines (Daniel & Moskowitz 2016). It needs daily closes of the
universe and of a market series, all present. Two forms are built and unmeasured: the
portfolio-book allocator `state_filtered_momentum` (36-month market state, top-3 12-1
momentum) and the single-fund `catalog_exposure:state_momentum` (market state plus a
volatility-quantile panic filter). Verdict: candidate; the volatility filter is the
transferable part, since volatility-magnitude regimes are what this project's research found
robust (L1). The caveat: few states and free thresholds make data mining easy.

## The rule

### As published (Cooper, Gutierrez & Hameed 2004; Daniel & Moskowitz 2016)

```
state_t = UP   if market return over the prior L months > 0   (Cooper et al.: L = 36)
          DOWN otherwise
alternative state: market volatility high / low after a decline (Daniel & Moskowitz)
if state_t is favourable: hold the momentum portfolio (RK6 / RK7)
else: hold cash (or the market)
```

Here:

* `allocators.state_filtered_momentum(closes, market, state_lookback=756, lookback=252,
  skip=21, k=3)`: cross-sectional 12-1 momentum over every column but `market` while the
  market's 756-session return is positive; all cash otherwise.
* `catalog_exposure` with `catalog_signal: state_momentum` (one fund): long while the fund's
  12-1 momentum is positive, the fund is up over 756 sessions, and its 21-session realised
  volatility is not above the 80th percentile of its trailing year.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Market-return state | 12, 24 or 36-month market return | Cooper et al. 2004 |
| Volatility / panic state | high market volatility after a decline | Daniel & Moskowitz 2016 |
| Dynamic momentum | scale by forecast mean / variance of momentum | Daniel & Moskowitz 2016 |
| NATR state | this project's calm / turbulent regime (N5) | not built for momentum |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes of the universe | `multi_asset_closes` | the momentum ranking (required) | known after the close; act next session | present (core ETFs, warehouse funds) | — |
| Market closes | `benchmark_closes` | the state (required) | as above | present (SPY, QQQ) | — |
| Realized volatility | `realized_volatility` | the panic state (optional) | completed sessions only | present (computed) | — |

## How it influences the outcome

* **Channel:** whole-book exposure timing (`regime_filter`) over a momentum `allocator`.
* **Return:** gives up momentum's return in the early part of a new bull market (the state is
  still DOWN after a bear) and avoids its worst months.
* **Drawdown:** the volatility state targets exactly the panic rebounds where momentum crashes.
* **Turnover:** the state flips rarely (36-month return); the volatility filter flips more.
* **With the grid:** none directly. Applied to a grid sleeve rotation (X3), "off" would liquidate
  sleeves through the regime exit.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| ETF momentum rotation with a market state | `python -m tools.portfolio_book --allocator state_filtered_momentum --market SPY --preset sectors` | allowed; backtest only (roadmap §1) | built, unmeasured |
| Single-fund long-or-cash | `catalog_exposure`, `catalog_signal: state_momentum` | allowed (signal exits) | built, unmeasured |
| Gate X3's grid rotation by a regime | a `--regime` option for `--mode relative_strength` | allowed | not built |
| Gates on the Ken French momentum factor | research script | n/a | not done |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe` | yes | published (Cooper et al. 2004, US 1929–1995) | in scope; universe missing |
| `sector_etfs` | partly | mechanism (industry momentum, RK19) | in scope |
| `index_etfs`, `leveraged_etfs` | partly | mechanism, as a single-fund trend book | in scope; unmeasured |
| `individual_stocks` | as members | published | in scope |

## Evidence

### For

* **Cooper, Gutierrez & Hameed (2004)**, 1929–1995: momentum about 0.93% a month after positive
  market returns, −0.37% after negative ones; up-market profits reverse in the long run;
  macro factors do not explain them. (Abstract and index records.)
* **Daniel & Moskowitz (2016)**: crashes cluster in panic states and are partly forecastable; a
  dynamic strategy roughly doubles momentum's alpha and Sharpe ratio. (Abstract.)

### Against, and what it means here

* **Few states, many choices:** lookback, threshold and volatility measure are all free.
  *For this project:* treat any chosen filter as one of a family and deflate (C-ML4).
* **Contradicting evidence:** a 2006 EFMA paper reports results against the Cooper et al.
  prediction. (Search-result summary only.)
* **Late by construction** at turning points, as RK1.

### What this repository has measured

Nothing on this rule. Related: volatility-magnitude regimes beat direction regimes on the TQQQ
grid (L1).

## Evaluation

Not evaluated yet; data present. Pre-register: `exposure` mode with
`catalog_exposure:state_momentum`'s rule on the core spread (defaults; then vol_quantile 0.9;
then no volatility filter), and `allocator` mode with the sector ETFs and SPY as the market.

## Influence ranking

Unrated.

## Failure modes

1. **Late re-entry:** a 36-month state stays DOWN well into a recovery (2003, 2009–10).
2. **Threshold mining:** the published 36 months is one of several plausible windows.
3. **Single-fund form doubles up:** momentum and state both read the same fund's trend.

## Related and equivalent algorithms

* [12-1 Momentum](12-1-momentum-skip-month.md) (RK6) and
  [Cross-Sectional Momentum](cross-sectional-momentum.md) (RK7): the book being filtered.
* [Time-Series Momentum](time-series-momentum-tsmom.md) (RK1): the market-state test is TSMOM
  on the market with a 36-month lookback.
* N5 (causal NATR regime): the volatility state this project already uses.

## Open questions

* Does the NATR calm regime on QQQ separate Ken French momentum's good and crash months as
  well as the 36-month state?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Cooper, M. J., Gutierrez, R. C., Hameed, A. (2004). "Market States and Momentum." *Journal
  of Finance* 59(3), 1345–1365. <https://doi.org/10.1111/j.1540-6261.2004.00665.x>. Abstract
  and index records.
* Daniel, K., Moskowitz, T. (2016). "Momentum Crashes." *Journal of Financial Economics*
  122(2), 221–247. Abstract.
* "Momentum, market states and investor behavior." EFMA 2006 symposium paper. Search-result
  summary only.
