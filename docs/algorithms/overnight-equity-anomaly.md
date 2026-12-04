---
name: overnight-equity-anomaly
title: Overnight Equity Anomaly
description: >-
  Hold from the close to the next open, isolating overnight returns; US equity returns since
  the 1990s have accrued largely overnight, and momentum profits accrue overnight while most
  other anomalies earn intraday. Reach for it as measurement (whether the grid's profits come
  from gaps or intraday swings) or as a gate (`rk154_overnight`); a close-to-open rotation
  fights the grid's per-lot targets, and overnight gaps are where a 3× ETF's largest losses
  arrive. Needs daily OHLC.
kind: algorithm
id: RK154
rank: 154
family: Calendar / intraday-overnight
roles: [entry_gate, signal, forecaster]
inputs: [ohlcv_daily, ohlcv_intraday]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, stock_universe]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk154_overnight]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:OvernightGate, research.catalog.leads:overnight_intraday]
related: [RK79, RK153, RK6]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Overnight Equity Anomaly

**Ledger ID RK154** · rank 154 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Hold from the close to the next open, isolating overnight returns. US equity returns since the 1990s have
accrued largely overnight, and Lou, Polk & Skouras (2019) show a "tug of war": momentum profits accrue
overnight, most other anomaly profits intraday, usually with opposite signs in the other half of the day.
It needs daily OHLC (minute bars for finer splits), present. It is built as the grid gate `rk154_overnight`
(`OvernightGate`), unmeasured, and as the measurement `leads.overnight_intraday`. Verdict: reference only;
useful to learn where the grid's profits come from, but a close-to-open strategy fights the grid's
hold-to-target lots, and on a 3× ETF overnight gaps carry the largest losses.

## The rule

### As published (Lou, Polk & Skouras 2019)

```
overnight return = open_t / close_{t-1} - 1; intraday return = close_t / open_t - 1
strategy: buy at the close, sell at the next open
measurement: decompose any strategy's returns into overnight and intraday parts
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Gap continuation | trade the gap intraday | RK79 |
| Turn of the month | calendar-day split | RK153 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily OHLC | `ohlcv_daily` | the split (required) | completed bars | present | — |
| Minute bars | `ohlcv_intraday` | finer splits | completed bars | present (TQQQ QQQ SPY IWM) | — |

## How it influences the outcome

* **Channel:** as measurement, a `forecaster`; as a gate, buy timing (`entry_gate`).
* **With the grid:** the grid's lots hold through nights anyway; the question is whether buying late in
  the session (to own the overnight) helps.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Return decomposition | `leads.overnight_intraday` | n/a | research code |
| Grid buy gate | `strategy_id: rk154_overnight` | allowed | built, unmeasured |
| Close-to-open rotation | — | allowed but sells every morning | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `individual_stocks`, `stock_universe` | yes (return location) | published (Lou et al. 2019; arXiv 2507.04481) | in scope |
| `leveraged_etfs` | mechanism; gap risk | in scope |

## Evidence

### For

* **Lou, Polk & Skouras (2019)**, *JFE* 134(1): across 14 strategies profits are earned entirely overnight
  or entirely intraday, typically with opposite signs; momentum's are overnight. (Abstract.)
* **arXiv 2507.04481 (2025)**: cumulative overnight returns of S&P 500 stocks far exceeded intraday
  returns over 2000–2021. (Abstract.)

### Against, and what it means here

* Two trades a day; costs and the opening auction eat much of the overnight return.
* Overnight gaps carry a 3× ETF's largest losses.

### What this repository has measured

Nothing published here; `leads.overnight_intraday` exists for the decomposition.

## Evaluation

Not evaluated; the useful run is a decomposition of the champion's P&L, not a screen.

## Influence ranking

Unrated.

## Failure modes

1. **Costs** of daily round trips.
2. **Gap losses** overnight.

## Related and equivalent algorithms

* [Opening Gap Continuation](opening-gap-continuation.md) (RK79), [Turn of the Month](turn-of-the-month-effect.md)
  (RK153), [12-1 Momentum](12-1-momentum-skip-month.md) (RK6, whose profits accrue overnight).

## Open questions

* What share of the champion grid's profit comes from overnight gaps?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Lou, D., Polk, C., Skouras, S. (2019). "A tug of war: Overnight versus intraday expected returns."
  *Journal of Financial Economics* 134(1), 192–213. Abstract.
* arXiv 2507.04481 (2025). Abstract.
