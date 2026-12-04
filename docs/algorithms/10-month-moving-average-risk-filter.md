---
name: 10-month-moving-average-risk-filter
title: 10-Month Moving-Average Risk Filter
description: >-
  Hold the asset while its month-end close is above its 10-month simple moving average,
  T-bills otherwise (Faber's tactical asset allocation filter). Reach for it as a slow
  long-or-cash regime on an unleveraged index or a multi-asset book, or as a re-entry
  permission for a leveraged grid; it sidesteps long bears, whipsaws in sideways years, and
  turns late in fast crashes. Needs only daily closes; direction regimes measured poorly on
  the TQQQ grid.
kind: algorithm
id: RK17
rank: 17
family: Trend / risk filter
roles: [regime_filter, signal, entry_gate]
inputs: [ohlcv_daily, risk_free_rate]
timeframe: monthly
asset_classes: [index_etfs, leveraged_etfs, bond_etfs, commodity_etfs, sector_etfs, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [catalog_exposure:sma]
code: [research.strategies.trend_regimes:sma_risk_on, research.strategies.tactical_allocation:faber_targets]
related: [RK1, RK62, RK3, V16, C-E2]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# 10-Month Moving-Average Risk Filter

**Ledger ID RK17** · rank 17 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Hold an asset while its month-end price is above its 10-month moving average; hold cash
otherwise. Faber's version gave "equity-like returns with bond-like volatility and drawdown"
over a century of US stocks and from 1973 across asset classes, but lagged stocks in six of
eight years after 2009. It needs only daily closes (a T-bill series for the cash leg's yield).
The repository has it daily (`--regime sma`, 200 sessions, on `tools/leverage_stepdown.py`
and `tools/rotation.py`; `catalog_exposure:sma`) and monthly as Faber TAA research code (C-E2).
Its relatives have been measured: the SMA200 family cut TQQQ's maximum drawdown from 81.68%
to 54.85% at a return cost (plan.md, with the same-session lookahead, V16), and causal
direction regimes on the TQQQ grid measured CAGR/max DD 0.06–0.63 against 1.30–1.40 for NATR
(L1). Verdict: candidate, as a re-entry permission rather than an exit; the caveat is that
every flip to "out" on the grid liquidates lots.

## The rule

### As published (Faber 2007, updated 2013/2018)

```
at each month end t:
    in  if close(t) > mean(month-end closes t-9 .. t)
    out (cash / T-bills) otherwise
act at the next session; Faber equal-weights several asset classes, each filtered independently
```

Here: `trend_regimes.sma_risk_on(daily, window=200)` is the daily form (close above its
200-session SMA, lagged one session); `tactical_allocation.faber_targets` is the monthly
multi-asset form; `catalog_exposure` with `catalog_signal: sma` holds the fund fully while
above the SMA.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Daily 200-session SMA | checked every session; more flips | Gayed & Bilello 2016 (on leveraged indices); `--regime sma` |
| Faber TAA | five asset classes, each filtered | Faber 2007; C-E2 |
| Minimum hold | at least N sessions between flips | N10 (`--min-hold`) |
| Crossover | fast SMA vs slow SMA | RK62 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes | `ohlcv_daily` | the filter (required) | month-end close known after the close; act next session | present | — |
| T-bill rate | `risk_free_rate` | the cash leg's return (optional) | daily FRED, lag a day | present (`fred_DGS3MO.csv`) | — |
| The market's closes | `benchmark_closes` | the filter on QQQ for TQQQ (optional, L15) | as above | present | — |

## How it influences the outcome

* **Channel:** whole-book exposure timing (`regime_filter`, `signal`); as an `entry_gate`, buy
  permission.
* **Return:** gives up the first months of recoveries and pays whipsaw in sideways years.
* **Drawdown:** cuts long bears (2000–02, 2008, 2022); nothing for crashes that start above the
  average.
* **Turnover:** a few flips a year monthly; about 27 flips in plan.md's daily SMA200 runs.
* **With the grid and the no-loss guard:** as a regime exit every "out" liquidates lots through
  `lots_to_liquidate` + `allow_signal_exit`; as a gate it only stops new lots.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Regime for the TQQQ grid | `python -m tools.leverage_stepdown --regime sma [--min-hold 5]` | allowed; each "out" liquidates | built; measured with lookahead (V16) |
| Defensive rotation regime | `python -m tools.rotation --mode defensive --regime sma` | allowed | built, unmeasured |
| Long-or-cash exposure book | `catalog_exposure`, `catalog_signal: sma`, `catalog_params: "window=210"` | allowed | built, unmeasured |
| Monthly Faber TAA | `tactical_allocation.faber_targets` | allowed | research code (C-E2) |
| Re-entry permission | as Ultimate's bear filter | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | yes | published (Faber: US stocks since 1900, other classes since 1973) | in scope |
| `leveraged_etfs` | partly | published (Gayed & Bilello 2016); measured with lookahead (V16) | in scope; flips are expensive |
| `bond_etfs`, `commodity_etfs` | yes | published (Faber TAA) | in scope |
| `sector_etfs`, `individual_stocks` | partly | mechanism | in scope; noisier |

## Evidence

### For

* **Faber (2007, updated)**: a 10-month SMA model on US equities since 1900 and other classes
  since 1973 gave comparable returns with much lower volatility and drawdown; the multi-asset
  version about 4.9% vs 3.5% excess with 6.6% vs 12.8% volatility in a secondary summary
  (attribution to 2007 or 2018 unconfirmed); the 2018 update reports US stocks' Sharpe up from
  0.45 to 0.80. (Abstract and summaries.)
* **Gayed & Bilello (2016)**: hold a leveraged index while above its 200-day average.
  (Summary.)

### Against, and what it means here

* **Whipsaw and late exits**; the CSV's own caveat: it "does not make a leveraged ETF safe".
* **Underperformed stocks in six of the next eight years after 2009** (Faber 2018 update).
* **Rebalance-date sensitivity** (a blog test cited in a summary).

### What this repository has measured

* plan.md's SMA200 regime flipped about 27 times; the trend-line family cut TQQQ's max drawdown
  from 81.68% to 54.85% at 28.87% CAGR against 39.15%, with the same-session lookahead (V16).
* Causal direction regimes on the TQQQ grid: CAGR/max DD 0.06–0.63 vs NATR's 1.30–1.40 (L1).

## Evaluation

Not evaluated yet; data present. Pre-register: `exposure` mode, monthly 10-month SMA (published),
then daily 200-session and daily 200 with a 5-session minimum hold, on the core spread, TQQQ
also from QQQ. A study, if earned: the monthly form as the Ultimate re-entry filter.

## Influence ranking

Unrated.

## Failure modes

1. **Whipsaw** near the average in sideways years.
2. **Late in fast crashes** (2020) and late back in (V-shapes).
3. **Liquidation cost** on the grid at every "out".

## Related and equivalent algorithms

* [Time-Series Momentum](time-series-momentum-tsmom.md) (RK1): equivalent family (Levine &
  Pedersen 2016).
* [Dual Moving-Average Crossover](dual-moving-average-crossover.md) (RK62): variant.
* [Dual Momentum](dual-momentum-absolute-relative.md) (RK3): the same idea with an asset choice.
* V16 (SMA200 regimes), C-E2 (Faber TAA).

## Open questions

* Does the monthly check's lower flip count beat the daily 200-session form under causal
  booking?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Faber, M. T. (2007). "A Quantitative Approach to Tactical Asset Allocation." *Journal of
  Wealth Management* 9(4); updated 2009 and 2013/2018. SSRN 962461. Abstract and secondary
  summaries.
* Gayed, M., Bilello, C. (2016). "Leverage for the Long Run." Charles H. Dow Award paper.
  Summary.
* This repository: `plan.md` (V16), [ultimate-algorithm.md](../research/ultimate-algorithm.md)
  (L1), `research/strategies/trend_regimes.py`, `research/strategies/tactical_allocation.py`.
