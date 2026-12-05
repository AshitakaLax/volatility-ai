---
candidate: D4
name: absorption-ratio-regime
title: Absorption ratio regime
description: >-
  Measures how concentrated a market's risk is: the share of sector-ETF return variance taken
  up by the first principal component(s), and its 15-day shift against its one-year level.
  A sharp rise marks a fragile, tightly coupled market. Reach for it as a market-structure
  challenger to the NATR regime, to trigger the regime exit before volatility shows. Runs on
  daily sector closes already here. Contested: at one component it nearly equals mean
  absolute correlation, and a replication missed the pre-crash spikes.
family: Regime / systemic risk
roles: [regime_filter, exit_rule, risk_overlay, forecaster]
inputs: [multi_asset_closes, ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, sector_etfs]
proposed_fit: worth_testing
evidence: published
related: [A2, N5, V17, RK102, RK21, RK262]
aspect: regime
discovered: "2026-12-04"
batch: 2026-12-04-volatility-exits-review
status: brief
---
# Absorption ratio regime (D4)

Discovery brief for [algo-research](../../../../.claude/skills/algo-research/SKILL.md) ·
ledger entry D4 in [§8D](../../../algorithm_ledger.md#8d-discovery-batches) · batch
[2026-12-04-volatility-exits-review](README.md)

## Why it is here

The regime exit is the only sale allowed below cost, and the regime decides most of each book's
result (L1). Every book's regime is the NATR on one fund's (or QQQ's) bars: the size of
volatility. The absorption ratio measures something NATR cannot: how much of the market's
variance one factor drives. Kritzman et al. report that this concentration rose *before* most
large US drawdowns. If it did so out of sample, it would exit before the volatility that NATR
waits for. That matters because the losses the lessons record are a late exit and calm re-entry
inside a bear (L7, L8). It matters if, as the trigger (alone or as a vote with NATR), it improves
Calmar on TQQQ and loses less in 2022. It is ruled out if its exits merely coincide with NATR's,
if it adds flips, or if, as a replication found, the ratio falls rather than rises before crashes.

## The rule as published

Kritzman, Li, Page & Rigobon (2011). The summaries read confirm the measure, the spike-before-
drawdown finding and a timing experiment. The window, the component count and the thresholds below
are the scout's account of the paper; check them against its text (see Open questions).

```text
returns  : daily returns of N assets (the paper: US sectors and other broad markets)
Sigma[t] : exponentially weighted covariance over a 500-session window (decay as published)
AR[t]    = sum_{i=1..n} var(eigenvector_i) / sum_{j=1..N} var(asset_j)
           n = floor(N / 5)  (one component for 9 sector ETFs)
dAR[t]   = (mean AR over 15 sessions - mean AR over 1 year) / stdev of AR over 1 year
Decide at session t's close; act at t+1.
Published timing: risk off after dAR > +1 sigma; risk on again after it falls back
(the scout's rule: below 0) or after a sharp decline (dAR < -1 sigma).
```

- **Data tested on:** several broad markets, including US sectors and the US housing market
  (secondary; the exact universe and period were not read).
- **Long/short and leverage:** long equities or out of them. No short leg.
- **Costs and turnover:** not read.
- **Out-of-sample design:** a rolling, causal measure. Whether the thresholds were fixed before
  the period they were tested on is unclear (secondary).
- **Headline result:** most significant US drawdowns followed AR spikes; stocks depreciated
  significantly after spikes and appreciated after sharp declines. The timing rule kept investors
  out of much of the dot-com decline and the 2008 crisis (abstract and secondary).

### Variants

| Variant | What changes | Source |
|---|---|---|
| Mean absolute correlation | the average pairwise correlation instead of eigenvalues; nearly identical at one component | Shu (2026), SSRN preprint |
| Window and threshold changes | 10/126 sessions instead of 15/252; +1.5 sigma | the scout (unpublished) |

## The form the owner's rules allow

The published form is already long-or-cash on equities, so nothing is lost. The sector ETFs are
data only; nothing in the basket is traded. Its uses here:

1. **Regime exit trigger** on Ultimate's book (`lots_to_liquidate` with
   `execution.allow_signal_exit`): turbulent on dAR > +1 sigma, calm again below the re-entry
   level. Alone, or as a vote with NATR (exit when either fires, or when both do).
2. **Buy pause** (gate) on the grid while dAR is high. Gates are refinements (L3).
3. **Regime for `tools/leverage_stepdown.py`**, beside `--regime turbulence` (A2), which already
   computes a covariance over a basket.

## Inputs

| Input | Key | Required? | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Sector ETF daily closes (XLK XLF XLE XLI XLV XLY XLP XLU XLB, from 1998-12-22) | `multi_asset_closes` | required | align on common sessions; covariance from sessions up to t; act at t+1; never forward-fill a symbol into a decision | present (`data/external/yahoo_XLK.csv` and the rest; XLRE from 2015 and XLC from 2018 also present) | - |
| QQQ / TQQQ daily bars, for the traded fund and the NATR comparison | `ohlcv_daily` | required | known after the close; act next session | present | - |

Sector membership changed in 2018: XLC took names from XLK and XLY. Use the nine original
funds for one consistent basket, and treat the 2018 reshuffle as a known break.

## Evidence

### For

* **Kritzman, Li, Page & Rigobon (2011)**, *Journal of Portfolio Management* 37(4): most
  significant US stock drawdowns were preceded by spikes in the absorption ratio. Stocks fell
  significantly on average after spikes and rose after sharp declines. It also led the US housing
  bubble, and most global crises coincided with positive shifts. A timing rule kept investors out
  of much of the dot-com decline and the 2008 crisis. [checked: abstract]

### Against

* **Shu (2026)**, SSRN 7431138 (preprint): with the correlation matrix at one component, in
  equity universes with a dominant market factor, the absorption ratio is nearly identical to
  mean absolute correlation (correlation above 0.998 on S&P 500 and Fama-French 49 data). The
  covariance-matrix form of the original weakens this to about 0.90-0.95. [checked: secondary]
* **Portfolio Optimizer (blog), "The Absorption Ratio: Measuring Financial Risk, Part 2"**: on
  US data from 2000 to 2022, the ratio tended to *decrease* just before crashes, so the
  spike-before-crash pattern did not reproduce. A practitioner replication. [checked: secondary]
* **Chaykamhang (Chulalongkorn senior research)**: crisis prediction from the ratio was very
  sensitive to the crisis definition and the estimation window. [checked: secondary]

* **Pollet & Wilson (2010)**, *Journal of Financial Economics* 96(3): average correlation
  forecasts the market's quarterly excess return *positively* (high correlation is high
  aggregate risk, paid for). A regime that exits on high correlation exits into states followed
  by higher returns on that horizon; the regime must earn its keep on drawdown, not return.
  Added from the [2026-12-04 tail-risk review](../2026-12-04-tail-risk-review/README.md).
  [checked: abstract]

### Red flags and gaps

* No peer-reviewed out-of-sample replication of the timing rule was found by two searches
  (queries in the batch log). The two contrary results are a preprint and a blog.
* With nine sector ETFs, n = floor(9/5) = 1 component: exactly the case Shu finds equivalent to
  average correlation. Test the cheaper measure beside it.
* Sector returns share one market factor. In a broad sell-off, correlation and volatility rise
  together, so the ratio may coincide with NATR there and differ only in calm-looking build-ups.
* The scout's 3Comma Capital write-up (missed the 2011, 2022 and March 2026 shocks) was not read.
* The scout's "MDPI Entropy 2018" reference is Parker (2018), on information processing and
  absorption ratios, not a false-positive study.

## Closest existing entries

| ID | Relationship | Why |
|---|---|---|
| A2 | variant | the same author group and the same basket covariance, but turbulence measures a day's unusualness (Mahalanobis distance), not concentration |
| N5 / V17 | distinct | the NATR regime in use: the size of one asset's volatility |
| RK102 | distinct | an HMM regime on one asset's returns |
| RK21 | distinct | VIX-level regime: implied volatility, an outside series |
| RK262 | distinct | a topological contagion detector whose triage row names absorption ratio and average correlation as what it would have to beat |

## Evaluation sketch

- **Form:** exposure (long-or-cash on the regime), with dAR computed from the nine sector ETFs
  and passed as an `--extra` (lag 0: known at the close it is dated), applied to each asset. The
  regime exit itself is engine-only: a study on Ultimate's book.
- **Parameters:** the published default first, as the scout states it (500-session EWMA
  covariance, n = 1, dAR on 15 vs 252 sessions, out above +1 sigma, back in below 0). Alternatives: (a) out
  above +1.5 sigma; (b) 10 vs 126 sessions; (c) mean absolute correlation in place of AR, same
  shift and thresholds (Shu's equivalence).
- **Assets:** TQQQ QQQ SPY IWM TLT GLD AAPL, with the NATR(10)/median-100 regime on QQQ run
  beside it as the comparison.
- **What would count:** a moderate tier or better, or on TQQQ a better Calmar than NATR (or a
  NATR+AR vote) with 2022 no worse and no more flips. Exits that lead NATR's by sessions, not
  coincide with them, are the point. If (c) scores the same, the cheaper measure is the one to
  study.

## Open questions

* Read the paper's full text (MIT Sloan WP 4785-10, or the State Street copy) for the exact
  universe, the covariance window, the thresholds and the timing test's in- or out-of-sample
  design.
* Agreement with NATR: count the sessions where the two regimes differ, and the lead or lag of
  each exit, before spending a study.
* Whether to build AR beside `research/strategies/turbulence_regime.py`, which already computes a
  basket covariance causally.

## References

* Pollet, J. M., Wilson, M. (2010). "Average correlation and stock market returns." *Journal
  of Financial Economics* 96(3), 364-380. https://doi.org/10.1016/j.jfineco.2010.02.011
  [checked: abstract]
* Kritzman, M., Li, Y., Page, S., Rigobon, R. (2011). "Principal Components as a Measure of
  Systemic Risk." *Journal of Portfolio Management* 37(4), 112-126.
  https://doi.org/10.3905/jpm.2011.37.4.112 [checked: abstract]
* Shu, F. (2026). "The Absorption Ratio and the Mean Absolute Correlation." SSRN 7431138.
  https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7431138 [checked: secondary]
* Portfolio Optimizer. "The Absorption Ratio: Measuring Financial Risk, Part 2."
  https://portfoliooptimizer.io/blog/the-absorption-ratio-measuring-financial-risk/
  [checked: secondary]
* Chaykamhang, T. "Measuring Systemic Risk in the Global Equity Markets." Senior research,
  Chulalongkorn University.
  https://www.eba.econ.chula.ac.th/files/upload/files/research/5645860829%20Thanchanok%20Chaykamhang.pdf
  [checked: secondary]
* Parker, E. (2018). "The Relationship between the US Economy's Information Processing and
  Absorption Ratios: Systematic vs Systemic Risk." *Entropy* 20(9), 662.
  https://doi.org/10.3390/e20090662 [checked: cited only]
