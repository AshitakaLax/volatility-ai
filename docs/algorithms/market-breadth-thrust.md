---
name: market-breadth-thrust
title: Market Breadth Thrust
description: >-
  Zweig's breadth thrust: the 10-day EMA of NYSE advances over advances plus declines rises
  from below 0.40 to above 0.615 within ten sessions, marking broad buying after a selloff.
  Reach for it as a re-entry or lot-boost signal after a bear (`rk212_breadth_thrust`), the job
  Ultimate's bear filter does from price. About 18 signals since 1945 cannot separate skill from
  luck, NYSE breadth is a poor Nasdaq-100 proxy, and the breadth data is not held. Needs a daily
  advances/declines table.
kind: algorithm
id: RK212
rank: 212
family: Breadth / market internals
roles: [sizer, regime_filter, signal]
inputs: [breadth]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk212_breadth_thrust]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:BreadthThrustSizer, research.catalog.technical_ml:zweig_breadth_thrust]
related: [RK14, RK17, RK1]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Market Breadth Thrust

**Ledger ID RK212** · rank 212 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Martin Zweig's breadth thrust: the 10-day exponential average of NYSE advances over advances plus declines
rises from below 0.40 to above 0.615 within ten sessions, marking broad buying after a selloff. It is rare
(about 18 signals since 1945 by one vendor's count), and vendors report the S&P 500 higher a year later after
every past signal, median near 23%; no peer-reviewed test was found. It needs a daily advances/declines
table, not in the repository. It is built as the grid sizer `rk212_breadth_thrust` (`BreadthThrustSizer`:
lots × `boost` for `hold` sessions after a thrust, reading a `path=` CSV), unmeasured. Verdict: reference
only; about 18 events cannot establish anything, and Ultimate's bear filter already does the re-entry job
from price (L12).

## The rule

### As published (Zweig 1986)

```text
b_t = EMA_10( adv_t / (adv_t + dec_t) )                    # NYSE issues
signal when b falls below 0.40 and then exceeds 0.615 within 10 sessions
here: lots x boost for `hold` sessions after a signal
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Nasdaq or S&P 500 breadth | another universe | practitioner |
| Price-based re-entry | 52-week-high distance | RK14 (Ultimate's bear filter) |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily advances and declines | `breadth` | the thrust (required) | after the close; act next session | file only (none held) | a `date,advances,declines` CSV via `signal_params "path=FILE"` (ask the user for a source) |

## How it influences the outcome

* **Channel:** lot size (`sizer`) after a thrust; as published, a re-entry `signal`.
* **With the grid:** bigger lots early in a broad recovery; never sells.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Lot boost after a thrust | `strategy_id: rk212_breadth_thrust`, `signal_params: "path=FILE"` | allowed | built, unmeasured; blocked on data |
| Re-entry permission | Ultimate's bear filter with a breadth condition | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | vendor event counts only | practitioner (S&P 500) | in scope |
| `leveraged_etfs` | mechanism | in scope; NYSE breadth is a poor Nasdaq-100 proxy |

## Evidence

### For

* Vendor event studies (SentimenTrader): 18 signals since 1945; the S&P 500 rose over the next 12 months
  after each of the previous 17, median +22.9%; TradingView posts report about +16% at six months.
  (Summaries; in-sample, no costs.)

### Against, and what it means here

* **No peer-reviewed test.** About 18 events.
* Near-misses (March 2002, February 2008 on the Nasdaq-100) were followed by losses of about 35%.
  (Vendor analysis.)
* Thresholds and universe vary by source (the CSV's caveat).

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; blocked on `breadth` (not asked in this pass), and the event count would leave any screen
underpowered.

## Influence ranking

Unrated.

## Failure modes

1. **Too few events** to know anything.
2. **Universe mismatch** with the Nasdaq-100.

## Related and equivalent algorithms

* [52-Week High Momentum](52-week-high-momentum.md) (RK14): the price-based re-entry already in Ultimate.
* [10-Month MA](10-month-moving-average-risk-filter.md) (RK17), [TSMOM](time-series-momentum-tsmom.md)
  (RK1): slow re-entry rules.

## Open questions

* None worth the data work.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Zweig, M. (1986). *Winning on Wall Street*. Not opened.
* SentimenTrader blog posts on the Zweig Breadth Thrust; TradingView posts. Practitioner analyses.
