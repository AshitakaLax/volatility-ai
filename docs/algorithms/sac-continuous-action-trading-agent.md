---
name: sac-continuous-action-trading-agent
title: SAC Continuous-Action Trading Agent
description: >-
  Train a deep RL agent to choose positions or portfolio weights directly from market
  state, rewarded by profit or a risk-adjusted return. Soft actor-critic maximises
  reward plus the policy's entropy, which keeps exploring and is stable with continuous
  actions such as a position size (Haarnoja et al. 2018).
kind: algorithm
id: RK346
rank: 346
family: Reinforcement learning
roles: [sizer]
inputs: [corporate_actions, trained_model]
timeframe: daily
asset_classes: [index_etfs, crypto, futures, individual_stocks]
project_fit: candidate
implemented: "yes"
strategy_ids: [rk346_rl_sac]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:RLSizer, research.catalog.rl_agents:sac_target]
related: [RK347, RK372, A1, C-RL4]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# SAC Continuous-Action Trading Agent

**Ledger ID RK346** · rank 346 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-28

| | |
|---|---|
| Family | Reinforcement learning |
| Potential effectiveness rank | 346 (1 = strongest) |
| AI implementability rank | 166 (1 = easiest) |
| Retail advantage rank | 256 (1 = strongest) |
| Fit with this project | 🧪 research code (A1) · ❌ for now as a trader (A1) |
| Implemented in volatility-ai | **Yes.** Its own strategy id, `rk346_rl_sac`, selectable for backtests: `LibrarySizing` (`research/strategies/library_sizing.py`) with `signal=rl_sac`, component `RLSizer`. Tune it with `signal_params`. Unmeasured. Before this change: **Research code.** The algorithm's update targets are in `research/catalog/rl_agents.py` (ledger A1); no trained agent. |
| Related ledger entries | RK347, RK372, A1, C-RL4 |

## In one paragraph

Train a deep RL agent to choose positions or portfolio weights directly
from market state, rewarded by profit or a risk-adjusted return. Soft
actor-critic maximises reward plus the policy's entropy, which keeps
exploring and is stable with continuous actions such as a position size
(Haarnoja et al. 2018). FinRL packages these agents for trading; its
authors' ensemble of PPO, A2C and DDPG beat the Dow on Sharpe ratio in
their own back-test. The same group later showed many such profits are
back-test overfitting.

## Evidence

* **Yang, Liu, Zhong & Walid (2020), "Deep Reinforcement Learning for
  Automated Stock Trading: An Ensemble Strategy," ICAIF '20:** an
  ensemble of PPO, A2C and DDPG on the 30 Dow stocks beats each
  algorithm alone, the index and a minimum-variance portfolio on Sharpe
  ratio. The FinRL authors' own back-test. (Abstract.)
* **Gort, Liu, et al. (2022), "Deep Reinforcement Learning for
  Cryptocurrency Trading: Practical Approach to Address Backtest
  Overfitting" (arXiv 2209.05559):** earlier DRL trading profits may be
  false positives from overfitting; the authors estimate each agent's
  probability of backtest overfitting and discard the overfitted ones,
  which then do better out of sample. (Abstract.)
* **Hambly, Xu & Yang (2023), "Recent Advances in Reinforcement Learning
  in Finance," *Mathematical Finance* 33(3), 437–503:** survey of RL for
  execution, portfolios, hedging, market making and routing. (Abstract.)

## Against, and failure modes

* Agents overfit the back-test; reported profits are often false
  positives (Gort et al.).
* Reward design, hyperparameters and seeds move results more than the
  algorithm does.

## Fit with volatility-ai

Deep RL agents are rejected for now in this project (ledger A1): far
more free parameters than the repository's multiple-comparison
discipline can support, and few correction episodes in the data to learn
from. An agent that chose lot sizes at grid triggers would also need the
no-loss guard around it, leaving it only the size decision, which V13's
supervised model already makes with far fewer parameters.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Haarnoja, T., Zhou, A., Abbeel, P., Levine, S. (2018). "Soft
  Actor-Critic." ICML. <https://arxiv.org/abs/1801.01290>.
* Yang, H., Liu, X.-Y., Zhong, S., Walid, A. (2020). "Deep Reinforcement
  Learning for Automated Stock Trading: An Ensemble Strategy." ICAIF
  '20. Abstract.
* Gort, B., Liu, X.-Y., et al. (2022).
  <https://arxiv.org/abs/2209.05559>. Abstract.
* This repository: `research/catalog/rl_agents.py` (A1).
