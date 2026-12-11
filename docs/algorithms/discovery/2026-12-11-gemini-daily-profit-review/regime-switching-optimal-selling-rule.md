---
candidate: D56
name: regime-switching-optimal-selling-rule
title: Regime-switching optimal selling rule
description: >-
  An open lot's profit target that shrinks as the market nears a switch to the turbulent
  regime, from Eloe, Liu, Yatsuki, Yin & Zhang's (2008) optimal selling thresholds in a
  regime-switching diffusion, where the best target falls with the drift and with the chance
  of a regime switch. Here it is a no-loss sell policy for the calm grid: bank lots before
  the regime exit sells them, possibly at a loss. Needs only the fund's daily bars and the
  book's lots.
family: Exits / regime-aware targets
roles: [exit_rule]
inputs: [ohlcv_daily, portfolio_state, ohlcv_intraday]
timeframe: daily
asset_classes: [leveraged_etfs, index_etfs]
proposed_fit: worth_testing
evidence: none
related: [X10, N5, RK102, C-X2]
aspect: exit
discovered: "2026-12-11"
batch: 2026-12-11-gemini-daily-profit-review
status: brief
---
# Regime-switching optimal selling rule (D56)

Discovery brief for [algo-research](../../../../.claude/skills/algo-research/SKILL.md) ·
ledger entry D56 in [§8D](../../../algorithm_ledger.md#8d-discovery-batches) · batch
[2026-12-11-gemini-daily-profit-review](README.md)

## Why it is here

Exit is the thinnest aspect of the books. Daily Ultimate sells each calm lot at +12% and
every calm lot an hour into the first turbulent session (the regime exit, the one sale that
may realise a loss). Only 14% of its sessions sell anything ([Daily Ultimate](../../../research/daily-ultimate.md)).
Between those two exits, a lot that is up 6% when the regime flips is sold at whatever the
turbulent open gives. A target that falls as the NATR regime nears its threshold would bank
some of those lots first. That would raise the share of sessions that bank, and cut the loss
the regime exit takes. It matters if the regime exit's realised losses fall by more than the
shorter targets give up on bull lots. If Calmar and the 2022 return per session do not
improve on fixed +12%, it is ruled out.

## The rule as published

Eloe, Liu, Yatsuki, Yin & Zhang (2008), *SIAM J. Appl. Math.* 69(3), 810-829. Only the
abstract and the outside report's summary were read. The full text is behind a paywall here.

```text
S(t) = S0 exp(X(t)),  dX = [b(a) + mu(a) X] dt + sigma(a) dB,  a(t) a Markov chain on
{1..m} with generator Q.
Sell at tau = first exit of X from (z1, z2), maximising E[ (S(tau) - fees) e^(-rho tau) ].
The thresholds (z1*, z2*) solve a two-point boundary-value system. They have a closed form
in Weber functions for one regime. For m regimes a stochastic-approximation search
finds them.
Reported (outside summary of Table 2; not checked): an upper target near +73% in the
high-drift regime, about +52% when switching, about +39% in the low-drift regime.
```

- **Data tested on:** none. The numerical examples use synthetic parameters.
- **Long/short and leverage:** long one asset, sold once (an optimal stopping problem).
- **Costs and turnover:** a fixed transaction cost in the payoff.
- **Out-of-sample design:** none (theory).
- **Headline result:** the optimal sell threshold depends on the regime, and is lower where
  drift is lower or a switch to the bad regime is likelier.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Buy-low-sell-high in a regime-switching mean-reverting model | adds the buy threshold; same machinery | Zhang & Zhang 2008, *Automatica* (cites Eloe et al.) |
| Stochastic approximation, model-free | thresholds found by simulation, not a PDE | Song, Yin & Zhang 2009, *Stoch. Anal. Appl.* |
| The outside report's linear form | target from +20% to +4% as the NATR(14) percentile rises from 0.5 to 1 | Gemini report, candidate 1 (no source) |

## The form the owner's rules allow

Drop the lower barrier z1. It is a per-lot stop, which the no-loss rule forbids. The regime
exit already does its job at book level. Keep only the upper target, as a no-loss sell
policy in `research/composition/exit_library.py` next to `vol_scaled_target`. Re-price each
open calm lot's target at the close, to act the next session:

```text
r_t      = NATR10_t / median100(NATR10)_t         # the regime's own ratio; calm while r_t < 1
w_t      = clip((r_t - r_lo) / (1 - r_lo), 0, 1)  # 0 deep in calm, 1 at the threshold
target_t = T_max - (T_max - T_min) * w_t          # never below the cost floor (no-loss guard)
```

The outside report's own form does nothing in the calm regime. It compresses only above the
50th percentile of NATR. By the built regime's definition, that is turbulent, and the regime
exit has already sold the calm lots there. The compression has to happen on the calm side of
the threshold, as above. A hazard version would replace w_t with an estimated probability of
a flip within k sessions (an HMM, RK102, or a logistic fit on r_t and its slope).

What this form loses is Eloe's optimality. The thresholds are no longer solved from a model.
They are a monotone schedule whose shape is the paper's qualitative result.

## Inputs

| Input | Key | Required? | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| The fund's daily bars (NATR and its median) | `ohlcv_daily` | required | through close t; new target acts from the open of t+1 | absent: none here; on the owner's machine in the warehouse | `python cli.py fetch-data --symbol TQQQ --days N`, then `tools/build_warehouse.py --ingest TQQQ` |
| Open lots and their cost basis | `portfolio_state` | required | the ledger at the close | present (`engine/core/ledger.py`) | - |
| Minute bars for intraday fills of the resting targets | `ohlcv_intraday` | required for the engine run | the bar the target is crossed | absent: none here; on the owner's machine from 2016 | `python cli.py fetch-data --symbol TQQQ --days N --timeframe 1Min` |

## Evidence

### For

* **Eloe et al. (2008)**, *SIAM J. Appl. Math.*: existence and uniqueness of the optimal
  thresholds, a closed form for one regime, and a numerical method for several. The
  threshold depends on the regime. [checked: abstract]
* **The book's own record**: the regime exit is what protects Daily Ultimate (without it,
  drawdown returns to buy-and-hold's: −75.5%), and it is also where realised losses come from
  ([Daily Ultimate](../../../research/daily-ultimate.md)). [checked: full text]

### Against

* **No empirical test.** Forward citations of Eloe et al. (35 in OpenAlex) are mathematical
  extensions: pairs trading, mean-reverting assets, option pricing. None tests the rule on
  equities or ETFs. [checked: summary]
* **Shorter targets cost bull lots.** Selling by the day already cost Daily Ultimate return
  per session ([research README](../../../research/README.md), "Selling by the day costs
  return"). A target that compresses whenever NATR drifts up inside calm is a partial
  version of that. [checked: full text]
* **Calm with a rising NATR is common.** If r_t often climbs toward 1 and falls back without
  a flip, the rule cuts targets for nothing. Short crossings are common: a five-session
  minimum hold cut the regime's flips from 138 to 94 ([research README](../../../research/README.md)).
  [checked: full text]

### Red flags and gaps

* The outside report's Table 2 numbers (+73%, +52%, +39%) come from a paper we could not open.
  Treat them as unverified.
* The report's operational form compresses only above the median, which is a no-op for calm
  lots (see above).

## Closest existing entries

| ID | Relationship | Why |
|---|---|---|
| X10 | variant of its exit | Daily Ultimate's fixed +12% target and regime exit. This changes the target between them |
| N5 | input | the NATR regime whose ratio drives the schedule |
| RK102 | possible input | an HMM's flip probability as the hazard form |
| `vol_scaled_target` (sell policy) | distinct | sets the target once at entry from realised volatility, *widening* it in high volatility; this re-prices open lots and *narrows* them as the regime nears its threshold |
| C-X2 | distinct | time-limit exits act on a lot's age, not on the market's state |

## Evaluation sketch

- **Form:** engine-only: a sell policy composed with Daily Ultimate's buys and regime exit
  (`cli.py matrix` or `OptimizationController.run_sweep` with `allow_signal_exit`).
- **Parameters:** T_max 12% (the book's), T_min 4%, r_lo 0.8. Alternatives: r_lo 0.7 and
  0.9; T_min 2% and 6%; the hazard form from RK102.
- **Assets:** TQQQ first, then SOXL and UPRO (other leveraged funds the regime runs on). QQQ
  as the unleveraged check.
- **What would count:** higher Calmar than fixed +12% on 2017-2026, and a higher 2022 return
  per session, with the regime exit's realised loss falling. Also count banking sessions
  against Daily Ultimate's 14%.

## Open questions

* How often does r_t pass 0.8 inside calm without a flip within 10 sessions? Settle it on
  NATR history before building: if most such passes revert, the rule mostly cuts targets for
  nothing.
* Should the compression also apply to lots bought after r_t is already high? Those lots
  start with the short target.

## References

* Eloe, P. W., Liu, R. H., Yatsuki, M., Yin, G., Zhang, Q. (2008). "Optimal Selling Rules in
  a Regime-Switching Exponential Gaussian Diffusion Model." *SIAM Journal on Applied
  Mathematics* 69(3), 810-829. <https://doi.org/10.1137/060652671> [checked: abstract]
* Zhang, H., Zhang, Q. (2008). "Trading a mean-reverting asset: Buy low and sell high."
  *Automatica*. <https://doi.org/10.1016/j.automatica.2007.11.003> [checked: cited only]
* Song, Q., Yin, G., Zhang, Q. (2009). "Stochastic Optimization Methods for
  Buying-Low-and-Selling-High Strategies." *Stochastic Analysis and Applications*.
  <https://doi.org/10.1080/07362990902844181> [checked: abstract]
