---
name: multi-agent-reinforcement-learning-stackelberg-spread-capture
title: Multi-Agent Reinforcement Learning Stackelberg Spread Capture
description: >-
  Use a Stackelberg leader-follower formulation to learn quotes that maximise spread
  captured from following traders. RL methods for Stackelberg equilibria exist, and one
  paper uses a price-skewing market maker as a test environment; I found no
  market-making performance study.
kind: algorithm
id: RK345
rank: 345
family: Multi-agent reinforcement learning / Game theory / Market making
roles: [market_making]
inputs: [order_book_l2, trades_tick, portfolio_state]
timeframe: tick
asset_classes: [crypto]
project_fit: not_useful
implemented: research
strategy_ids: []
code: [research.catalog.market_making:stackelberg_spread, research.catalog.market_making:trader_demand_response]
related: [RK341, RK344, RK339]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Multi-Agent Reinforcement Learning Stackelberg Spread Capture

**Ledger ID RK345** · rank 345 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-28

| | |
|---|---|
| Family | Multi-agent reinforcement learning / Game theory / Market making |
| Potential effectiveness rank | 345 (1 = strongest) |
| AI implementability rank | 993 (1 = easiest) |
| Retail advantage rank | 10,343 (1 = strongest) |
| Fit with this project | ⛔ (no evidence) |
| Implemented in volatility-ai | **Research code** in `research.catalog.market_making`: `stackelberg_spread`, `trader_demand_response`; tested on synthetic data, not wired into the engine. |
| Related ledger entries | RK341, RK344, RK339 |

## In one paragraph

Use a Stackelberg leader-follower formulation to learn quotes that
maximise spread captured from following traders. RL methods for
Stackelberg equilibria exist, and one paper uses a price-skewing market
maker as a test environment; I found no market-making performance study.

## Evidence

* **Stackelberg learning:** RL methods for leader-follower equilibria
  exist (Brero et al., arXiv 2210.03852; Zhong et al., arXiv
  2112.13521), and a Stackelberg mean-field-game paper uses a market
  maker skewing prices to steer traders as one test environment (arXiv
  2509.15392). None is a market-making performance study. (Abstracts.)
* **Ganesh et al. (2019), "Reinforcement Learning for Market Making in a
  Multi-agent Dealer Market" (JPMorgan, arXiv 1911.05892):** in a
  simulated OTC dealer market the agent learns to read a competitor's
  pricing, skews quotes to manage inventory and leans with the price
  drift; risk-averse reward formulations tested. Simulator results.
  (Abstract.)

## Against, and failure modes

* Results come from simulators whose other agents the authors designed.
* Two-sided quoting needs inventory to sell and a short-capable account.

## Fit with volatility-ai

The grid is the buy-side, long-only relative of market making: resting
buys below the price and a sale of each lot at its own target above
cost. It cannot quote an ask without inventory, and the no-loss guard
forbids skewing a sale below cost. Deep RL agents are rejected for now
in this project (ledger A1): far more free parameters than the
repository's multiple-comparison discipline can support, and few
correction episodes in the data to learn from.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Brero, G., et al. <https://arxiv.org/abs/2210.03852>; Zhong, H., et
  al. <https://arxiv.org/abs/2112.13521>; Stackelberg MFG
  <https://arxiv.org/abs/2509.15392>. Abstracts.
* Ganesh, S., Vadori, N., Xu, M., Zheng, H., Reddy, P., Veloso, M.
  (2019). <https://arxiv.org/abs/1911.05892>. Abstract.
