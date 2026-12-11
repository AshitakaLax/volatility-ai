---
candidate: D47
name: drift-burst-flash-crash-buy-pause
title: Drift Burst Flash-Crash Buy Pause
description: >-
  Christensen, Oomen and Renò's drift burst t-statistic, computed causally on the traded fund's
  minute bars: a large negative value marks a multi-minute selling cascade, during which the grid
  stops placing new buy rungs, and resumes when the statistic decays. Reach for it inside the
  session, where a plain grid buys every rung straight down a flash crash. Needs minute bars; the
  published work tests reversal, not a trading rule, and buy gates have moved this project's CAGR
  only about half a point.
family: Intraday / jump and drift detection
roles: [entry_gate, execution]
inputs: [ohlcv_intraday]
timeframe: intraday
asset_classes: [leveraged_etfs, index_etfs, individual_stocks]
proposed_fit: candidate
evidence: published
related: [RK247, C-MS6, X1, X4, C-G3, C-G2]
aspect: entry
discovered: "2026-12-11"
batch: 2026-12-11-refined-intraday-algorithms-review
status: brief
---
# Drift Burst Flash-Crash Buy Pause (D47)

Discovery brief for [algo-research](../../../../.claude/skills/algo-research/SKILL.md) ·
ledger entry D47 in [§8D](../../../algorithm_ledger.md#8d-discovery-batches) · batch
[2026-12-11-refined-intraday-algorithms-review](README.md)

## Why it is here

The grid's risk is inventory (L2): every lot bought on the way down needs a larger recovery. In
a minute-scale cascade the champion's 0.075% step fills many rungs within a few minutes, so the
book's average cost is set by the cascade's path, not by where it ends. A drift burst test
separates a directional explosion (drift overwhelming volatility for minutes) from ordinary
noise. Pausing new rungs while it is strongly negative would buy the same correction later and
lower. The paper's reversal finding says the bottom of a burst is where liquidity provision
pays, which is also where the pause should end. It matters if it lowers the average cost of
lots bought in cascades (or the intrabar adverse excursion of fills) without cutting the count
of lots that reach their target. It is ruled out if, like the entry gates before it (L3), it
moves CAGR within half a point, or if the reversal starts before the pause lifts, so the book
buys the rebound higher.

## The rule as published

Christensen, Oomen & Renò (2022), *Journal of Econometrics* 227(2), 461-497; working papers
CREATES RP 2016-28 and arXiv 2601.08974 (a November 2020 draft). Only the abstract and search
summaries were read here: the kernel, bandwidths, lag rule and critical values below are the
pasted list's reading of the paper (its Eq. 25), not verified.

```text
r[j]      = log return of 1-minute bar j (the traded fund, regular session)
Ybar[j]   = pre-averaged returns, window k_n = 3, weight g(x) = min(x, 1-x)
K(x)      = exp(-|x|) for x <= 0 (left-sided, so causal)
mu_hat[t] = (1/h) * sum_{i<=t} K((t_i - t)/h) * Ybar[i]                 h  = 5 min
sig2[t]   = (1/h') * HAC long-run variance of K-weighted Ybar, Parzen
            weights, L_n = 2(k_n - 1) + 10 = 14 lags                       h' = 5h = 25 min
T[t]      = sqrt(h) * mu_hat[t] / sqrt(sig2[t])

Decide at bar t's close, act from bar t+1:
  T[t] < -c (c = 4.0)        -> pause new buy rungs for M = 10 bars (held lots still sell)
  |T[t]| < 1 and bar volume / time-of-day mean volume > 1.5 -> lift the pause early
```

- **Data tested on:** US equity and futures markets at high frequency (abstract); details not
  read.
- **Long/short and leverage:** none; a detection and event study.
- **Costs and turnover:** not applicable.
- **Out-of-sample design:** none reported in what was read.
- **Headline result:** drift bursts occur about once a week on average; most are followed by
  price reversion, so they read as flash crashes, and the reversal is stronger for negative
  bursts with large volume (abstract). The list's "about 71% revert, R² 21-51% at c = 4.0-4.5"
  was not seen.

### Variants

| Variant | What changes | Source |
|---|---|---|
| No pre-averaging (k_n = 1) | raw minute returns; the list expects TQQQ's 1-bp spread to make little noise | the list |
| Fixed cooldown | resume after M bars regardless of volume | the list |
| Thresholds c = 3.5, 4.5 | sensitivity; overlapping t-statistics are autocorrelated, so c needs calibrating | the list |
| Lee-Mykland single-bar jump pause | flags one bar, not a multi-minute burst; ledger D51 | Lee & Mykland 2008 |

## The form the owner's rules allow

As published it is a test, not a trade, so nothing breaks the brief. Its form here is a buy
pause inside the session: while paused, no new buy rungs are placed or filled; open lots keep
their profit-only targets; nothing sells below cost. It plugs in as an intraday gate on
`hf_entry_gated` (beside X1's `IntradayMomentumGate` in `research/strategies/entry_gates.py`),
or as a buy policy in the buy x sell composition. The reversal finding suggests a second use, a
reversal lot when the burst ends (X4's channel), which should be measured apart from the pause.

## Inputs

| Input | Key | Required? | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| TQQQ (or QQQ) 1-minute OHLCV, with volume | `ohlcv_intraday` | required | T[t] uses bars <= t; act from bar t+1 | present on the owner's machine (warehouse from 2016, used by every recent study); absent in this cloud checkout | `python cli.py fetch-data --symbol TQQQ --days N --timeframe 1Min`, then `tools/build_warehouse.py --ingest TQQQ` |
| Time-of-day mean volume (for the early lift) | `ohlcv_intraday` | optional | trailing sessions only | present (derived from the same minute bars) | - |

Without the volume condition the pause runs on its fixed cooldown.

## Evidence

### For

* **Christensen, Oomen & Renò (2022)**, *Journal of Econometrics* 227(2): drift bursts about
  weekly across markets; most followed by reversion; stronger after negative, high-volume
  bursts; consistent with endogenous demand for immediacy in crashes. [checked: abstract]

### Against

* **Laurent & Shi (2018 working paper, halshs-01944449)**: a non-zero drift biases volatility
  estimation and weakens jump identification (volatility overstated by more than 40% in some
  simulations): drift and volatility bursts are hard to tell apart. [checked: secondary]
* **Renò and co-authors' later work** on a test for volatility explosions notes that a large
  positive local autocovariance statistic can reflect a drift or a volatility explosion, so a
  burst flagged as drift may be a volatility burst. [checked: secondary]
* The project's own bar: buy gates moved CAGR about ±0.5 points and did little inside Ultimate
  (L3); X1, the nearest intraday gate, is a refinement at best.

### Red flags and gaps

* The paper studies what follows a burst; it does not test pausing a buyer during one. A pause
  that lifts after the reversal has begun buys the rebound higher than the grid would have.
* Overlapping t-statistics are serially correlated: the published critical values may not carry
  to a statistic re-evaluated every minute. Calibrate c from the statistic's own distribution on
  calm sessions, walk-forward.
* The full text could not be read here (arXiv was unreachable), so the kernel, bandwidths and
  the reversal numbers are the list's.
* No replication or trading test was found by two searches (queries in the batch log).

## Closest existing entries

| ID | Relationship | Why |
|---|---|---|
| RK247 | distinct | VPIN, a flow-toxicity gate with disputed evidence; D47 needs no trade signs |
| X1 | distinct | intraday momentum blocks buys late in a down session; D47 acts within minutes of a cascade at any time of day |
| C-MS6 | distinct | leveraged-ETF close rebalancing; a time-of-day flow, not a detector |
| X4 | variant (of the reversal use only) | capitulation-bounce entries; the reversal lot after a burst is the same channel at minute scale |
| C-G2, C-G3 | distinct | change rung placement by inventory or volatility; D47 pauses rungs |

## Evaluation sketch

- **Form:** engine-only (an intraday buy pause the daily screen cannot represent), on the TQQQ
  grid (`hf_entry_gated`, then inside Daily Ultimate's calm grid), causal intrabar fills.
- **Parameters:** h = 5 min, h' = 25 min, k_n = 3, c = 4.0, M = 10 bars first. Alternatives:
  (a) k_n = 1; (b) c calibrated to the 99.9th percentile of |T| on the previous year's
  sessions; (c) fixed cooldown without the volume lift.
- **Assets:** TQQQ (traded), with QQQ and SPY to see whether the burst should be read on the
  fund or the index (L15 says the regime is better read from the market; this is a fill-level
  rule, so the fund's own bars may be right).
- **What would count:** the average cost of lots bought during flagged bursts falls, the count of
  lots reaching target does not, and Calmar beats both the ungated book and a null that pauses
  for the same number of minutes at shuffled times. A change within half a point of CAGR on
  either side is L3 again.

## Open questions

* Read the full text: the kernel, bandwidths, critical values, the markets and the reversal
  horizon. Is the reversion measured over minutes or the rest of the session?
* How many bursts does TQQQ show in 2016-2026, and how many fall in calm sessions, where the grid
  is buying? A calm-grid lever acts only on calm sessions (market-state signals).
* Does the champion's fixed 0.075% step already fill so many rungs in a burst that the pause
  changes nothing, or is the account's cash the binding limit?

## References

* Christensen, K., Oomen, R., Renò, R. (2022). "The drift burst hypothesis." *Journal of
  Econometrics* 227(2), 461-497. https://doi.org/10.1016/j.jeconom.2020.11.004;
  working paper https://arxiv.org/abs/2601.08974 [checked: abstract]
* Laurent, S., Shi, S. (2018). "Volatility estimation and jump detection for drift-diffusion
  processes." AMSE working paper 2018-43, halshs-01944449. [checked: secondary]
