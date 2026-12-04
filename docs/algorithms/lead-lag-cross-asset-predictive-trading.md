---
name: lead-lag-cross-asset-predictive-trading
title: Lead-Lag Cross-Asset Predictive Trading
description: >-
  When one market absorbs news before a related one, trade the follower on the leader's last
  move; at tick level liquid assets and index futures lead, and the lagger's next mid-quote
  move is predictable about 60% of the time, but not by enough to pay the spread. Reach for it
  only as an entry-timing gate for the grid (`rk204_lead_lag`: do not buy TQQQ if its leader has
  already fallen). At one-minute bars the lead usually sits inside one bar. Needs synchronised
  intraday data of both legs.
kind: algorithm
id: RK204
rank: 204
family: Microstructure / lead-lag
roles: [entry_gate, signal, forecaster]
inputs: [ohlcv_intraday, benchmark_closes, trades_tick]
timeframe: intraday
asset_classes: [futures, index_etfs, leveraged_etfs, individual_stocks]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk204_lead_lag]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:LeadLagGate, research.catalog.leads:lagged_cross_correlation, research.catalog.leads:hy_lead_lag]
related: [RK221, RK252, RK253]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Lead-Lag Cross-Asset Predictive Trading

**Ledger ID RK204** · rank 204 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

When one market absorbs news before a related one, the leader's last move forecasts the follower's next. At
tick level the effect is well documented (Huth & Abergel): liquid assets lead illiquid ones, index futures
lead their stocks, and the leader's past predicts the lagger's next mid-quote move about 60% of the time,
but by less than the spread, so a liquidity-taking strategy cannot profit. It needs synchronised intraday
data; minute bars for QQQ and TQQQ are present, futures and ticks are not. It is built as the grid gate
`rk204_lead_lag` (`LeadLagGate`), unmeasured, over the Hayashi-Yoshida estimator (`leads.hy_lead_lag`).
Verdict: reference only; at one-minute frequency the lead usually sits inside one bar, so check the
measured best shift before building anything on it.

## The rule

### As published (Huth & Abergel; Hoffmann, Rosenbaum & Yoshida)

```text
lead time: theta* = argmax_theta |HY-corr(x_t, y_(t+theta))| on asynchronous ticks
signal: sign(leader return over the last theta*) = expected sign of the follower's next move
trade only if the expected move exceeds half the spread plus fees
gate here: no grid buy while the leader's last-window return is below a threshold
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Weekly lead of large over small stocks | weekly horizon | Lo & MacKinlay 1990 |
| Transfer entropy | information-theoretic lead | RK221 |
| Order-flow imbalance | flow leads price | RK252, RK253 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Minute bars of both legs | `ohlcv_intraday` | the bar-level lead (required) | bars up to t | present (QQQ, TQQQ, SPY, IWM) | — |
| The leader's closes | `benchmark_closes` | the leader | as above | present (QQQ) | — |
| Ticks | `trades_tick` | the published tick-level estimator | exchange time stamps | missing | ask the user (roadmap §9) |

## How it influences the outcome

* **Channel:** buy timing (`entry_gate`) from a short-horizon `forecaster`.
* **With the grid:** avoids buying TQQQ just before it catches up to a leader's fall; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid entry-timing gate | `strategy_id: rk204_lead_lag` | allowed | built, unmeasured |
| Lead measurement | `leads.hy_lead_lag` on QQQ vs TQQQ minute bars | n/a | research code |
| Latency trade | — | out of character (needs co-location) | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `futures` → `individual_stocks` | yes at tick level | published (Huth & Abergel) | futures out of scope |
| `index_etfs` → `leveraged_etfs` | mechanism | in scope; likely within one minute |

## Evidence

### For

* **Huth & Abergel** (arXiv 1111.7103): asymmetric cross-correlations, futures leading stocks; about 60%
  accuracy forecasting the lagger's next mid-quote move; no profit for market orders after the spread.
  (Abstract.)
* **Lo & MacKinlay (1990)**, *RFS* 3(2): large-stock returns lead small-stock returns weekly. (Not
  re-checked.)

### Against, and what it means here

* Timestamp leakage, latency, stale quotes and fees (the CSV's caveat); competed away.
* At bar frequencies the lead usually sits inside one bar.

### What this repository has measured

Nothing.

## Evaluation

Not screened; first measure the best shift with `leads.hy_lead_lag` on QQQ vs TQQQ minute bars. If it is
under one bar, there is nothing for a one-minute grid to use.

## Influence ranking

Unrated.

## Failure modes

1. **Sub-bar lead** invisible at minute frequency.
2. **Timestamp leakage** in a backtest.

## Related and equivalent algorithms

* [Transfer-Entropy Lead-Lag](information-theoretic-transfer-entropy-lead-lag-strategy.md) (RK221).
* [OFI Alpha Predictor](order-flow-imbalance-ofi-cross-sectional-alpha-predictor.md) (RK252),
  [Volume-Clock Imbalance Momentum](information-driven-volume-clock-imbalance-momentum.md) (RK253).

## Open questions

* What is the best HY shift between QQQ and TQQQ minute bars?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Huth, N., Abergel, F. "High frequency lead/lag relationships — Empirical facts."
  <https://arxiv.org/abs/1111.7103>. Abstract.
* Lo, A. W., MacKinlay, A. C. (1990). "When Are Contrarian Profits Due to Stock Market Overreaction?"
  *Review of Financial Studies* 3(2). Not re-checked.
* This repository: `research/catalog/leads.py`.
