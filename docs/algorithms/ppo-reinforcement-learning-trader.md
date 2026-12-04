---
name: ppo-reinforcement-learning-trader
title: PPO Reinforcement-Learning Trader
description: >-
  Train a proximal policy optimisation agent (clipped on-policy updates with generalised
  advantage estimation) to choose positions or lot sizes from market state. Built as a grid lot
  sizer (`rk372_rl_ppo`), but deep RL is rejected for now (ledger A1): too many free
  parameters, few corrections to learn from, and many published DRL profits are back-test
  overfitting. Inside the no-loss guard it could only choose size, which V13 already does.
  Needs bars and training.
kind: algorithm
id: RK372
rank: 372
family: Reinforcement learning
roles: [sizer, signal]
inputs: [ohlcv_daily, trained_model]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, stock_universe, crypto]
project_fit: rejected
implemented: "yes"
strategy_ids: [rk372_rl_ppo]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:RLSizer, research.catalog.rl_agents:ppo_clip_loss, research.catalog.rl_agents:gae]
related: [A1, RK346, RK347, RK220, V13]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# PPO Reinforcement-Learning Trader

**Ledger ID RK372** · rank 372 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Train a deep RL agent to choose positions directly from market state. Proximal policy optimisation clips each
policy update to stay near the previous policy, with advantages from generalised advantage estimation; it is
the default on-policy algorithm in most RL libraries (Schulman et al. 2017). FinRL's authors' ensemble of PPO,
A2C and DDPG beat the Dow on Sharpe in their own back-test (Yang et al. 2020); the same group later showed
many such profits are back-test overfitting (Gort et al. 2022). It needs bars and training. It is built as
the grid sizer `rk372_rl_ppo` (`RLSizer` over `rl_agents.ppo_clip_loss`, `gae`), unmeasured. Verdict:
rejected for now (ledger A1), for the same reasons as RK346 and RK347.

## The rule

```text
policy pi_theta(a | s); ratio r_t = pi_theta / pi_old; advantage A_t by GAE(gamma, lambda)
L = E[min(r_t A_t, clip(r_t, 1 - eps, 1 + eps) A_t)] - c1 value loss + c2 entropy
action here: lot-size multiplier at each grid trigger
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| SAC | off-policy, entropy-regularised | RK346 |
| DDPG / TD3 | deterministic policy | RK347 |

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
| Grid lot sizer | `strategy_id: rk372_rl_ppo` | allowed | built, unmeasured; rejected for now |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe` | authors' back-tests | published (Yang et al. 2020) | overfitting risk |
| ETFs | mechanism | in scope |
| `crypto` | overfitting study | published (Gort et al. 2022) | out of scope |

## Evidence

### For

* **Schulman et al. (2017)**: PPO. (Standard reference.)
* **Yang et al. (2020)**: ensemble beat the Dow in the authors' back-test. (Abstract.)

### Against, and what it means here

* **Gort et al. (2022)**: DRL profits often back-test overfitting. (Abstract.)
* **Hambly, Xu & Yang (2023)**: survey; results sensitive to reward and seeds. (Abstract.)

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; rejected for now.

## Influence ranking

Unrated.

## Failure modes

1. **Back-test overfitting.**

## Related and equivalent algorithms

* [SAC](sac-continuous-action-trading-agent.md) (RK346), [DDPG / TD3](ddpg-td3-continuous-control-trader.md)
  (RK347), [Continuous-Time MV RL](continuous-time-mean-variance-reinforcement-learning-agent.md) (RK220).
* A1, V13.

## Open questions

* None.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Schulman, J., Wolski, F., Dhariwal, P., Radford, A., Klimov, O. (2017). "Proximal Policy Optimization
  Algorithms." <https://arxiv.org/abs/1707.06347>.
* Yang, H., Liu, X.-Y., Zhong, S., Walid, A. (2020). ICAIF '20. Abstract.
* Gort, B., Liu, X.-Y., et al. (2022). <https://arxiv.org/abs/2209.05559>. Abstract.
* This repository: `research/catalog/rl_agents.py` (A1).
