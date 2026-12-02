---
name: diffusion-model-based-approach-to-topological-feature-portfolio-allocation
title: Diffusion-model-based approach to topological-feature portfolio allocation
description: >-
  Derive persistent-homology or Betti-number features from asset relationships and test
  whether they improve allocation beyond simpler baselines. The diffusion-model version
  trains a denoising generative model and samples scenarios or forecasts from it.
kind: concept
rank: 3785
family: Topological-feature portfolio allocation
roles: [allocator]
inputs: [trained_model, ohlcv_daily, stock_universe, order_book_l2]
timeframe: daily
asset_classes: [individual_stocks, stock_universe, index_etfs]
project_fit: not_useful
implemented: "no"
strategy_ids: []
code: []
related: [RK262, RK265, RK269]
evidence: none
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: migrated
updated: "2026-12-02"
---
# Diffusion-model-based approach to topological-feature portfolio allocation

**Concept page** · shared by **73** of the 14,225 rows of the
[ranked algorithm list](../../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import)
(best-ranked member #3,785) ·
researched 2026-10-30

| | |
|---|---|
| Task | Topological-feature portfolio allocation |
| Method | Diffusion generative models |
| Fit with this project | ⛔ not useful · out of scope or without evidence |
| Useful for volatility-ai | **Not useful.** The task is defined by topological features, which have no out-of-sample evidence (RK262); the method word does not change that. |
| Implemented in volatility-ai | Persistence diagrams and landscapes are research code (`topology`). |
| Evidence | Unable to find more details (no study of this method on this task) |
| Related ledger entries | RK262, RK265, RK269 |

## What this page covers

The CSV rates every member *Low confidence — reconstructed from the
algorithm title; executable rules and source support are not
established.* The member names (for example "Diffusion Scholarly
Topological Betti Allocator Ref-82") combine a method word, "Scholarly",
a task and a serial number, and the rows' references are software
libraries or papers the CSV's own review calls unrelated. There is no
specific algorithm behind each name to research, so this page researches
what the members share: the task, done with the method.

## In one paragraph

Derive persistent-homology or Betti-number features from asset
relationships and test whether they improve allocation beyond simpler
baselines. The diffusion-model version trains a denoising generative
model and samples scenarios or forecasts from it. I found no study of
this method on this task.

## The CSV's description

Proposed diffusion-model-based approach to topological-feature portfolio
allocation: Derive persistent-homology or Betti-number features from
market/asset relationships and test whether they improve allocation or
risk control beyond simpler baselines. This is a concept-level
interpretation of the title, not a complete trading specification: the
exact model inputs/target, calibration, entry/exit or rebalance rules,
and position sizing are not fully defined here.

## Evidence

* **Gidea & Katz (2018), "Topological data analysis of financial time
  series: Landscapes of crashes," *Physica A* 491, 820–834:**
  persistence landscapes of index returns rose before the 2000 and 2008
  crashes, shown in sample (see RK262). (Abstract.)

## Against, and failure modes

* The best-known topological crash signal is in sample, and the ledger's
  TDA entries found no out-of-sample evidence.
* Generative models trained on a few thousand days memorise more than
  they generalise; no trading evidence found.

## Fit with volatility-ai

The ledger's topological entries are ⛔ for want of evidence (RK262,
RK265, RK269), and the book has one asset to allocate.

## References

Full texts could not be opened from the research environment; each item
says what was checked.

* Gidea, M., Katz, Y. (2018). *Physica A* 491, 820–834. Abstract.

## Members

| Rank | Algorithm | Family | AI | Retail | Implemented |
|---|---|---|---|---|---|
| 3785 | Diffusion Scholarly Topological Betti Allocator Ref-82 | Robust optimization / Distributionally robust CVaR / Index tracking | 8243 | 11298 | No |
| 3871 | Diffusion Scholarly Topological Betti Allocator Ref-562 | Robust optimization / Distributionally robust CVaR / Index tracking | 8284 | 11319 | No |
| 5024 | Diffusion Scholarly Topological Betti Allocator Eng-2 | Robust optimization / Distributionally robust CVaR / Index tracking | 5057 | 4442 | No |
| 5110 | Diffusion Scholarly Topological Betti Allocator Eng-482 | Robust optimization / Distributionally robust CVaR / Index tracking | 5082 | 4535 | No |
| 5196 | Diffusion Scholarly Topological Betti Allocator Eng-962 | Robust optimization / Distributionally robust CVaR / Index tracking | 5107 | 4628 | No |
| 5282 | Diffusion Scholarly Topological Betti Allocator Eng-1442 | Robust optimization / Distributionally robust CVaR / Index tracking | 5132 | 4721 | No |
| 5368 | Diffusion Scholarly Topological Betti Allocator Eng-1922 | Robust optimization / Distributionally robust CVaR / Index tracking | 5157 | 4814 | No |
| 5454 | Diffusion Scholarly Topological Betti Allocator Eng-2402 | Robust optimization / Distributionally robust CVaR / Index tracking | 5182 | 4907 | No |
| 5540 | Diffusion Scholarly Topological Betti Allocator Eng-2882 | Robust optimization / Distributionally robust CVaR / Index tracking | 5207 | 5000 | No |
| 5626 | Diffusion Scholarly Topological Betti Allocator Eng-3362 | Robust optimization / Distributionally robust CVaR / Index tracking | 5232 | 5093 | No |
| 5712 | Diffusion Scholarly Topological Betti Allocator Eng-3842 | Robust optimization / Distributionally robust CVaR / Index tracking | 5257 | 5186 | No |
| 5798 | Diffusion Scholarly Topological Betti Allocator Eng-4322 | Robust optimization / Distributionally robust CVaR / Index tracking | 5282 | 5279 | No |
| 5884 | Diffusion Scholarly Topological Betti Allocator Eng-4802 | Robust optimization / Distributionally robust CVaR / Index tracking | 5307 | 5372 | No |
| 5970 | Diffusion Scholarly Topological Betti Allocator Eng-5282 | Robust optimization / Distributionally robust CVaR / Index tracking | 5332 | 5465 | No |
| 6056 | Diffusion Scholarly Topological Betti Allocator Eng-5762 | Robust optimization / Distributionally robust CVaR / Index tracking | 5357 | 5558 | No |
| 6213 | Diffusion Scholarly Topological Betti Allocator Ref-274 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 6514 | 3077 | No |
| 6259 | Diffusion Scholarly Topological Betti Allocator Ref-754 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 6557 | 3194 | No |
| 6848 | Diffusion Scholarly Topological Betti Allocator Eng-194 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5503 | 8934 | No |
| 6894 | Diffusion Scholarly Topological Betti Allocator Eng-674 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5511 | 8969 | No |
| 6940 | Diffusion Scholarly Topological Betti Allocator Eng-1154 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5519 | 9004 | No |
| 6986 | Diffusion Scholarly Topological Betti Allocator Eng-1634 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5527 | 9039 | No |
| 7032 | Diffusion Scholarly Topological Betti Allocator Eng-2114 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5535 | 9074 | No |
| 7078 | Diffusion Scholarly Topological Betti Allocator Eng-2594 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5543 | 9109 | No |
| 7124 | Diffusion Scholarly Topological Betti Allocator Eng-3074 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5551 | 9144 | No |
| 7170 | Diffusion Scholarly Topological Betti Allocator Eng-3554 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5559 | 9179 | No |
| 7216 | Diffusion Scholarly Topological Betti Allocator Eng-4034 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5567 | 9214 | No |
| 7262 | Diffusion Scholarly Topological Betti Allocator Eng-4514 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5575 | 9249 | No |
| 7308 | Diffusion Scholarly Topological Betti Allocator Eng-4994 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5583 | 9284 | No |
| 7354 | Diffusion Scholarly Topological Betti Allocator Eng-5474 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5591 | 9319 | No |
| 7400 | Diffusion Scholarly Topological Betti Allocator Eng-5954 | Vine copulas / Regularized decision trees / Multi-factor stock allocation | 5599 | 9354 | No |
| 8746 | Diffusion Scholarly Topological Betti Allocator Ref-178 | Attention networks / Transformer encoders / Stock alpha generation | 3215 | 3055 | No |
| 8822 | Diffusion Scholarly Topological Betti Allocator Ref-370 | Neural operators / Deep operator networks / ETF rotation | 7640 | 3101 | No |
| 8860 | Diffusion Scholarly Topological Betti Allocator Ref-466 | Quantum machine learning / Variational circuits / Index prediction | 11308 | 5980 | No |
| 8937 | Diffusion Scholarly Topological Betti Allocator Ref-658 | Attention networks / Transformer encoders / Stock alpha generation | 3231 | 3172 | No |
| 9013 | Diffusion Scholarly Topological Betti Allocator Ref-850 | Neural operators / Deep operator networks / ETF rotation | 7648 | 3218 | No |
| 9051 | Diffusion Scholarly Topological Betti Allocator Ref-946 | Quantum machine learning / Variational circuits / Index prediction | 11333 | 6000 | No |
| 11483 | Diffusion Scholarly Topological Betti Allocator Eng-98 | Attention networks / Transformer encoders / Stock alpha generation | 12977 | 12215 | No |
| 11558 | Diffusion Scholarly Topological Betti Allocator Eng-290 | Neural operators / Deep operator networks / ETF rotation | 9539 | 7997 | No |
| 11595 | Diffusion Scholarly Topological Betti Allocator Eng-386 | Quantum machine learning / Variational circuits / Index prediction | 14103 | 14104 | No |
| 11674 | Diffusion Scholarly Topological Betti Allocator Eng-578 | Attention networks / Transformer encoders / Stock alpha generation | 12987 | 12238 | No |
| 11749 | Diffusion Scholarly Topological Betti Allocator Eng-770 | Neural operators / Deep operator networks / ETF rotation | 9555 | 8029 | No |
| 11786 | Diffusion Scholarly Topological Betti Allocator Eng-866 | Quantum machine learning / Variational circuits / Index prediction | 14111 | 14112 | No |
| 11865 | Diffusion Scholarly Topological Betti Allocator Eng-1058 | Attention networks / Transformer encoders / Stock alpha generation | 12997 | 12261 | No |
| 11940 | Diffusion Scholarly Topological Betti Allocator Eng-1250 | Neural operators / Deep operator networks / ETF rotation | 9571 | 8061 | No |
| 11977 | Diffusion Scholarly Topological Betti Allocator Eng-1346 | Quantum machine learning / Variational circuits / Index prediction | 14119 | 14120 | No |
| 12056 | Diffusion Scholarly Topological Betti Allocator Eng-1538 | Attention networks / Transformer encoders / Stock alpha generation | 13007 | 12284 | No |
| 12131 | Diffusion Scholarly Topological Betti Allocator Eng-1730 | Neural operators / Deep operator networks / ETF rotation | 9587 | 8093 | No |
| 12168 | Diffusion Scholarly Topological Betti Allocator Eng-1826 | Quantum machine learning / Variational circuits / Index prediction | 14127 | 14128 | No |
| 12247 | Diffusion Scholarly Topological Betti Allocator Eng-2018 | Attention networks / Transformer encoders / Stock alpha generation | 13017 | 12307 | No |
| 12322 | Diffusion Scholarly Topological Betti Allocator Eng-2210 | Neural operators / Deep operator networks / ETF rotation | 9603 | 8125 | No |
| 12359 | Diffusion Scholarly Topological Betti Allocator Eng-2306 | Quantum machine learning / Variational circuits / Index prediction | 14135 | 14136 | No |
| 12438 | Diffusion Scholarly Topological Betti Allocator Eng-2498 | Attention networks / Transformer encoders / Stock alpha generation | 13027 | 12330 | No |
| 12513 | Diffusion Scholarly Topological Betti Allocator Eng-2690 | Neural operators / Deep operator networks / ETF rotation | 9619 | 8157 | No |
| 12550 | Diffusion Scholarly Topological Betti Allocator Eng-2786 | Quantum machine learning / Variational circuits / Index prediction | 14143 | 14144 | No |
| 12629 | Diffusion Scholarly Topological Betti Allocator Eng-2978 | Attention networks / Transformer encoders / Stock alpha generation | 13037 | 12353 | No |
| 12704 | Diffusion Scholarly Topological Betti Allocator Eng-3170 | Neural operators / Deep operator networks / ETF rotation | 9635 | 8189 | No |
| 12741 | Diffusion Scholarly Topological Betti Allocator Eng-3266 | Quantum machine learning / Variational circuits / Index prediction | 14151 | 14152 | No |
| 12820 | Diffusion Scholarly Topological Betti Allocator Eng-3458 | Attention networks / Transformer encoders / Stock alpha generation | 13047 | 12376 | No |
| 12895 | Diffusion Scholarly Topological Betti Allocator Eng-3650 | Neural operators / Deep operator networks / ETF rotation | 9651 | 8221 | No |
| 12932 | Diffusion Scholarly Topological Betti Allocator Eng-3746 | Quantum machine learning / Variational circuits / Index prediction | 14159 | 14160 | No |
| 13011 | Diffusion Scholarly Topological Betti Allocator Eng-3938 | Attention networks / Transformer encoders / Stock alpha generation | 13057 | 12399 | No |
| 13086 | Diffusion Scholarly Topological Betti Allocator Eng-4130 | Neural operators / Deep operator networks / ETF rotation | 9667 | 8253 | No |
| 13123 | Diffusion Scholarly Topological Betti Allocator Eng-4226 | Quantum machine learning / Variational circuits / Index prediction | 14167 | 14168 | No |
| 13202 | Diffusion Scholarly Topological Betti Allocator Eng-4418 | Attention networks / Transformer encoders / Stock alpha generation | 13067 | 12422 | No |
| 13277 | Diffusion Scholarly Topological Betti Allocator Eng-4610 | Neural operators / Deep operator networks / ETF rotation | 9683 | 8285 | No |
| 13314 | Diffusion Scholarly Topological Betti Allocator Eng-4706 | Quantum machine learning / Variational circuits / Index prediction | 14175 | 14176 | No |
| 13393 | Diffusion Scholarly Topological Betti Allocator Eng-4898 | Attention networks / Transformer encoders / Stock alpha generation | 13077 | 12445 | No |
| 13468 | Diffusion Scholarly Topological Betti Allocator Eng-5090 | Neural operators / Deep operator networks / ETF rotation | 9699 | 8317 | No |
| 13505 | Diffusion Scholarly Topological Betti Allocator Eng-5186 | Quantum machine learning / Variational circuits / Index prediction | 14183 | 14184 | No |
| 13584 | Diffusion Scholarly Topological Betti Allocator Eng-5378 | Attention networks / Transformer encoders / Stock alpha generation | 13087 | 12468 | No |
| 13659 | Diffusion Scholarly Topological Betti Allocator Eng-5570 | Neural operators / Deep operator networks / ETF rotation | 9715 | 8349 | No |
| 13696 | Diffusion Scholarly Topological Betti Allocator Eng-5666 | Quantum machine learning / Variational circuits / Index prediction | 14191 | 14192 | No |
| 13775 | Diffusion Scholarly Topological Betti Allocator Eng-5858 | Attention networks / Transformer encoders / Stock alpha generation | 13097 | 12491 | No |
