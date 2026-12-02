---
name: model-for-index-portfolio-rebalancing
title: Model for index portfolio rebalancing
description: >-
  Update constituent weights when a benchmark or target allocation changes, managing
  tracking error, turnover and execution costs. The title names no method beyond
  "model", so this page judges the task itself.
kind: concept
rank: 1605
family: Index portfolio rebalancing
roles: [sizer, allocator]
inputs: [ohlcv_daily, macro_releases, multi_asset_closes, fundamentals, stock_universe]
timeframe: daily
asset_classes: [index_etfs, individual_stocks, stock_universe, bond_etfs, commodity_etfs]
project_fit: reference_only
implemented: "no"
strategy_ids: []
code: []
related: [RK210, X3]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Model for index portfolio rebalancing

**Concept page** · shared by **5** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #1,605) ·
researched 2026-10-30

| | |
|---|---|
| Task | Index portfolio rebalancing |
| Method | Unspecified model |
| Fit with this project | ⏳ reference only · background, nothing to build now |
| Useful for volatility-ai | **Reference only.** Cost-aware rebalancing (trade partway toward the target) matters for a multi-ETF sleeve, but the book holds no constituents; background. |
| Implemented in volatility-ai | Nothing. |
| Evidence | Evidence found (for the task; see the page for the method) |
| Related ledger entries | RK210, X3 |

## What this page covers

The CSV rates every member *Low confidence — reconstructed from the
algorithm title; executable rules and source support are not
established.* The member names (for example "Advanced Scholarly Stock
Index Rebalancer MK-60") combine a method word, "Scholarly", a task and
a serial number, and the rows' references are software libraries or
papers the CSV's own review calls unrelated. There is no specific
algorithm behind each name to research, so this page researches what the
members share: the task, done with the method.

## In one paragraph

Update constituent weights when a benchmark or target allocation
changes, managing tracking error, turnover and execution costs. The
title names no method beyond "model", so this page judges the task
itself. The evidence for the task is summarised below.

## The CSV's description

Proposed model for index portfolio rebalancing: Update constituent
weights when a benchmark or target allocation changes while managing
tracking error, turnover, and execution costs. This is a concept-level
interpretation of the title, not a complete trading specification: the
exact model inputs/target, calibration, entry/exit or rebalance rules,
and position sizing are not fully defined here.

## Evidence

* **Petajisto (2011), "The index premium and its hidden cost for index
  funds," *Journal of Empirical Finance* 18(2), 271–288:** index
  reconstitution costs index funds at least 21–28 bp a year on the S&P
  500 and 38–77 bp on the Russell 2000. (Abstract.)
* **Gârleanu & Pedersen (2013), "Dynamic Trading with Predictable
  Returns and Transaction Costs," *Journal of Finance* 68(6),
  2309–2340:** with costs, aim in front of the target and trade only
  partway toward the aim; slower-decaying signals get more weight. Net
  of costs it beat naive rules on commodity futures. (Abstract.)

## Against, and failure modes

* Rebalancing more often adds cost without adding return; the
  reconstitution effect it trades around has been arbitraged (RK210).

## Fit with volatility-ai

Relevant only to rebalancing a multi-ETF sleeve (X2, X3); the engine's
single-symbol book has no constituent weights. Owning index ETFs passes
the reconstitution cost on silently (Petajisto 2011).

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Petajisto, A. (2011). *Journal of Empirical Finance* 18(2), 271–288.
  Abstract.
* Gârleanu, N., Pedersen, L. H. (2013). *Journal of Finance* 68(6),
  2309–2340. doi:10.1111/jofi.12080. Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 1605 | Advanced Scholarly Stock Index Rebalancer MK-60 | Fractional calculus / ETF trend following | 1884 | 306 | No |
| 1616 | Deep Scholarly Stock Index Rebalancer Ver-40 | Fractional calculus / ETF momentum strategy | 2059 | 432 | No |
| 1633 | Advanced Scholarly Stock Index Rebalancer Ver-100 | Fractional calculus / ETF momentum strategy | 2065 | 435 | No |
| 1640 | Deep Scholarly Stock Index Rebalancer Ver-140 | Fractional calculus / ETF momentum strategy | 3837 | 2131 | No |
| 1657 | Advanced Scholarly Stock Index Rebalancer Ver-200 | Fractional calculus / ETF momentum strategy | 3844 | 2134 | No |
