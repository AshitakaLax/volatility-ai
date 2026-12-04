---
name: opening-gap-continuation
title: Opening Gap Continuation
description: >-
  When the market gaps at the open and the first minutes confirm it, trade in the gap's
  direction for the rest of the session; the first half-hour return from the prior close
  predicts the last half-hour in SPY. The day trade is out of scope; reach for its downside
  half as a grid buy gate (`rk79_gap`, N3 prior-low, X1 intraday momentum) that stops buying
  into a confirmed gap-down. The gates measured as refinements. Needs daily and minute bars.
kind: algorithm
id: RK79
rank: 79
family: Intraday momentum / gap
roles: [entry_gate, signal]
inputs: [ohlcv_intraday, ohlcv_daily]
timeframe: intraday
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, fx, commodity_etfs]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk79_gap, hf_entry_gated]
code: [research.strategies.signal_gates:GapGate, research.strategies.signal_gated_sizing:SignalGatedSizing, research.strategies.entry_gates:BreakdownGate, research.strategies.entry_gates:IntradayMomentumGate]
related: [N3, X1, C-M1, RK110, RK154, RK69]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Opening Gap Continuation

**Ledger ID RK79** · rank 79 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

When the market opens with a large gap and the first minutes confirm it, trade in the gap's direction for
the rest of the session. The best evidence is index-level: the return from the previous close to the end
of the first half hour predicts the last half hour's return in SPY (Gao, Han, Li & Zhou 2018), more
strongly on volatile and news days; US index prices also tend to keep moving in the gap's direction on
gap days, 1928–2018 (Plastun et al. 2020). It needs daily and minute bars, present for TQQQ, QQQ, SPY and
IWM. The day trade is out of scope. The downside half is built three times as buy gates: `rk79_gap`
(`GapGate`, `gap_gate=gap_down`), N3 (`prior_low`) and X1 (intraday momentum). Verdict: reference only;
the gate batch moved CAGR about ±0.5 points, and inside Ultimate X1 and N3 were neutral (L3).

## The rule

### As published (Gao et al. 2018) and as gates here

```
gap = open / prior close - 1; act only if |gap| > threshold
confirmation: first-N-minute return in the gap's direction, opening volume above normal
trade in the gap's direction from the end of the confirmation window; flat at the close
gates (this project): GapGate / N3 block buys after a gap below the prior session's low;
X1 blocks late-session buys when the first 30 minutes closed below the prior close by more than a threshold
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Intraday momentum | first half hour predicts the last | Gao et al. 2018; X1, C-M1 |
| Overnight return | the gap itself as the return | RK154 |
| Opening range breakout | break of the first minutes' range | RK110 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Minute bars | `ohlcv_intraday` | the open, confirmation window (required) | bars before t plus t's open | present (TQQQ QQQ SPY IWM) | — |
| Prior session OHLC | `ohlcv_daily` | the gap and prior low | completed session | present | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`); as published, an intraday `signal`.
* **With the grid:** stops buying into a confirmed gap-down; never sells. It also skips gap-down
  reversals, which are among the grid's best buys.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Gap-down gate | `strategy_id: rk79_gap` or `hf_signal_gated` `gap_gate=gap_down` | allowed | built, unmeasured |
| N3 prior-low gate | `hf_entry_gated`, `entry_gate: prior_low` | allowed | built, measured (batch) |
| X1 intraday-momentum gate | `hf_entry_gated` intraday momentum gate | allowed | built, measured (batch) |
| Gap day trade | — | excluded: short side, flatten at close | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | yes | published (SPY and ten ETFs, Gao et al.; US indices, Plastun et al.) | in scope |
| `leveraged_etfs` | as a gate | measured (gate batch) | in scope |
| `individual_stocks` | differs around earnings | mechanism | in scope |
| `fx`, `commodity_etfs` | reported | published (Caporale & Plastun 2017, summary) | fx out of scope |

## Evidence

### For

* **Gao, Han, Li & Zhou (2018)**, *JFE* 129(2): SPY 1993–2013; first half hour predicts the last;
  stronger on volatile, high-volume, recession and macro-news days; also in ten other ETFs. (Abstract.)
* **Plastun, Sibande, Gupta & Wohar (2020)**, *NAJEF*: Dow, S&P 500, NASDAQ 1928–2018; on gap days prices
  move in the gap's direction; temporary; gaps usually not filled. (Abstract.)

### Against, and what it means here

* Opening-auction slippage and pre-market data quality (the CSV's caveat); small edge against costs.
* Weekend-gap work on 5-minute data reports mixed directions. (Summary.)

### What this repository has measured

* Gate batch: N1–N4, X1, Q10 moved CAGR about ±0.5 points on most funds; inside Ultimate, X1 Calmar 2.16
  and N3 2.08, neutral ([ultimate-algorithm.md](../research/ultimate-algorithm.md) L3, experiment 18).
* `rk79_gap` itself is unmeasured.

## Evaluation

Not screened; an intraday gate has no daily exposure analogue. The engine measurements above are the
result to quote.

## Influence ranking

Unrated (gate family engine-measured as a refinement).

## Failure modes

1. **Gap-down reversals** skipped.
2. **Costs** at the open.

## Related and equivalent algorithms

* [Opening Range Breakout](opening-range-breakout-orb.md) (RK110), [London Session Breakout](london-session-breakout.md)
  (RK69): the opening-range relatives.
* [Overnight Equity Anomaly](overnight-equity-anomaly.md) (RK154): the gap as the return.
* N3, X1, C-M1.

## Open questions

* None; the gate family is measured as neutral inside Ultimate.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Gao, L., Han, Y., Li, S. Z., Zhou, G. (2018). "Market Intraday Momentum." *Journal of Financial
  Economics* 129(2), 394–414. Abstract.
* Plastun, A., Sibande, X., Gupta, R., Wohar, M. E. (2020). "Price gap anomaly in the US stock market:
  the whole story." *North American Journal of Economics and Finance*. Abstract.
* Caporale, G. M., Plastun, A. (2017). Price gaps, *Investment Analysts Journal*. Summary.
* This repository: ledger N3, X1, C-M1; `research/strategies/entry_gates.py`,
  `research/strategies/signal_gates.py`.
