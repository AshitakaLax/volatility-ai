---
name: small-cap-size-premium
title: Small-Cap Size Premium
description: >-
  Tilt toward smaller companies; the raw premium weakened after its discovery, but controlling
  for low-quality "junk" revives a stable one not confined to micro-caps (Asness et al.
  2018). Reach for it as a quality-screened small-cap allocator or a small-cap ETF in a
  separate book that diversifies large-cap beta. Capacity and costs bite, small caps fall
  hard in recessions, and the stock form needs fundamentals and a universe.
kind: algorithm
id: RK58
rank: 58
family: Equity factor / size
roles: [allocator]
inputs: [stock_universe, fundamentals, multi_asset_closes]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks, index_etfs]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:small_cap_quality]
code: [research.strategies.allocator_library:small_cap_quality, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:size_with_quality]
related: [RK11, RK9, RK117]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Small-Cap Size Premium

**Ledger ID RK58** · rank 58 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Tilt toward smaller companies. Banz (1981) found small US stocks earned more than large ones beyond
what beta explained; the premium then weakened for decades. Asness et al. (2018) revived it by
controlling for "junk": once quality is held constant, a size premium reappears, stable across
seasons and markets and not confined to micro-caps. The stock form needs market caps, quality
fundamentals and a universe, none in the repository; it is built as the long-only `small_cap_quality`
allocator (backtest only), unmeasured. A small-cap ETF (IWM, in the core spread) is the in-scope
vehicle; RSP's equal weighting is only a mild size tilt. Verdict: candidate, as a separate holding;
the caveat is recession and credit sensitivity.

## The rule

### As published (Banz 1981; Asness et al. 2018)

```
market cap ranks (NYSE breakpoints); long the smallest 30% (SMB: minus the largest 30%), within value groups
quality-controlled version: size premium measured after neutralising QMJ (RK11) exposure
retail form: a small-cap index fund, preferably with profitability screens
```

Here: `allocator_library.small_cap_quality` holds small names that pass a quality screen
(`factors.size_with_quality`).

### Variants

| Variant | What changes | Source |
|---|---|---|
| Raw SMB | no quality control | Fama & French 1993 |
| Equal weight | a mild size tilt within an index | RK117 (RSP) |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Stock universe | `stock_universe` | the cross-section (required) | members as of each date | missing | ask the user (roadmap §5) |
| Market cap, quality inputs | `fundamentals` | size and the junk control | filing date | file only | `--data fundamentals=FILE` (ask the user) |
| Small-cap ETF closes | `multi_asset_closes` | the ETF form | after the close | present (IWM) | — |

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`).
* **Return / drawdown:** small caps carry deeper recession drawdowns; diversifies large-cap tech beta
  only partly.
* **With the grid:** none; a separate book.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Quality-screened small-cap basket | `python -m tools.portfolio_book --allocator small_cap_quality --data fundamentals=FILE` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |
| Small-cap ETF holding | IWM in a rotation or HRP book | allowed | runnable, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe`, `individual_stocks` | yes with a junk control | published (Asness et al. 2018) | in scope; data missing |
| `index_etfs` | as a small-cap fund | mechanism | in scope (IWM) |

## Evidence

### For

* **Banz (1981)**: small stocks earn more than beta explains. (As described by Asness et al.)
* **Asness, Frazzini, Israel, Moskowitz & Pedersen (2018)**, *JFE* 129(3): controlling for quality
  "dismantles" the size premium's weaknesses; the premium is stable, robust and not concentrated in
  micro-caps. (Abstract.)

### Against, and what it means here

* Capacity, costs and long stretches without a premium; the raw premium has been weak since the
  1980s.
* Recession and credit-stress sensitivity.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; the stock form is blocked on data. IWM is in the core spread of every screen as a
small-cap reference.

## Influence ranking

Unrated.

## Failure modes

1. **Recessions** hit small caps hardest.
2. **Costs** in small, illiquid names.

## Related and equivalent algorithms

* [Quality Minus Junk](quality-minus-junk-qmj.md) (RK11): the control that revives it.
* [Fama–French Five-Factor](fama-french-five-factor-model-portfolio.md) (RK9): SMB.
* [Equal-Weight Rebalancing](equal-weight-rebalancing.md) (RK117): a mild size tilt.

## Open questions

* None until a universe exists.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Banz, R. W. (1981). "The Relationship between Return and Market Value of Common Stocks." *Journal
  of Financial Economics* 9(1), 3–18. As described by Asness et al.
* Asness, C., Frazzini, A., Israel, R., Moskowitz, T., Pedersen, L. H. (2018). "Size Matters, if You
  Control Your Junk." *Journal of Financial Economics* 129(3), 479–509.
  <https://doi.org/10.1016/j.jfineco.2018.05.006>. Abstract.
