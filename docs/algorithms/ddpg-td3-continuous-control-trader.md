---
name: ddpg-td3-continuous-control-trader
title: DDPG / TD3 Continuous-Control Trader
description: >-
  Train a deterministic-policy actor-critic (DDPG, or TD3 with twin critics, delayed updates and
  target smoothing) to choose a continuous position size from market state. Built as a grid lot
  sizer (`rk347_rl_ddpg`), but deep RL is rejected for now (ledger A1): too many free parameters,
  few corrections to learn from, and many published DRL profits are back-test overfitting. Inside
  the no-loss guard it could only choose size, which V13 already does. Needs bars and training.
kind: algorithm
id: RK347
rank: 347
family: Reinforcement learning
roles: [sizer, signal]
inputs: [ohlcv_daily, trained_model]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, stock_universe, crypto]
project_fit: rejected
implemented: "yes"
strategy_ids: [rk347_rl_ddpg]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:RLSizer, research.catalog.rl_agents:ddpg_target, research.catalog.rl_agents:td3_target]
related: [A1, RK346, RK372, RK220, V13]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# DDPG / TD3 Continuous-Control Trader

**Ledger ID RK347** · rank 347 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Train a deep RL agent to choose positions directly from market state. DDPG learns a deterministic policy for
continuous actions with an off-policy critic; TD3 adds twin critics, delayed policy updates and target
smoothing to curb DDPG's overestimation (Lillicrap et al. 2016; Fujimoto et al. 2018). FinRL's ensemble
including DDPG beat the Dow in its authors' back-test (Yang et al. 2020); many DRL profits are back-test
overfitting (Gort et al. 2022). It needs bars and training. It is built as the grid sizer `rk347_rl_ddpg`
(`RLSizer` over `rl_agents.ddpg_target` / `td3_target`), unmeasured. Verdict: rejected for now (ledger A1),
for the same reasons as RK346.

## The rule

```text
state s_t; action a_t = mu(s_t) + exploration noise (lot multiplier in [0, 1])
DDPG: critic Q(s, a) by TD learning; actor ascends dQ/da
TD3: min of twin critics for targets, delayed actor updates, target-policy smoothing
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| SAC | entropy-regularised stochastic policy | RK346 |
| PPO | on-policy | RK372 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Bars | `ohlcv_daily` | state and reward (required) | past episodes only | present | — |
| The agent | `trained_model` | the policy | walk-forward | research code | — |

## How it influences the outcome

* **Channel:** lot size (`sizer`).

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid lot sizer | `strategy_id: rk347_rl_ddpg` | allowed | built, unmeasured; rejected for now |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe` | authors' back-tests | published (Yang et al. 2020) | overfitting risk |
| ETFs | mechanism | in scope |
| `crypto` | overfitting study | published (Gort et al. 2022) | out of scope |

## Evidence

### For

* **Yang et al. (2020)**: ensemble beat the Dow on Sharpe in the authors' back-test. (Abstract.)
* **Fujimoto, van Hoof & Meger (2018)**: TD3 fixes DDPG's overestimation. (Standard reference.)

### Against, and what it means here

* **Gort et al. (2022)**: DRL profits often back-test overfitting. (Abstract.)

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; rejected for now.

## Influence ranking

Unrated.

## Failure modes

1. **Overestimation and instability** (DDPG).
2. **Back-test overfitting.**

## Related and equivalent algorithms

* [SAC](sac-continuous-action-trading-agent.md) (RK346), [PPO](ppo-reinforcement-learning-trader.md) (RK372),
  [Continuous-Time MV RL](continuous-time-mean-variance-reinforcement-learning-agent.md) (RK220).
* A1, V13.

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Fujimoto, S., van Hoof, H., Meger, D. (2018). "Addressing Function Approximation Error in Actor-Critic
  Methods." ICML. <https://arxiv.org/abs/1802.09477>.
* Yang, H., Liu, X.-Y., Zhong, S., Walid, A. (2020). ICAIF '20. Abstract.
* Gort, B., Liu, X.-Y., et al. (2022). <https://arxiv.org/abs/2209.05559>. Abstract.
* This repository: `research/catalog/rl_agents.py` (A1).
