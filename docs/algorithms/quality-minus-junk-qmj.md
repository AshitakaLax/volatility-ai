---
name: quality-minus-junk-qmj
title: Quality Minus Junk (QMJ)
description: >-
  Score stocks on profitability, growth, safety and payout; long the high-quality names,
  short the junk (Asness, Frazzini & Pedersen). Out of scope as published (long/short); reach
  for a long-only quality basket as a separate stock book, or AQR's published daily QMJ
  returns as a risk-appetite input to a regime. Lags junk-led rebounds; definitions vary by
  vintage; needs point-in-time fundamentals and a stock universe.
kind: algorithm
id: RK11
rank: 11
family: Equity factor / quality
roles: [allocator, forecaster]
inputs: [stock_universe, fundamentals, multi_asset_closes]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks]
project_fit: candidate
implemented: research
strategy_ids: []
code: [research.catalog.factors:quality_score]
related: [RK12, RK13, RK58, RK9]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Quality Minus Junk (QMJ)

**Ledger ID RK11** · rank 11 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Score every stock on profitability, growth, safety and payout; go long the high-quality
names and short the low-quality ("junk"). Asness, Frazzini & Pedersen find high-quality
stocks trade at only modestly higher prices yet earn high risk-adjusted returns, in the US
and 24 countries. It needs a stock universe and point-in-time fundamentals, neither held
here; the score exists as research code (`quality_score`), tested on synthetic data. AQR
publishes the factor's daily returns, so a data-only use is possible: QMJ's trailing return
as a risk-appetite input (junk rallying = risk-on). Verdict: candidate, long-only or as data;
the caveat is that quality lags in junk-led rebounds and manias, which is when this
project's leveraged book does best, so it is a complement, not a hedge.

## The rule

### As published (Asness, Frazzini & Pedersen 2019)

```
quality_z = mean of z-scores for:
    profitability (gross profits/assets, ROE, ROA, cash flow, margins, low accruals)
    growth        (5-year changes in the profitability measures)
    safety        (low beta, low leverage, low bankruptcy risk, low earnings volatility)
    payout        (net equity and debt issuance, dividends)
long top 30%, short bottom 30%, within size groups; rebalance monthly
```

The component list and the size-group construction are as recalled at first research; a
search confirmed profitability, growth and safety, and payout only through a secondary
source.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Profitability only | one leg of quality | Novy-Marx 2013 (RK13); RMW (RK12) |
| Size controlled for junk | quality as the control that revives the size premium | Asness et al. 2018 (RK58) |
| Quality ETF | a long-only fund product | practitioner |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Stock universe | `stock_universe` | the cross-section (required) | members as of each date | missing | ask the user (roadmap §5) |
| Fundamentals | `fundamentals` | every component (required) | publication date | file only | ask the user |
| Daily closes | `multi_asset_closes` | beta, returns | after the close | present for ETFs only | — |
| AQR daily QMJ returns | `factor_returns` | the data-only regime use (optional) | known at the day's end | missing | AQR datasets (ask the user) |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) for a stock book; as data, a `forecaster` of
  risk appetite feeding a regime.
* **Return / drawdown:** a long-only quality tilt holds up better in bear markets and lags in
  speculative rallies.
* **With the grid:** none as a book. As a regime input, a falling QMJ (junk rallying) would mark
  risk-on; this is untested.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only quality basket | a quality allocator on `quality_score` for the portfolio book | allowed; backtest only | not built (score is research code) |
| QMJ returns as a regime input | load AQR daily QMJ; causal trailing-return regime beside NATR | allowed | not built; needs `factor_returns` |
| Long/short QMJ | — | excluded: short leg | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe` | yes | published (US and 24 countries) | in scope; data missing |
| `individual_stocks` | as members | published | in scope |

## Evidence

### For

* **Asness, Frazzini & Pedersen (2019)**, *Review of Accounting Studies* 24(1): quality stocks
  have higher prices, but only modestly; QMJ earns significant risk-adjusted returns in the US
  and 24 countries; the price of quality was low in the internet bubble, and a low price of
  quality predicts higher QMJ returns. (Abstract and working-paper abstract.)
* **Asness et al. (2018)**: controlling for junk revives a stable size premium. (Abstract.)

### Against, and what it means here

* Long/short and multi-signal; definitions differ by region and vintage, so "QMJ" is a family.
* Quality lags junk-led rebounds and manias. *For this project:* those are the TQQQ grid's best
  periods, so a quality book diversifies it rather than hedging it.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet. Blocked on `stock_universe` and `fundamentals` for the book, or on
`factor_returns` for the data-only regime use. The user has not been asked.

## Influence ranking

Unrated.

## Failure modes

1. **Junk rallies** (1999–2000, 2020–21): quality lags.
2. **Definition drift:** results depend on which components and vintage are used.
3. **Look-ahead in fundamentals** if restated values are used.

## Related and equivalent algorithms

* [Quality / Profitability Factor](quality-profitability-factor.md) (RK12) and
  [Gross Profitability Factor](gross-profitability-factor.md) (RK13): single-leg variants.
* [Small-Cap Size Premium](small-cap-size-premium.md) (RK58): size with a junk control.
* [Fama–French Five-Factor](fama-french-five-factor-model-portfolio.md) (RK9): RMW overlaps the
  profitability leg.

## Open questions

* Does a causal QMJ-trailing-return regime separate good and bad months for the TQQQ grid,
  beside NATR?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Asness, C., Frazzini, A., Pedersen, L. H. (2019). "Quality Minus Junk." *Review of
  Accounting Studies* 24(1), 34–112. <https://doi.org/10.1007/s11142-018-9470-2>. Abstract.
* Asness, C., Frazzini, A., Israel, R., Moskowitz, T., Pedersen, L. H. (2018). "Size
  Matters, if You Control Your Junk." *Journal of Financial Economics* 129(3), 479–509.
  Abstract.
* AQR datasets, "Quality Minus Junk: Factors, Daily" (the CSV's reference):
  <https://www.aqr.com/Insights/Datasets/Quality-Minus-Junk-Factors-Daily>.
