---
name: market-neutral-residual-mean-reversion
title: Market-Neutral Residual Mean Reversion
description: >-
  Regress each stock on market, sector or PCA factors, model the cumulative residual as an
  Ornstein-Uhlenbeck process, and buy when its s-score is unusually low (short when high),
  hedged factor-neutral (Avellaneda & Lee). Out of scope as published (short leg, hedges);
  the long-only s-score exists as research code for a buy signal on a fund that fell
  against its reference. Returns decayed through the 2000s and crashed in the August 2007
  unwind. Needs daily closes of the asset and its factor ETF.
kind: algorithm
id: RK33
rank: 33
family: Mean reversion / statistical arbitrage
roles: [relative_value, signal, entry_gate]
inputs: [multi_asset_closes, benchmark_closes]
timeframe: daily
asset_classes: [stock_universe, individual_stocks, sector_etfs]
project_fit: candidate
implemented: research
strategy_ids: []
code: [research.strategies.mean_reversion:s_score, research.strategies.mean_reversion:s_score_long_signal]
related: [C-MR2, RK75, RK37, RK73, RK16, RK215]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Market-Neutral Residual Mean Reversion

**Ledger ID RK33** · rank 33 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Regress each stock's returns on market, sector or statistical factors; treat the cumulative
residual as mean-reverting; buy stocks whose residual is unusually low and short those unusually
high, hedged factor-neutral. Avellaneda & Lee's version reached a Sharpe ratio of 1.44 after
costs over 1997–2007 with PCA factors, but only 0.9 over 2003–2007, and lost in the August 2007
quant unwind. It needs daily closes of the asset and its factor ETF, present for the ETFs held
here. The published form is out of scope (short leg, hedges); the long-only s-score is research
code (C-MR2, `s_score_long_signal`), not wired into any strategy. Verdict: candidate only as a
buy signal for a fund that has fallen against its reference; the caveat is that factor
misspecification turns "residual alpha" into hidden factor exposure.

## The rule

### As published (Avellaneda & Lee 2010)

```
residual_t = r_stock - beta x r_factor (rolling 60-day regression)
fit X = cumsum(residual) as Ornstein-Uhlenbeck: dX = kappa (m - X) dt + sigma dW
s = (X - m) / sigma_eq
open long s < -1.25, close long s > -0.50; open short s > 1.25, close short s < 0.75
```

Here: `mean_reversion.s_score` fits the OU on the residual against a sector-ETF factor;
`s_score_long_signal` keeps the long entries and exits only.

### Variants

| Variant | What changes | Source |
|---|---|---|
| PCA factors | statistical factors instead of ETFs | Avellaneda & Lee 2010 |
| Volume-adjusted | trading time instead of calendar time | Avellaneda & Lee 2010 |
| Pairs | one stock against another | RK37, RK73, RK75 |
| Cross-sectional reversal with risk neutralisation | short-horizon ranks | RK215 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Asset and factor-ETF closes | `multi_asset_closes` | residuals (required) | after the close; act next session | present for core ETFs | — |
| The factor (market or sector ETF) | `benchmark_closes` | the regression | as above | present | — |
| Stock universe | `stock_universe` | the published book | members as of each date | missing | ask the user |

## How it influences the outcome

* **Channel:** a spread trade (`relative_value`) as published; long-only, a buy `signal` or
  `entry_gate` when the asset is cheap against its factor.
* **Return / drawdown:** short-horizon reversal; the long-only form is net long and carries the
  factor's drawdown.
* **With the grid:** as a gate it would add buying when the fund lags its reference; the grid
  already buys pullbacks, so the overlap is large.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only s-score buy signal | `s_score_long_signal` | allowed | research code |
| Buy gate on a single-stock grid (e.g. AAPL against XLK) | not wired | allowed | not built |
| Market-neutral stat arb | — | excluded: short leg | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | yes | published (US equities 1997–2007) | in scope; universe missing |
| `sector_etfs` | as factors | published | in scope |

A leveraged fund against its own index has a mechanical residual (the leverage and drag), not a
mean-reverting one.

## Evidence

### For

* **Avellaneda & Lee (2010)**, *Quantitative Finance* 10(7): PCA-factor strategies, Sharpe 1.44
  after costs 1997–2007 and 0.9 in 2003–2007; sector-ETF factors 1.1 with similar decay; volume
  lifted ETF signals to 1.51 in 2003–2007; August 2007 consistent with Khandani & Lo's unwind.
  (Abstract.)
* **Krauss (2017)**, *Journal of Economic Surveys*: survey of pairs and residual stat arb.
  (Abstract.)

### Against, and what it means here

* Factor misspecification; crowding and deleveraging (August 2007).
* Returns decayed through the 2000s; borrow and turnover costs dominate.
* *For this project:* the long-only form keeps the factor's market risk and loses the hedge that
  made the published Sharpe.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet. A screen would use `exposure` mode on AAPL (core) with QQQ or XLK as the factor,
decision = 1 from s < −1.25 to s > −0.50; the other core ETFs lack a natural reference.

## Influence ranking

Unrated.

## Failure modes

1. **Hidden factor bets** from a wrong model.
2. **Unwinds** when crowded books deleverage.
3. **Regime change** in beta makes the residual drift.

## Related and equivalent algorithms

* [Ornstein-Uhlenbeck Spread Trading](ornstein-uhlenbeck-spread-trading.md) (RK75): equivalent OU
  machinery on a pair.
* [Cointegration-Based Pairs Trading](cointegration-based-pairs-trading.md) (RK37) and
  [Kalman Filter Dynamic Hedge Pairs](kalman-filter-dynamic-hedge-pairs.md) (RK73): variants.
* [Residual Momentum](residual-momentum.md) (RK16): residuals traded the other way, over months.
* C-MR2 (ledger catalog record).

## Open questions

* Does a long-only s-score gate improve a single-stock grid enough to matter?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Avellaneda, M., Lee, J.-H. (2010). "Statistical arbitrage in the US equities market."
  *Quantitative Finance* 10(7), 761–782. Abstract; thresholds as transcribed in ledger C-MR2.
* Krauss, C. (2017). "Statistical arbitrage pairs trading strategies: review and outlook."
  *Journal of Economic Surveys* 31(2), 513–545. Abstract.
* This repository: `research/strategies/mean_reversion.py`, ledger C-MR2.
