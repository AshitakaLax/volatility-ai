---
name: dividend-yield-dividend-growth
title: Dividend Yield / Dividend Growth
description: >-
  Select stocks by dividend yield, dividend growth or payout sustainability, usually behind
  quality screens. The most popular retail factor and one of the weakest on the evidence:
  payout yield (with buybacks) predicts better, and investors bid dividend payers up when
  rates are low. Here it matters mainly as an instrument (SPYD, a high-dividend index ETF the
  grid and ML sizers trade); the selection allocator needs a dividend table.
kind: algorithm
id: RK52
rank: 52
family: Equity factor / income
roles: [allocator]
inputs: [dividends, multi_asset_closes, stock_universe]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks, index_etfs]
project_fit: reference_only
implemented: "yes"
strategy_ids: [book:dividend_yield, ml_regime_spyd, ml_reachability_spyd]
code: [research.strategies.allocators:dividend_yield, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.ml.regime_scaled_sizing:MLRegimeScaledSizing, research.ml.reachability_sizing:MLReachabilitySizing]
related: [RK27, RK35, RK18]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Dividend Yield / Dividend Growth

**Ledger ID RK52** · rank 52 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Select stocks by dividend yield, dividend growth or payout sustainability, usually with quality
screens. It is the most popular retail factor and one of the weakest on the evidence: counting
buybacks (payout yield, RK27) predicts returns much better than dividends alone (Boudoukh et al.
2007), and Hartzmark & Solomon (2019) show investors treat dividends as free income, bidding payers
up when rates are low or markets have fallen. It needs a dividend history; the allocator
`dividend_yield` reads one from `--dividends FILE` (backtest only), unmeasured. In this repository the
idea matters mainly as an instrument: SPYD, a high-dividend index ETF, is traded by the grid and by
`ml_regime_spyd` / `ml_reachability_spyd`. Verdict: reference only; high yield often signals distress.

## The rule

### As practised

```
yield screen:  highest trailing 12-month dividend yield (e.g. top 80 of the S&P 500: SPYD's index)
growth screen: N consecutive years of dividend increases (aristocrat-style)
sustainability: payout ratio and free-cash-flow cover below thresholds; exclude yield spikes from price falls
```

Here: `allocators.dividend_yield` holds the highest trailing-yield members of the universe from a
`ticker, ex_date, amount` table.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Payout / shareholder yield | adds buybacks, nets issuance | RK27 |
| Dividend growth | consecutive increases | practitioner |
| High-dividend ETF | SPYD, as the instrument | this repository |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Dividend history | `dividends` | yield (required) | ex-date | file only (warehouse has dividends for its funds, not a universe) | `--dividends FILE` (ask the user) |
| Daily closes | `multi_asset_closes` | yield denominator, returns | after the close | present for ETFs | — |
| Stock universe | `stock_universe` | the stock form | members as of each date | missing | ask the user |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`) in a stock book; or simply the choice of instrument
  (SPYD) for the grid.
* **Return / drawdown:** a defensive, rate-sensitive tilt; concentrated in utilities, energy, REITs,
  financials.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Dividend-yield allocator | `python -m tools.portfolio_book --allocator dividend_yield --dividends FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |
| SPYD as a grid instrument | the SPYD sweeps (`config/sweep_spyd_hf_intrabar_broad.yaml`) | allowed | built |
| ML sizers on SPYD | `ml_regime_spyd`, `ml_reachability_spyd` | allowed | built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | weakly | published (Boudoukh et al. 2007; Hartzmark & Solomon 2019) | in scope; data missing |
| `index_etfs` | as an instrument | this repository (SPYD) | in scope |

## Evidence

### For

* Dividends are the most widely used retail income screen (practitioner).

### Against, and what it means here

* **Boudoukh et al. (2007)**: dividend yield's predictive power faded; payout yields predict where
  dividends do not. (Abstract.)
* **Hartzmark & Solomon (2019)**, *Journal of Finance* 74(5): investors treat dividends as separate
  from price changes; demand rises when rates are low or markets have fallen, followed by lower
  returns for payers. (Abstract and CFA Digest summary.)
* High yield signals distress (the CSV's caveat); sector and rate concentration; taxes.

### What this repository has measured

Nothing on the selection rule. SPYD's grid sweeps exist; their comparison with RSP and COWZ under the
same causal fill has not been written up.

## Evaluation

Not evaluated; the selection rule is blocked on `dividends`, and the instrument question (does the
dividend screen change what the grid harvests?) is a reading of existing SPYD sweeps.

## Influence ranking

Unrated.

## Failure modes

1. **Yield traps** before cuts.
2. **Rate shocks** hitting bond-like payers (2022).

## Related and equivalent algorithms

* [Shareholder Yield Factor](shareholder-yield-factor.md) (RK27): the better-supported measure.
* [Net Stock Issuance](net-stock-issuance-anomaly.md) (RK35).
* [Low-Volatility Equity](low-volatility-equity.md) (RK18): an overlapping defensive tilt.

## Open questions

* Does SPYD's grid harvest differ from RSP's under causal fills?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Hartzmark, S. M., Solomon, D. H. (2019). "The Dividend Disconnect." *Journal of Finance* 74(5),
  2153–2199. Abstract and summary.
* Boudoukh, J., Michaely, R., Richardson, M., Roberts, M. R. (2007). *Journal of Finance* 62(2),
  877–915. Abstract.
* This repository: `research/strategies/strategy_registry.py` (`ml_regime_spyd`,
  `ml_reachability_spyd`), `config/sweep_spyd_hf_intrabar_broad.yaml`.
