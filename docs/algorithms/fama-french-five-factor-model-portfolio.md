---
name: fama-french-five-factor-model-portfolio
title: Fama–French Five-Factor Model Portfolio
description: >-
  Explains stock returns with market, size, value, profitability (RMW) and investment (CMA)
  factors; as a portfolio it holds long/short factor spreads. Out of scope as a trade here,
  but reach for it as an attribution tool: regress a book's daily returns on the published
  factors to separate alpha from leveraged market beta. Needs published factor returns
  (Ken French library), which the repository does not hold yet.
kind: algorithm
id: RK9
rank: 9
family: Factor / systematic equity
roles: [forecaster, allocator]
inputs: [factor_returns, ohlcv_daily]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks]
project_fit: reference_only
implemented: research
strategy_ids: []
code: [research.catalog.factors:two_by_three_factor, research.catalog.factors:factor_regression]
related: [RK13, RK15, RK48, RK58, RK12, RK51]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Fama–French Five-Factor Model Portfolio

**Ledger ID RK9** · rank 9 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

The five-factor model explains stock returns with market, size (SMB), value (HML),
profitability (RMW) and investment (CMA). As a "portfolio" it means holding those factors,
usually as long/short spreads, which needs shorts, a stock universe and fundamentals: out of
scope. Its useful role here is as a **measuring stick**: regress a book's daily returns on
the published factor returns and see how much of its CAGR is alpha and how much is
leveraged market (and growth) beta. That needs the Ken French daily factors, not in the
repository (new input key `factor_returns`). The factor construction and an OLS regression
exist as research code. Verdict: reference only as a strategy; worth one attribution run of
the champion, Ultimate and buy-and-hold TQQQ if the user supplies the factor file.

## The rule

### As published (Fama & French 2015)

```
R_i - R_f = a_i + b_i (R_M - R_f) + s_i SMB + h_i HML + r_i RMW + c_i CMA + e_i
```

Factors are 2×3 sorts on size and on each characteristic (book-to-market, operating
profitability, asset growth), long the top third and short the bottom third within each size
half (`research/catalog/factors.py:two_by_three_factor`); `factor_regression` fits the
equation by OLS.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Three-factor model | market, SMB, HML | Fama & French 1993 |
| Carhart four-factor | adds momentum (UMD) | Carhart 1997 |
| q-factor model | market, size, investment, ROE | Hou, Xue & Zhang 2015 |
| Six-factor | five factors plus momentum | Fama & French 2018 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Published factor returns | `factor_returns` | attribution (required) | known at the period's end; the library is revised | missing | Ken French data library download (ask the user) |
| A book's daily returns | `ohlcv_daily` (via a backtest's equity curve) | the left-hand side | daily | present (any backtest output) | `cli.py backtest` |
| Stock universe and fundamentals | `stock_universe`, `fundamentals` | building the factors yourself | publication dates | missing / file only | ask the user |

New input key added in this revision: `factor_returns` in `schema.yaml`. The user has not
been asked yet.

## How it influences the outcome

* **As attribution (`forecaster`):** none on the book; it changes how results are read. If the
  champion's alpha is indistinguishable from zero with a market beta near 3, every comparison
  in the ledger becomes a leverage-timing question.
* **As a portfolio (`allocator`):** long/short factor exposure, out of scope.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Attribution of a book's returns | `factor_regression` on daily factors vs a backtest's daily returns, Newey-West errors | n/a (measurement) | research code; needs `factor_returns` |
| Long-only tilts (value, profitability, investment) | RK48, RK12, RK15 allocators | allowed; backtest only | built (see those pages) |
| Long/short factor portfolio | — | excluded: short leg, leverage | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe` | yes | published (Fama & French 2015, US; international replications) | in scope; data missing |
| `individual_stocks` | as members and as regression targets | published | in scope |

As a regression tool it applies to any book's returns, including the TQQQ grid.

## Evidence

### For

* **Fama & French (2015)**: with RMW and CMA, HML is redundant for describing average
  returns in their US sample; the model's main failure is small stocks that invest heavily
  despite low profitability. (Abstract.)
* **Hou, Xue & Zhang (2015)**: the q-factor model does at least as well on ~80 anomalies; about
  half the anomalies are insignificant in the broad cross-section. (Abstract.)

### Against, and what it means here

* **Cooper, Gulen & Ion (2024)**: both models' investment factor is asset growth, and their
  pricing power depends on that construction. (Abstract.)
* HML's redundancy does not carry to every market (Indonesia and Singapore studies find it
  not redundant; a Chinese study the reverse). (Summaries.)
* *For this project:* the strategy form is out of scope; the attribution form is unaffected
  by these critiques at the market-beta level, which is what matters for a 3× fund.

### What this repository has measured

Nothing.

## Evaluation

Not applicable as an isolated screen: this is a measurement tool, not a timing rule. The
useful run is an attribution, blocked on `factor_returns`.

## Influence ranking

Unrated.

## Failure modes

1. **Wrong frequency alignment:** daily factors against a book that trades intraday need the
   same session close.
2. **Beta drift:** a grid's beta changes with its inventory; a rolling regression is needed to
   see it.

## Related and equivalent algorithms

* [Book-to-Market Value](book-to-market-value.md) (RK48),
  [Quality / Profitability](quality-profitability-factor.md) (RK12),
  [Conservative Investment](conservative-investment-factor.md) (RK15),
  [Small-Cap Size Premium](small-cap-size-premium.md) (RK58),
  [Gross Profitability](gross-profitability-factor.md) (RK13),
  [Asset Growth](asset-growth-anomaly.md) (RK51): the factors' long legs as allocators.

## Open questions

* How much of the champion's and Ultimate's return is alpha after the market, and after a
  Nasdaq-100 growth tilt?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Fama, E. F., French, K. R. (2015). "A Five-Factor Asset Pricing Model." *Journal of
  Financial Economics* 116(1), 1–22. Abstract.
* Hou, K., Xue, C., Zhang, L. (2015). "Digesting Anomalies: An Investment Approach." *Review
  of Financial Studies* 28(3), 650–705. Abstract.
* Cooper, M., Gulen, H., Ion, M. (2024). "The Use of Asset Growth in Empirical Asset Pricing
  Models." *Journal of Financial Economics*. Abstract.
* Kenneth R. French data library (the CSV's reference).
