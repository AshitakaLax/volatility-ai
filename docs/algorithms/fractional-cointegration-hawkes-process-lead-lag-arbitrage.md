---
name: fractional-cointegration-hawkes-process-lead-lag-arbitrage
title: Fractional Cointegration Hawkes Process Lead-Lag Arbitrage
description: >-
  Pair fractional cointegration with multivariate Hawkes processes to catch bursty
  lead-lag price transmission at high frequency. Fractional cointegration itself is
  established econometrics; I found no study trading it in this form, and it inherits
  the short leg and the parameter fragility of any spread trade.
kind: algorithm
id: RK137
rank: 137
family: Fractional time series / Point processes / Statistical arbitrage
roles: [relative_value]
inputs: [quotes_l1, trades_tick, multi_asset_closes]
timeframe: tick
asset_classes: [stock_universe]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.point_processes:fit_multivariate_hawkes]
related: [RK141, RK204, RK277]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Fractional Cointegration Hawkes Process Lead-Lag Arbitrage

**Ledger ID RK137** · rank 137 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-30

| | |
|---|---|
| Family | Fractional time series / Point processes / Statistical arbitrage |
| Potential effectiveness rank | 137 (1 = strongest) |
| AI implementability rank | 311 (1 = easiest) |
| Retail advantage rank | 9,361 (1 = strongest) |
| Fit with this project | ⛔ not useful |
| Useful for volatility-ai | **Not useful.** A short-leg spread trade with no tested evidence for the fractional variant. |
| Implemented in volatility-ai | **Research code** `research.catalog.point_processes`: `fit_multivariate_hawkes`. |
| Related ledger entries | RK141, RK204, RK277 |

## In one paragraph

Pair fractional cointegration with multivariate Hawkes processes to
catch bursty lead-lag price transmission at high frequency. Fractional
cointegration itself is established econometrics; I found no study
trading it in this form, and it inherits the short leg and the parameter
fragility of any spread trade.

## Evidence

* **Fractionally cointegrated VAR (Johansen & Nielsen 2012):** an
  established model in which the equilibrium error has long memory; the
  applications found are econometric (term-structure persistence, metals
  price discovery, a commodity high-low range working paper), not tested
  trading strategies (see RK239).
* **Da Fonseca & Zaatour (2017), *Journal of Futures Markets* 37(3):** a
  multi-asset Hawkes model reproduces lead-lag and correlation between
  Eurex contracts at high frequency; a description of the
  microstructure, not a trading result. (Abstract.)
* **No study found** that tests this combination as a trading strategy.

## Against, and failure modes

* Long-memory parameters are estimated with wide error bands on a few
  years of data; a spread that is fractionally rather than fully
  mean-reverting can drift for months.

## Fit with volatility-ai

A relative-value trade between assets: it needs a short leg and a
universe of related instruments, and the engine trades one leveraged ETF
long-only. Out of scope as a strategy.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Johansen, S., Nielsen, M. Ø. (2012). Likelihood inference for a
  fractionally cointegrated vector autoregressive model. *Econometrica*
  80(6), 2667–2732. Standard reference.
* Da Fonseca, J., Zaatour, R. (2017). Correlation and Lead–Lag
  Relationships in a Hawkes Microstructure Model. *Journal of Futures
  Markets* 37(3), 260–285. Abstract.
