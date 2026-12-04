---
name: drawdown-aware-de-risking-governor
title: Drawdown-Aware De-Risking Governor
description: >-
  Cut risk as the book's drawdown from its peak deepens, by steps, continuously, or as
  Grossman-Zhou's cushion above a ratcheting floor. Reach for it as a risk overlay that
  holds a fresh account inside a drawdown budget; built as V11's lot throttle and as Daily
  Harvest's floor. Measured here: it changes size, not shape (return and drawdown fall
  together), and a floor binds only for a fresh account in a crash. Needs only the book's
  own equity.
kind: algorithm
id: RK23
rank: 23
family: Exposure scaling
roles: [risk_overlay, sizer]
inputs: [portfolio_state]
timeframe: daily
asset_classes: [leveraged_etfs, index_etfs, sector_etfs, bond_etfs, commodity_etfs, individual_stocks]
project_fit: in_use
implemented: "yes"
strategy_ids: [hf_local_reference, daily_harvest_dd]
code: [research.strategies.position_sizing:DrawdownLadder, research.catalog.leads:cppi_path, research.catalog.leads:grossman_zhou_multiplier]
related: [V11, RK22, RK14, RK134]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Drawdown-Aware De-Risking Governor

**Ledger ID RK23** · rank 23 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Cut risk as the book's drawdown from its peak deepens, by steps or continuously, and restore it
by pre-set rules. The theory is Grossman & Zhou's (1993): to never lose more than a fixed
fraction of the peak, hold risky assets in proportion to the cushion above the floor. It needs
only the book's own equity. It is in use twice: V11's `dd_throttle_*` shrinks new lots as
drawdown deepens (on TQQQ it cost 10.6 points of CAGR for 12.3 of drawdown, L4), and
`daily_harvest_dd` applies the Grossman-Zhou floor at a 40–70% budget (no buy may take exposure
above a multiple of the cushion). The tiered `DrawdownLadder` with halt and liquidation tiers, CPPI
and the Grossman-Zhou multiplier are research code. Verdict: in use; the caveat is that it acts
after the damage, and on the history more drawdown budget bought drawdown, not return.

## The rule

### As published (Grossman & Zhou 1993) and its repository forms

```
dd_t = 1 - equity_t / max(equity_0..t)
continuous (V11):   new-lot size x f(dd_t), f falling from 1 at dd_start to a floor at dd_full
ladder (DrawdownLadder): tiers e.g. dd > 10%: 0.5x; dd > 20%: halt new lots; dd > 30%: request liquidation
Grossman-Zhou:      risky exposure = m x (W_t - alpha x peak_t)        # cushion above the floor alpha x peak
Daily Harvest:      no buy may take exposure above dd_multiplier x (equity - (1 - dd_budget) x peak)
```

`daily_harvest_dd` can set the multiplier from the session forecast (`dd_tail_k / |5% quantile|`,
clamped); the budget only stops buying and never sells.

### Variants

| Variant | What changes | Source |
|---|---|---|
| CPPI | a fixed floor rather than one ratcheting with the peak | Black & Perold (via `leads.cppi_path`) |
| Proportional throttle | lots shrink linearly with drawdown | V11 |
| Halt tier | no new lots past a depth | `DrawdownLadder` |
| Forecast multiplier | CPPI multiplier from the session's tail quantile | Daily Harvest |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| The book's equity, peak, lots | `portfolio_state` | the drawdown (required) | at the decision bar | present (`engine/core/ledger.py`; `MarketContext.peak_equity`) | — |
| Session forecast quantile | `trained_model` | the forecast multiplier (optional) | morning report | present (forecast service) | — |

## How it influences the outcome

* **Channel:** book-level de-risking from the book's own state (`risk_overlay`), acting through lot
  size (`sizer`) or buy permission.
* **Return / drawdown:** scales both down together (L4); a floor binds only in a deep decline,
  mostly for an account started near a peak.
* **With the grid and the no-loss guard:** throttle and floor never sell; the ladder's liquidation
  tier would be a regime exit, realising losses.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Proportional lot throttle | `dd_throttle_*` on the HF strategies (V11) | allowed | built, measured |
| Drawdown floor | `daily_harvest_dd`, `dd_budget`, `dd_multiplier` | allowed | built, measured; profiles `daily-harvest-{40,50,60,70}-dd-forecast` |
| Halt tier | `DrawdownLadder` wired into the grid | allowed | research code |
| Liquidation tier | the ladder's last tier as a regime exit | allowed only via `lots_to_liquidate` | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs` | yes | measured (V11 on TQQQ and SOXL; Daily Harvest on TQQQ) | in scope |
| `index_etfs` and other in-scope classes | yes | mechanism (applies to any book's equity) | in scope |

## Evidence

### For

* **Grossman & Zhou (1993)**, *Mathematical Finance* 3(3): the optimum under a drawdown constraint
  holds risky assets proportional to the surplus over a floor that ratchets with the peak.
  (Abstract.)

### Against, and what it means here

* **Acts after the damage**; locks in losses and re-enters late (the CSV's caveat).
* **Klass & Nowicki (2005)**: Grossman-Zhou loses its growth optimality in discrete time; with
  costs it is hard to run near the floor. (Abstract.)
* **Path dependence:** very different outcomes in a V and in an L.

### What this repository has measured

* **V11 throttle:** TQQQ −10.6 points of CAGR for −12.3 of drawdown; SOXL −17.5 / −11.5:
  "shrinking lots as drawdown deepens scales return and drawdown together" (L4).
* **Daily Harvest floor** ([daily-harvest.md](../research/daily-harvest.md)): the 60% book makes
  0.142% a session at 23.0% max drawdown on the history and 59.7% from the worst fresh start; more
  budget bought drawdown, not return; the floor binds only for a fresh account in a crash.
* **Daily Ultimate Reserve** includes a drawdown throttle (0.101% a session, 18.5% max DD).

## Evaluation

The isolated screen is a poor fit: the decision depends on the strategy's own equity, which the
standalone harness can only approximate with the asset's drawdown. The engine measurements above
are the ones to quote. If screened, use `exposure` mode with decision = f(asset drawdown) and say
so.

## Influence ranking

Unrated; studies above measured it.

## Failure modes

1. **V-shaped recoveries:** the throttle is smallest at the bottom.
2. **Fresh-account dependence:** the floor's value depends on where the account started.
3. **Liquidation tier** would sell lots at a loss near the lows.

## Related and equivalent algorithms

* [52-Week High Momentum](52-week-high-momentum.md) (RK14): the same quantity on price.
* [Volatility Targeting](volatility-targeting-risk-scaling.md) (RK22): the other exposure lever.
* [Fractional Kelly Position Sizing](fractional-kelly-position-sizing.md) (RK134): growth-optimal
  sizing that Grossman-Zhou constrains.
* V11 (throttle).

## Open questions

* Does the halt tier change a correction's shape where the throttle did not?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Grossman, S. J., Zhou, Z. (1993). "Optimal Investment Strategies for Controlling Drawdowns."
  *Mathematical Finance* 3(3), 241–276. Abstract.
* Klass, M. J., Nowicki, K. (2005). "The Grossman and Zhou Investment Strategy Is Not Always
  Optimal." *Statistics & Probability Letters* 74(3), 245–252. Abstract.
* This repository: ledger V11; `research/strategies/position_sizing.py`;
  `research/strategies/daily_harvest_dd_sizing.py`; `research/catalog/leads.py`;
  [ultimate-algorithm.md](../research/ultimate-algorithm.md) (L4);
  [daily-harvest.md](../research/daily-harvest.md).
