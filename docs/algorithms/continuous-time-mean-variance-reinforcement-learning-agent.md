---
name: continuous-time-mean-variance-reinforcement-learning-agent
title: Continuous-Time Mean-Variance Reinforcement Learning Agent
description: >-
  Learn a continuous-time mean-variance policy with an entropy-regularised actor-critic (Wang &
  Zhou's EMV), which makes the optimal exploration policy Gaussian and handles Markowitz's time
  inconsistency. Built as a lot sizer (`rk220_emv`). The only trading evidence is the method's
  authors' S&P 500 tests (over 10% a year, ahead of baselines); mean-variance inputs remain the
  weak point. Needs daily returns and a trained agent.
kind: algorithm
id: RK220
rank: 220
family: Reinforcement learning / portfolio
roles: [sizer, allocator]
inputs: [ohlcv_daily, trained_model]
timeframe: daily
asset_classes: [index_etfs, stock_universe, individual_stocks]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk220_emv]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:EmvSizer, research.catalog.deep_rl:EMVAgent]
related: [RK346, RK347, RK372, RK134]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Continuous-Time Mean-Variance Reinforcement Learning Agent

**Ledger ID RK220** · rank 220 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Learn a continuous-time mean-variance policy with an actor-critic method under entropy regularisation, which
makes the optimal exploration policy Gaussian and handles Markowitz's time inconsistency. Wang & Zhou's
framework proves a policy-improvement theorem; follow-up S&P 500 tests report over 10% annualised, ahead of
econometric and deep-RL baselines, and later work finds it among the best in bear markets, all from the
method's authors. It needs daily returns and trains an agent. It is built as the grid sizer `rk220_emv`
(`EmvSizer` over `deep_rl.EMVAgent`), unmeasured. Verdict: reference only; author-only evidence, and
mean-variance inputs are the weak point.

## The rule

### As published (Wang & Zhou)

```text
wealth dx = u (mu - r) dt + u sigma dW; objective: min Var(x_T) s.t. E[x_T] = z, plus entropy bonus lambda H(pi)
optimal exploratory policy pi(u | t, x) is Gaussian with mean -(mu-r)/sigma^2 (x - w) and variance shrinking in time
EMV algorithm: learn the value function and policy parameters from sampled returns; update w (Lagrange) to hit z
here: lot size scaled by the agent's allocation to the risky asset
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Deep RL agents | PPO, SAC, DDPG/TD3 | RK372, RK346, RK347 |
| Kelly | growth-optimal fraction | RK134 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily returns | `ohlcv_daily` | training and decisions (required) | trained on past data only | present | — |
| The agent | `trained_model` | the policy | walk-forward | built in the component | — |

## How it influences the outcome

* **Channel:** size (`sizer`), or weights in a multi-asset form (`allocator`).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid lot sizer | `strategy_id: rk220_emv` | allowed | built, unmeasured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs`, `stock_universe` | authors' tests | published (author-only) | in scope |

## Evidence

### For

* **Wang & Zhou** (arXiv 1904.11392; *Mathematical Finance*, details unconfirmed): exploratory control,
  Gaussian policy, policy improvement, EMV algorithm. (Abstract.)
* **Wang** (arXiv 1907.11718): S&P 500 monthly 2000–2010 and daily 2018; over 10% annualised. (Abstract.)
* **Huang, Jia & Zhou** (arXiv 2412.16175): among the best on S&P 500 stocks, especially in a bear market.
  (Abstract.)

### Against, and what it means here

* Author-only evidence; the CSV's reference (arXiv 1911.11862) was not identified.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; `exposure` mode with the agent's allocation as the decision would screen it against its null.

## Influence ranking

Unrated.

## Failure modes

1. **Unstable training** on a short history.
2. **Mean estimation error** driving the policy.

## Related and equivalent algorithms

* [PPO](ppo-reinforcement-learning-trader.md) (RK372), [SAC](sac-continuous-action-trading-agent.md) (RK346),
  [DDPG/TD3](ddpg-td3-continuous-control-trader.md) (RK347): other RL agents.
* [Fractional Kelly](fractional-kelly-position-sizing.md) (RK134).

## Open questions

* None until independent evidence exists.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Wang, H., Zhou, X. Y. "Continuous-time mean-variance portfolio selection: A reinforcement learning
  framework." <https://arxiv.org/abs/1904.11392>. Abstract.
* Wang, H. <https://arxiv.org/abs/1907.11718>. Abstract.
* Huang, Y., Jia, Y., Zhou, X. Y. <https://arxiv.org/abs/2412.16175>. Abstract.
