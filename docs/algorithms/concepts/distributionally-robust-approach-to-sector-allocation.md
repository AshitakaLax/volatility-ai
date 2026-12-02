---
name: distributionally-robust-approach-to-sector-allocation
title: Distributionally robust approach to sector allocation
description: >-
  Compare sector-level return, trend or risk signals and periodically re-weight among
  sector funds, controlling concentration and turnover. The distributionally robust
  version optimises against the worst distribution in a ball around the empirical one.
kind: concept
rank: 8439
family: Sector allocation
roles: [allocator]
inputs: [multi_asset_closes, ohlcv_daily, quotes_l1, trades_tick, ohlcv_intraday, stock_universe]
timeframe: daily
asset_classes: [sector_etfs, index_etfs, individual_stocks, bond_etfs, commodity_etfs, stock_universe]
project_fit: reference_only
implemented: partial
strategy_ids: []
code: []
related: [X3, RK19, RK3, RK7, A5]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Distributionally robust approach to sector allocation

**Concept page** · shared by **2** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #8,439) ·
researched 2026-10-30

| | |
|---|---|
| Task | Sector allocation |
| Method | Distributionally robust optimisation |
| Fit with this project | ⏳ reference only · background, nothing to build now |
| Useful for volatility-ai | **Reference only.** Distributionally robust optimisation could weight a sector sleeve, but no study shows it beating plain sector momentum; background until X3 is measured. |
| Implemented in volatility-ai | `tools/rotation.py --mode relative_strength` (X3) rotates across a small ETF universe, including sector momentum (RK19), with an HRP mode (A5). |
| Evidence | Unable to find more details (no study of this method on this task) |
| Related ledger entries | X3, RK19, RK3, RK7, A5 |

## What this page covers

The CSV rates every member *Low confidence — reconstructed from the
algorithm title; executable rules and source support are not
established.* The member names (for example "Distributionally Robust
Scholarly Sector ETF Allocator Ver-72") combine a method word,
"Scholarly", a task and a serial number, and the rows' references are
software libraries or papers the CSV's own review calls unrelated. There
is no specific algorithm behind each name to research, so this page
researches what the members share: the task, done with the method.

## In one paragraph

Compare sector-level return, trend or risk signals and periodically
re-weight among sector funds, controlling concentration and turnover.
The distributionally robust version optimises against the worst
distribution in a ball around the empirical one. I found no study of
this method on this task.

## The CSV's description

Proposed distributionally robust approach to sector allocation: Compare
sector-level return, trend, or risk signals and periodically adjust
weights among sector funds; concentration and turnover need to be
controlled. This is a concept-level interpretation of the title, not a
complete trading specification: the exact model inputs/target,
calibration, entry/exit or rebalance rules, and position sizing are not
fully defined here.

## Evidence

* **Moskowitz & Grinblatt (1999), "Do Industries Explain Momentum?"
  *Journal of Finance* 54(4), 1249–1290:** industry momentum is highly
  profitable after controls and accounts for much of stock momentum.
  (Abstract.)

## Against, and failure modes

* Sector rotation adds turnover and taxes; the long-only half keeps only
  part of the long-short industry-momentum premium.
* The ball's radius sets the answer; too wide a ball returns cash or
  1/N.

## Fit with volatility-ai

Built as X3 (relative-strength rotation across a small ETF universe) and
RK19 (sector momentum), neither yet measured. A sector sleeve would sit
beside the grid, not inside it.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Moskowitz, T. J., Grinblatt, M. (1999). *Journal of Finance* 54(4),
  1249–1290. Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 8439 | Distributionally Robust Scholarly Sector ETF Allocator Ver-72 | Persistence landscapes / Topological data analysis / Equity index | 2062 | 2866 | No |
| 8468 | Distributionally Robust Scholarly Sector ETF Allocator Ver-172 | Persistence landscapes / Topological data analysis / Equity index | 9893 | 12505 | No |
