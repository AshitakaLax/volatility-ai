# Influence ranking

"Influence" is how much an algorithm's **information** moves the project's objective:
better return AND drawdown, with market corrections watched separately (ledger §1). It
is measured against an exposure-matched null, not against buy-and-hold. Any rule that is
in cash a third of the time cuts drawdown by being in cash; influence is what the
algorithm adds beyond that. The total effect against buy-and-hold is reported beside it,
because that is what using the algorithm actually does.

It ranks a **screen** (`docs/research/README.md`, "Measuring"): it says which algorithms
deserve a study, not which to trade.

## Contents

1. The scorecard
2. From scorecard to tier
3. The judge's adjustment
4. The leaderboard
5. Re-evaluating

## 1. The scorecard

`tools/algo_eval.py` writes `scorecard.json`. Every field is computed over the **core
assets**: in-scope assets with at least five years of data. Probes are reported in
`probes` and never count.

| Field | Meaning |
|---|---|
| `skill_score` | 2 × (median over core assets of the Calmar null percentile) - 100, from -100 to 100. 0 means indistinguishable from random timing at the same exposure; +80 means the median asset beat 90% of the null. |
| `median_null_pct_calmar` | the median percentile itself |
| `breadth` | the share of core assets at or above the 80th null percentile. For an allocator: of the halves. |
| `harm_breadth` | the share at or below the 20th |
| `consistency` | the share of (asset, half) cells where the strategy's Calmar beat that half's null median |
| `uplift_vs_null` | median over assets of the strategy's Calmar minus the null's median Calmar (effect size, in Calmar units) |
| `vs_buy_and_hold` | median ΔCalmar, ΔCAGR and ΔMaxDD against buy-and-hold: the total effect |
| `corrections` | the median of each asset's mean excess return over buy-and-hold across the reference's ≥10% corrections, and how many windows it improved |
| `robust_min_skill` | the worst skill score across the pre-registered parameter sets |
| `deflated_sharpe` | the median deflated Sharpe probability (N = parameter sets; Bailey & López de Prado 2014, `research/optimization/overfitting.py`) |
| `causality_ok` | every asset passed the truncation audit |
| `timing` | `none` when the exposure never changes |

## 2. From scorecard to tier

`suggest_tier` in `tools/algo_eval.py` applies these rules in order. `THRESHOLDS` in that
file is the source of truth: change both together.

| Tier | Rule |
|---|---|
| `invalid` | the causality audit failed; or fewer than 3 core assets with 5+ years; or no null could be built |
| `negligible` (constant) | `timing` is `none`: it is an exposure level, not information |
| `harmful` | skill ≤ -25, or harm breadth ≥ 50% |
| `decisive` | skill ≥ 70, breadth ≥ 70%, consistency ≥ 70%, robust min skill ≥ 40, uplift > 0, and corrections not worse than buy-and-hold |
| `strong` | skill ≥ 50, breadth ≥ 50%, consistency ≥ 60%, robust min skill ≥ 20, uplift > 0, and corrections not worse |
| `moderate` | skill ≥ 25 and breadth ≥ 30% |
| `marginal` | skill ≥ 10, or breadth ≥ 20% |
| `negligible` | everything else |

Why these gates:

- **Breadth and consistency.** A single lucky asset or a single lucky half cannot carry
  an algorithm to the top tiers.
- **Robust min skill.** The algorithm must not depend on one parameter choice.
- **Corrections not worse.** The project exists to do better in corrections, so an
  algorithm that improves full-period Calmar by holding through crashes and outrunning
  them later does not get the top tiers.

## 3. The judge's adjustment

The suggested tier is mechanical. The judge (`judge.md`) reads the artifacts and may move
it **one step**, writing why:

- **Down** for a validity concern the numbers cannot see: an adapter that does not match
  the stated rule, `same_close` execution, too few changes per year to judge (fewer than
  about 2 per year over the window), dependence on one episode, data quality.
- **Up** only when the scorecard's gates miss something real, such as a strong effect
  concentrated where the project needs it most (TQQQ corrections) with no validity
  concern. Never up into `decisive`.

`invalid` cannot be moved. The tier on the page is the judge's. `influence_score` is the
scorecard's `skill_score`, unchanged.

## 4. The leaderboard

`python tools/algorithm_index.py build` lists every page with a tier other than `unrated`
at the top of `docs/algorithms/INDEX.md`, ordered by tier, then skill score. Read it as
"which algorithms' information mattered most, under the same harness". It is not a
league table of strategies to trade. An algorithm's value to the grid also depends on
interaction effects only the engine layer measures. A study in `docs/research/` measures
those, and when one exists its result is the one to quote.

## 5. Re-evaluating

Re-run, keeping the old artifacts in git history, when any of these happens:

- the data window extends by a year or more;
- the adapter changes;
- `THRESHOLDS` change;
- a judge asks for it.

Each run overwrites `evals/<slug>/` and sets `evaluated` to the new date. A changed tier
gets one sentence in the page's Influence ranking section saying what moved it.
