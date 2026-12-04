---
name: hidden-markov-model-regime-switching
title: Hidden Markov Model Regime Switching
description: >-
  Infer hidden market states (calm, volatile) from returns or volatility with a hidden Markov
  model, filtered causally, and switch exposure by state. Reach for it as a challenger to the
  NATR volatility regime that gates the grid: as a buy gate (`rk102_hmm`) or as the regime exit
  trigger. Regime switching has out-of-sample support for allocation; with two states it
  largely rediscovers a volatility threshold, and filtered states lag turns. Needs daily bars.
kind: algorithm
id: RK102
rank: 102
family: Regime / statistical
roles: [regime_filter, entry_gate, forecaster]
inputs: [ohlcv_daily, realized_volatility]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, bond_etfs, commodity_etfs, fx]
project_fit: worth_testing
implemented: "yes"
strategy_ids: [rk102_hmm]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:HmmRegimeGate, research.strategies.regime_models:GaussianHMM, research.strategies.regime_models:GaussianMixture]
related: [C-R3, RK106, RK104, N5, V17, V14]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Hidden Markov Model Regime Switching

**Ledger ID RK102** · rank 102 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Infer hidden market states (calm, trending, volatile) from returns or volatility with a hidden Markov
model and switch exposure by state. Regime switching has some of the best out-of-sample support among
regime methods: Kritzman, Page & Turkington (2012) forecast regimes out of sample and beat static
allocations. It needs daily bars. A causal Gaussian HMM is built (`regime_models.GaussianHMM`, C-R3) and
selectable as the grid buy gate `rk102_hmm` (`HmmRegimeGate`), unmeasured. It competes directly with the
NATR volatility regime that already gates the grid (V17/N5). It is listed as an open lead in
`docs/research/README.md`. Verdict: worth testing; the caveat is that a two-state HMM on returns largely
rediscovers a volatility threshold, and its filtered probability lags turning points.

## The rule

### As published (Hamilton 1989 lineage; Kritzman, Page & Turkington 2012)

```
fit a K-state Gaussian HMM on daily returns (or log volatility) over a trailing window
filtered probability P(high-volatility state | data through t)
risk-off (or buys paused) while P > threshold; act next session
refit periodically on past data only; keep state labels consistent (sort by variance)
```

Here: `HmmRegimeGate` refits on completed sessions and blocks new grid lots while the filtered
high-volatility state dominates. The catalog's Markov-state trend (`concepts.hmm_trend`) was left out of
`catalog_exposure` because it refits every session (~3 s a session).

### Variants

| Variant | What changes | Source |
|---|---|---|
| Hierarchical HMM | nested regimes | RK106 |
| Gaussian mixture | no transition dynamics | `regime_models.GaussianMixture` |
| Markov-switching macro | turbulence, inflation, growth states | Kritzman et al. 2012 |
| qlib regime model | learned regime sizer | V14 (`ml_regime_*`) |
| Changepoint detection | run-length posterior | RK104 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily bars | `ohlcv_daily` | returns (required) | completed sessions | present | — |
| Realized volatility | `realized_volatility` | a volatility observation series (optional) | trailing window | present | — |
| The market's bars | `benchmark_closes` | the state from QQQ (optional, L15) | as above | present | — |

## How it influences the outcome

* **Channel:** whole-book exposure (`regime_filter`) or buy permission (`entry_gate`); the filtered
  probability is a `forecaster` other components can consume.
* **Return / drawdown:** like NATR, it should cut lot accumulation in turbulent spells; it may exit later
  (filtering lag) or earlier (if the model reacts to a variance jump).
* **With the grid:** as a gate it never sells; as Ultimate's regime it would trigger the regime exit.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid buy gate | `strategy_id: rk102_hmm` | allowed | built, unmeasured |
| Buy policy in composition | `composed`, `buy: rk102_hmm` | allowed | built, unmeasured |
| Regime exit in place of NATR | an `hmm` regime in `trend_regimes` / Ultimate | allowed | not built |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `bond_etfs`, `commodity_etfs` | yes for allocation | published (Kritzman et al. 2012) | in scope |
| `leveraged_etfs` | mechanism (volatility clustering) | in scope; regime from QQQ (L15) |
| `fx` | yes | published (Markov-switching literature) | out of scope |

## Evidence

### For

* **Kritzman, Page & Turkington (2012)**, *FAJ* 68(3): Markov-switching models of turbulence, inflation
  and growth find persistent normal and event regimes; out-of-sample regime forecasts used to tilt a
  stock/bond/cash mix beat static allocation. (Abstract.)

### Against, and what it means here

* States are relabelled when refit; filtered probabilities lag turns; two states rediscover a
  volatility threshold.

### What this repository has measured

Nothing on the HMM. NATR regimes gating the TQQQ grid reached Calmar 1.30–1.40 (L1): the bar to clear.

## Evaluation

Not evaluated yet; data present. Pre-register `exposure` mode, decision = 1 while P(high-vol) < 0.5, two
states on daily returns, 504-session fit refitted every 21 sessions, on the core spread with TQQQ's state
from QQQ; compare against the NATR flag on the same assets. A study, if earned: `rk102_hmm` and an HMM
regime exit against NATR in Ultimate.

## Influence ranking

Unrated.

## Failure modes

1. **Label switching** between refits.
2. **Lag** of the filtered state at turns.
3. **Fit cost** if refitted every session.

## Related and equivalent algorithms

* [Hierarchical HMM Regime Switcher](hierarchical-hidden-markov-model-hhmm-regime-switcher.md) (RK106),
  [Bayesian Online Changepoint](bayesian-online-changepoint-regime-gate.md) (RK104): variants.
* N5 / V17 (NATR regime): what it must beat. V14 (qlib regime sizers).
* C-R3 (ledger catalog record).

## Open questions

* Does the HMM exit earlier or with fewer whipsaws than NATR on TQQQ, walk-forward?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Kritzman, M., Page, S., Turkington, D. (2012). "Regime Shifts: Implications for Dynamic Strategies."
  *Financial Analysts Journal* 68(3), 22–39. Abstract.
* The CSV's reference is QuantConnect's research repository.
* This repository: `research/strategies/regime_models.py`, `research/strategies/signal_library.py`,
  [docs/research/README.md](../research/README.md) ("Where something different could come from").
