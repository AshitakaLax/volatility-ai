---
name: sac-continuous-action-trading-agent
title: SAC Continuous-Action Trading Agent
description: >-
  Train a soft actor-critic agent (reward plus policy entropy, stable with continuous actions)
  to choose a position size from market state. Built as a grid lot sizer (`rk346_rl_sac`), but
  deep RL is rejected for now (ledger A1): far more free parameters than the project's
  multiple-comparison discipline supports, few corrections to learn from, and many published DRL
  profits are back-test overfitting. Inside the no-loss guard it could only choose size, which
  V13 already does with fewer parameters. Needs bars and training.
kind: algorithm
id: RK346
rank: 346
family: Reinforcement learning
roles: [sizer, signal]
inputs: [ohlcv_daily, trained_model]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, stock_universe, crypto]
project_fit: rejected
implemented: "yes"
strategy_ids: [rk346_rl_sac]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:RLSizer, research.catalog.rl_agents:sac_target]
related: [A1, RK347, RK372, RK220, V13]
evidence: thin
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# SAC Continuous-Action Trading Agent

**Ledger ID RK346** · rank 346 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Train a deep RL agent to choose positions directly from market state. Soft actor-critic maximises reward plus
the policy's entropy, which keeps exploring and is stable with continuous actions such as a position size
(Haarnoja et al. 2018). FinRL's authors report an ensemble of PPO, A2C and DDPG beating the Dow on Sharpe in
their own back-test (Yang et al. 2020); the same group later showed many such profits are back-test
overfitting (Gort et al. 2022). It needs bars and training. It is built as the grid sizer `rk346_rl_sac`
(`RLSizer` over `rl_agents.sac_target`), unmeasured. Verdict: rejected for now (ledger A1): too many free
parameters for the project's multiple-comparison discipline and few correction episodes; inside the no-loss
guard it could only choose lot size, which V13's supervised model already does with far fewer parameters.

## The rule

```text
state s_t (returns, volatility, inventory); action a_t = lot-size multiplier in [0, 1] (continuous)
SAC: maximise E[sum r_t + alpha H(pi(.|s_t))]; twin Q critics, soft target updates
reward: P&L or a risk-adjusted return per step
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| DDPG / TD3 | deterministic policy | RK347 |
| PPO | on-policy clipped updates | RK372 |
| Continuous-time MV RL | Gaussian exploratory policy | RK220 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Bars | `ohlcv_daily` | state and reward (required) | trained on past episodes only | present | — |
| The agent | `trained_model` | the policy | walk-forward | research code | — |

## How it influences the outcome

* **Channel:** lot size (`sizer`); standalone, a `signal`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid lot sizer | `strategy_id: rk346_rl_sac` | allowed | built, unmeasured; rejected for now |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe` | authors' back-tests | published (Yang et al. 2020) | overfitting risk |
| `crypto` | overfitting-aware study | published (Gort et al. 2022) | out of scope |
| ETFs | mechanism | in scope |

## Evidence

### For

* **Yang, Liu, Zhong & Walid (2020)**, ICAIF: the ensemble beat each agent, the Dow and minimum variance on
  Sharpe. (Abstract; the authors' back-test.)
* **Hambly, Xu & Yang (2023)**, *Mathematical Finance* 33(3): RL in finance survey. (Abstract.)

### Against, and what it means here

* **Gort et al. (2022)**: many DRL profits are false positives from overfitting. (Abstract.)
* Reward, hyperparameters and seeds move results more than the algorithm.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; rejected for now.

## Influence ranking

Unrated.

## Failure modes

1. **Back-test overfitting.**
2. **Seed sensitivity.**

## Related and equivalent algorithms

* [DDPG / TD3](ddpg-td3-continuous-control-trader.md) (RK347), [PPO](ppo-reinforcement-learning-trader.md) (RK372),
  [Continuous-Time MV RL](continuous-time-mean-variance-reinforcement-learning-agent.md) (RK220).
* A1, V13.

## Open questions

* None until the ML plan's bar is met by a simpler model.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Haarnoja, T., Zhou, A., Abbeel, P., Levine, S. (2018). "Soft Actor-Critic." ICML.
  <https://arxiv.org/abs/1801.01290>.
* Yang, H., Liu, X.-Y., Zhong, S., Walid, A. (2020). "Deep Reinforcement Learning for Automated Stock
  Trading: An Ensemble Strategy." ICAIF '20. Abstract.
* Gort, B., Liu, X.-Y., et al. (2022). <https://arxiv.org/abs/2209.05559>. Abstract.
* Hambly, B., Xu, R., Yang, H. (2023). "Recent Advances in Reinforcement Learning in Finance." *Mathematical
  Finance* 33(3), 437–503. Abstract.
* This repository: `research/catalog/rl_agents.py` (A1).
