---
name: liquidity-factor
title: Liquidity Factor
description: >-
  Two ideas share the name: illiquid stocks earn a premium for being costly to trade (Amihud),
  and stocks that fall when market liquidity dries up earn a premium for that exposure
  (Pástor & Stambaugh). Harvesting either is a capacity strategy out of character here; reach
  for the measures instead (Amihud illiquidity, Kyle's lambda, Roll spread from bars) as
  fill-cost and fast-market warnings for the grid. Needs daily or minute bars with volume.
kind: algorithm
id: RK59
rank: 59
family: Equity factor / liquidity
roles: [forecaster, allocator]
inputs: [ohlcv_daily, ohlcv_intraday, stock_universe]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks, index_etfs, leveraged_etfs]
project_fit: reference_only
implemented: partial
strategy_ids: []
code: [research.strategies.microstructure:amihud_illiquidity, research.strategies.microstructure:kyle_lambda]
related: [C-MS5, RK244, RK247]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Liquidity Factor

**Ledger ID RK59** · rank 59 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Two ideas share the name. The *level* version: illiquid stocks earn a premium for being costly to
trade (Amihud 2002). The *risk* version: stocks whose returns fall when market-wide liquidity dries up
earn a premium (Pástor & Stambaugh 2003: 7.5% a year high-minus-low, 1966–1999). Harvesting either
needs a stock universe and is a capacity strategy, out of character for a minute-bar grid on large
ETFs. The measures are already here as research code (C-MS5: Amihud illiquidity, Kyle's lambda, Roll
spread from bars) and need only bars with volume, which are present. Verdict: reference only as a
premium; the measures are useful as data (a rising Amihud reading on QQQ is a fill-cost warning),
unmeasured.

## The rule

### As published

```
Amihud illiquidity_i = mean over days of |return_d| / dollar volume_d       # monthly or annual
level strategy: long the most illiquid group, short the most liquid (capacity-limited)
risk strategy (Pástor-Stambaugh): beta of returns on innovations in aggregate liquidity; long high, short low
```

Here: `microstructure.amihud_illiquidity`, `kyle_lambda`, `roll_spread`.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Liquidity as a tradability screen | exclude illiquid names | the CSV's third use |
| Bar-based spread proxies | Roll, Corwin-Schultz | C-MS5 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily bars with volume | `ohlcv_daily` | Amihud (required) | completed sessions | present | — |
| Minute bars | `ohlcv_intraday` | intraday Kyle lambda / spread proxies | completed bars | present for TQQQ QQQ SPY IWM | — |
| Stock universe | `stock_universe` | the premium strategies | members as of each date | missing | ask the user |

## How it influences the outcome

* **As a premium (`allocator`):** a tilt to illiquid names; out of character here.
* **As data (`forecaster`):** a cost and fill-quality forecast that could size or gate the grid in
  fast markets; unmeasured.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Fill-cost warning on the grid | Amihud on QQQ vs N8 booking problems and turbulent NATR sessions | allowed | research code; not wired |
| Illiquidity premium basket | — | allowed but capacity-limited; needs a universe | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | yes (premium) | published (Amihud 2002; Pástor & Stambaugh 2003) | in scope; data missing |
| `index_etfs`, `leveraged_etfs` | as measures | mechanism | in scope |

## Evidence

### For

* **Amihud (2002)**, *JFM* 5(1): illiquidity is priced cross-sectionally; expected market illiquidity
  raises expected excess returns over time. (Abstract.)
* **Pástor & Stambaugh (2003)**, *JPE* 111(3): liquidity sensitivity is priced; 7.5% a year
  high-minus-low after market, size, value and momentum, 1966–1999. (Abstract.)

### Against, and what it means here

* Costs largely eat the illiquidity premium (the CSV's caveat: "not free alpha").
* Liquidity-risk premia pay off badly in liquidity crises.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; the premium needs a universe, and the measure's use is a fill-model question for the
engine, not a timing screen.

## Influence ranking

Unrated.

## Failure modes

1. **Costs** consume the premium.
2. **Liquidity crises** hit the risk premium.

## Related and equivalent algorithms

* [Liquidity-Aware Adaptive Execution](liquidity-aware-adaptive-execution.md) (RK244) and
  [VPIN Flow-Toxicity Filter](vpin-flow-toxicity-filter.md) (RK247): execution-side uses of liquidity.
* C-MS5 (bar-only microstructure proxies).

## Open questions

* Do high-Amihud days on QQQ line up with the grid's bad fills and turbulent sessions?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Amihud, Y. (2002). "Illiquidity and Stock Returns: Cross-Section and Time-Series Effects." *Journal
  of Financial Markets* 5(1), 31–56. Abstract.
* Pástor, Ľ., Stambaugh, R. F. (2003). "Liquidity Risk and Expected Stock Returns." *Journal of
  Political Economy* 111(3), 642–685. Abstract.
* This repository: `research/strategies/microstructure.py` (C-MS5).
