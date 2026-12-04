---
name: high-frequency-approach-to-momentum-trend-forecasting
title: High-frequency approach to momentum/trend forecasting
description: >-
  Concept page for ranked-list rows that forecast direction from intraday data. The intraday
  effect with published out-of-sample evidence is market intraday momentum: SPY's first
  half-hour return predicts its last half-hour (Gao et al.). Reach for it as the X1 buy gate
  (allow late-day grid buys only after a non-negative first half-hour), which measured as a
  refinement and was neutral inside Ultimate. Intraday data brings microstructure noise. Needs
  minute bars.
kind: concept
rank: 1598
family: Momentum / trend forecasting
roles: [entry_gate, signal, forecaster]
inputs: [ohlcv_intraday, ohlcv_daily]
timeframe: intraday
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, futures]
project_fit: reference_only
implemented: partial
strategy_ids: [hf_entry_gated]
code: [research.strategies.entry_gates:IntradayMomentumGate]
related: [X1, C-M1, RK79, RK1, RK110]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# High-frequency approach to momentum/trend forecasting

**Concept page** · shared by **4** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #1,598) ·
researched 2026-10-30 · revised 2026-12-03

## At a glance

The member rows carry no executable rule, so this page researches the task with the method: forecast direction
or relative strength from intraday data instead of daily closes. The high-frequency effect with published
out-of-sample evidence is market intraday momentum: on SPY, 1993–2013, the first half-hour return predicts the
last half-hour (Gao, Han, Li & Zhou 2018; out-of-sample R² about 1.2%). It needs minute bars, present for TQQQ,
QQQ, SPY and IWM. It is built as X1 (`entry_gates.IntradayMomentumGate` on `hf_entry_gated`): late-session
grid buys allowed only after a non-negative first half-hour. The gate batch moved CAGR about ±0.5 points, and
inside Ultimate X1 was neutral (Calmar 2.16, L3). Verdict: reference only, already measured as a refinement.

## What this page covers

The CSV rates every member *low confidence, reconstructed from the title*; this page researches what the
members share: intraday momentum forecasting.

## The task and its methods

```text
r_first = close(10:00) / prior close - 1 (first half-hour from the prior close)
predict sign of r_last = close(16:00) / close(15:30) - 1 from r_first (and the 12th half-hour)
X1 gate: block grid buys late in the session while r_first < -threshold
```

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Minute bars | `ohlcv_intraday` | half-hour returns (required) | bars up to t | present (TQQQ QQQ SPY IWM) | — |
| Prior close | `ohlcv_daily` | the first-half-hour return | completed session | present | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`) from an intraday `forecaster`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| X1 intraday-momentum gate | `hf_entry_gated` intraday momentum gate | allowed | built, measured (batch) |
| Last-half-hour trade | — | allowed but out of character | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | yes | published (Gao et al. 2018, SPY and ten ETFs) | in scope |
| `leveraged_etfs` | as a gate | measured (L3) | in scope |
| `futures`, `individual_stocks` | reported elsewhere | not checked | futures out of scope |

## Evidence

### For

* **Gao, Han, Li & Zhou (2018)**, *JFE* 129(2): first half-hour predicts the last half-hour on SPY; stronger
  on volatile and news days. (Abstract and summaries.)
* The daily trend effect (MOP 2012; Hurst et al. 2017).

### Against, and what it means here

* Microstructure noise; intraday data for few symbols.
* **Daniel & Moskowitz (2016)**: momentum crashes. (Abstract.)

### What this repository has measured

* Gate batch (N1–N4, X1, Q10): about ±0.5 points of CAGR; inside Ultimate X1 Calmar 2.16, neutral
  ([ultimate-algorithm.md](../../research/ultimate-algorithm.md) L3, experiment 18).

## Evaluation

Engine-measured (X1); no isolated screen needed.

## Influence ranking

Unrated (engine-measured as a refinement).

## Failure modes

1. **Small effect** against costs.

## Related and equivalent algorithms

* [Opening Gap Continuation](../opening-gap-continuation.md) (RK79), [Opening Range Breakout](../opening-range-breakout-orb.md)
  (RK110), [Time-Series Momentum](../time-series-momentum-tsmom.md) (RK1).
* X1, C-M1.

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was checked. Not
re-searched in the 2026-12-03 revision.

* Gao, L., Han, Y., Li, S. Z., Zhou, G. (2018). "Market intraday momentum." *Journal of Financial Economics*
  129(2), 394–414. Abstract and summaries.
* Moskowitz, T. J., Ooi, Y. H., Pedersen, L. H. (2012). "Time series momentum." *JFE* 104(2). Standard
  reference.
* Daniel, K., Moskowitz, T. J. (2016). "Momentum crashes." *JFE* 122(2), 221–247. Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 1598 | High-Frequency Scholarly Trend-Following ETF System MK-5 | Rough path theory / Signature methods / Equity factors | 12243 | 11845 | No |
| 1606 | High-Frequency Scholarly Trend-Following ETF System MK-65 | Rough path theory / Signature methods / Equity factors | 12245 | 11846 | No |
| 3672 | High-Frequency Scholarly Trend-Following ETF System Ver-30 | Neural operators / Continuous normalizing flows / ETF rotation | 11257 | 10664 | No |
| 3681 | High-Frequency Scholarly Trend-Following ETF System Ver-130 | Neural operators / Continuous normalizing flows / ETF rotation | 12017 | 10707 | No |
