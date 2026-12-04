---
name: dual-momentum-absolute-relative
title: Dual Momentum (Absolute + Relative)
description: >-
  Monthly, hold whichever of a few assets has the best trailing 12-month return, but only if
  it also beat T-bills; otherwise hold the safe asset (Antonacci's GEM). Reach for it as a
  long-only rotation or defensive allocator across index ETFs: absolute momentum cuts
  drawdown, relative momentum picks the leader. Fits the owner's rules as published, but
  its parameters are arbitrary, it decayed after publication, and it lags turns. Needs daily
  closes of the universe and a T-bill series.
kind: algorithm
id: RK3
rank: 3
family: Trend / allocation
roles: [allocator, regime_filter, signal]
inputs: [multi_asset_closes, risk_free_rate]
timeframe: monthly
asset_classes: [index_etfs, bond_etfs, sector_etfs, commodity_etfs, leveraged_etfs]
project_fit: worth_testing
implemented: "yes"
strategy_ids: []
code: [tools/rotation.py]
related: [RK1, RK7, RK17, RK19, X3, X2, X5, C-E2, A5]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Dual Momentum (Absolute + Relative)

**Ledger ID RK3** · rank 3 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Each month, rank a few assets by their trailing 12-month return and hold the leader
(**relative momentum**), but only if it also beat T-bills over the same window
(**absolute momentum**); otherwise hold the safe asset. Antonacci's argument is that the
two legs do different jobs: relative momentum picks where the return is, absolute momentum
cuts volatility and drawdown. It is the only one of the top three ranked algorithms that
fits the owner's rules as published: long-only ETFs, one trade a month at most. It needs
daily closes of the universe and a T-bill series, both present. The repository has a
version of it (X3, `tools/rotation.py --mode relative_strength`) that differs from GEM in
lookback (63 sessions), hurdle (zero), rebalance (daily) and holding (the champion grid in
the chosen ETF), and has never been measured on real data. Verdict: worth testing, both as
built and as published; the caveat is that its specification choices are statistically
indistinguishable from each other (ReSolve 2019), so a chosen one is unpaid risk.

## The rule

### As published: Global Equities Momentum (Antonacci 2014)

```
once a month, on total-return indices:
    if R12(S&P 500) > R12(T-bills):                    # absolute momentum
        hold argmax(R12(S&P 500), R12(MSCI ACWI ex-US)) # relative momentum
    else:
        hold US aggregate bonds                          # the safe asset
```

`R12` is the trailing 12-month total return. Four parameters: the universe, the safe asset,
the hurdle and the lookback. The 1974–2013 backtest used MSCI World ex-US before ACWI ex-US
existed and, per secondary reviews, deducted no transaction costs.

General form: `best = argmax_i R_k(A_i)`; hold `best` if `R_k(best) > R_k(T-bills)`, else
the safe asset; rebalance at month end, act the next session.

### What volatility-ai has (ledger X3)

`assign_relative_strength` in `tools/rotation.py`:

```python
rs = (closes / closes.shift(days) - 1.0).shift(1)  # through the PREVIOUS session
best = row.idxmax()
out[day] = best if row[best] > 0 else CASH  # absolute momentum against zero
```

| | GEM | X3 as built |
|---|---|---|
| Universe | S&P 500, ACWI ex-US | `--universe`, default QQQ RSP XLP USMV |
| Lookback | 12 months | `--rs-days`, default **63 sessions** |
| Hurdle | T-bills over the same window | **zero** |
| Safe asset | aggregate bonds | cash at the engine's cash yield |
| Rebalance | monthly | **every session** |
| What is held | the index | **the champion grid** in that ETF; a sleeve is liquidated when rotated out (`allow_signal_exit`) |

Daily reassignment can switch far more often than monthly, and each switch is a regime exit
that may sell lots below cost.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Absolute momentum alone | one asset, long-or-cash | Antonacci 2013; RK1 |
| Relative momentum alone | always hold the leader | cross-sectional momentum, RK7 / RK19 |
| Defensive rotation | defensives chosen by their own volatility regime | X2 here |
| Faber TAA | each asset filtered by its 10-month SMA, equal weight | Faber 2007; RK17, C-E2 |
| Blended lookbacks | average the 1/3/6/12-month ranks | practitioner variants (accelerating dual momentum) |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes of each candidate | `multi_asset_closes` | both legs (required) | known after the close; act next session | present for QQQ SPY IWM TLT GLD; others via the Yahoo registry | `tools/fetch_market_inputs.py` (ask before fetching new symbols) |
| T-bill rate | `risk_free_rate` | the published hurdle and the safe asset's yield | daily FRED print, lag one day | present (`fred_DGS3MO.csv`) | — |
| Total-return series | `corporate_actions` | dividends in R12 (optional; GEM uses total returns) | ex-dates known in advance | present (warehouse splits and dividends) | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) and whole-book exposure timing
  (`regime_filter` through the absolute leg).
* **Return:** follows the leading asset with a lag; gives up the first leg of each recovery.
* **Drawdown:** the absolute leg moves the book to the safe asset in long bears (2008, 2022);
  it does nothing in a fast crash that starts from a positive 12-month return.
* **Turnover:** a few switches a year when monthly; many more when assigned daily (X3).
* **With the grid and the no-loss guard:** in X3 each rotation out of an ETF liquidates its
  grid sleeve through the regime exit, realising any losses; the rotation's switch count is
  therefore its cost.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Rotation of grid sleeves | `python -m tools.rotation --mode relative_strength --rs-days 252 --universe ...` | allowed (regime exits) | built, unmeasured |
| GEM as published (index held, monthly, T-bill hurdle) | needs a monthly-rebalance option and a T-bill hurdle in `tools/rotation.py` | allowed | not built |
| Portfolio-book allocator | a `dual_momentum` allocator in `research/strategies/allocators.py` for `tools/portfolio_book.py` | allowed (backtest only, roadmap §1) | not built |
| Re-entry permission for the TQQQ grid | the absolute leg on QQQ as the Ultimate bear filter (RK1) | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | yes | published (GEM on equity indices; Antonacci 2012, 2014) | in scope |
| `bond_etfs` | yes, as the safe asset | published (GEM) | in scope; bonds fell with stocks in 2022 (X5) |
| `sector_etfs` | partly | published for relative momentum across sectors (RK19); mechanism for the combination | in scope |
| `commodity_etfs` | partly | published (Antonacci 2013: absolute momentum on real assets) | in scope |
| `leveraged_etfs` | partly | mechanism | in scope; rank a leveraged fund by its index's return (L15), since its drag biases its own trailing return down |

## Evidence

### For

* **Antonacci (2012, published 2017)**: relative strength first, then absolute momentum
  against T-bills as hurdle and alternative; absolute momentum "does far more to lessen
  volatility and drawdown". A Quantpedia summary lists 1974–2011 at about 15% a year and
  14% volatility. (Abstract and summaries.)
* **Antonacci (2013)**: absolute momentum identifies regime change and works as an overlay
  on stocks, bonds, real assets, 60/40 and risk parity. (Abstract.)
* **The components:** cross-sectional momentum (Jegadeesh & Titman 1993) and time-series
  momentum (RK1). Antonacci's site reports GEM about 4.4 points a year above the S&P 500
  from 1950, with the warning to judge it over a full cycle. (Site summary.)

### Against, and what it means here

* **Post-publication decay**: an ETF replication (SPY, VEU, AGG) reports a marked drop after
  publication (Price Action Lab). *For this project:* one replication, but the original
  record is a backtest chosen with hindsight.
* **Arbitrary parameters, unpaid risk** (ReSolve 2019): alternative lookbacks and universes
  are statistically indistinguishable, and outcomes differ a lot by specification. *For this
  project:* fix the specifications in advance and score them as a family.
* **Whipsaw and momentum crashes** (Daniel & Moskowitz 2016): the V-shaped rebound hurts
  both legs.

### What this repository has measured

Nothing on dual momentum itself. Related: direction regimes gating the TQQQ grid measured
poorly (L1); TSMOM-type filters on RSP and QQQ reached Calmar 0.23–0.47 against RSP
buy-and-hold's 0.31 (ultimate-rsp.md A1); defensives fell with the market in March 2020,
which is why X2 checks each defensive's own NATR regime.

## Evaluation

Not evaluated yet; the core data is present.

* **Form:** `allocator` mode over the spread, GEM's general form: monthly, 252-session
  lookback, T-bill hurdle, cash as the safe asset. Alternatives fixed in advance: lookback
  126 and 63; zero hurdle.
* **Spread:** QQQ SPY IWM TLT GLD (the core minus the single stock and the leveraged fund,
  which would be ranked through QQQ); AAPL omitted as a candidate.
* **A study, if earned:** X3 as built and as published (index held vs grid held), on the
  13 QQQ corrections and 2022 apart, with the switch count beside every result, scored with
  deflated Sharpe and PBO.

## Influence ranking

Unrated.

## Failure modes

1. **The safe asset is not safe.** GEM's bonds fell with stocks in 2022 (X5); cash at the
   T-bill rate avoids it.
2. **A narrow universe concentrates the bet.** With QQQ in it the rotation usually holds QQQ
   in a Nasdaq-led bull market and adds value only at the turns.
3. **Signal lag on a leveraged candidate.** TQQQ's drag would bias its ranking down in
   volatile years.
4. **Day-of-month luck.** With few switches, the rebalance day matters; average over every
   trading day of the month.

## Related and equivalent algorithms

* [Time-Series Momentum](time-series-momentum-tsmom.md) (RK1): the absolute leg.
* [Cross-Sectional Momentum](cross-sectional-momentum.md) (RK7) and
  [Sector Momentum Rotation](sector-momentum-rotation.md) (RK19): the relative leg.
* [10-Month Moving-Average Risk Filter](10-month-moving-average-risk-filter.md) (RK17) / C-E2:
  variant, a moving-average absolute filter per asset.
* X2 (defensive rotation), X3 (relative-strength rotation, this rule's implementation), A5
  (HRP weights in the same harness).

## Open questions

* Hold the grid or the index while an asset is selected?
* Is a 12-month lookback too slow for a 3× lead? Dual momentum *inside* the volatility regime
  (rotate only while turbulent) is the X2 shape with a momentum choice.
* Should TQQQ be a candidate, ranked on QQQ's return (L15)?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Antonacci, G. (2012). "Risk Premia Harvesting Through Dual Momentum." SSRN 2042750;
  *Journal of Management & Entrepreneurship* 11(1), 2017. Abstract and summaries.
* Antonacci, G. (2014). *Dual Momentum Investing.* McGraw-Hill. Reviews and descriptions of
  GEM.
* Antonacci, G. (2013). "Absolute Momentum: A Simple Rule-Based Strategy and Universal
  Trend-Following Overlay." SSRN 2244633. Abstract.
* ReSolve Asset Management (2019). "Global Equity Momentum: A Craftsman's Perspective."
  Advisor Perspectives, 2019-05-06. Summary.
* Price Action Lab, post-publication analysis of GEM.
  <https://www.priceactionlab.com/Blog/?p=68274>. Summary.
* Jegadeesh, N., Titman, S. (1993). "Returns to Buying Winners and Selling Losers." *Journal
  of Finance* 48(1), 65–91. Not re-checked.
* Daniel, K., Moskowitz, T. (2016). "Momentum Crashes." *Journal of Financial Economics*
  122(2), 221–247. Abstract.
* This repository: `tools/rotation.py` (X2, X3), ledger X5.
