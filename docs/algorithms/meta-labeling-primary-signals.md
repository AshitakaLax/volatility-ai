---
name: meta-labeling-primary-signals
title: Meta-Labeling Primary Signals
description: >-
  Separate side from size: a primary rule decides when to trade, and a secondary classifier
  trained on whether past trades reached their targets predicts this one's chance and filters
  or sizes it. For this project it is the one way ML can touch the grid without breaking its
  rules (it never buys on its own, moves no target and never sells). Built as `ml_meta_label`
  (LightGBM on the champion's triggers, `cli.py train`) and V13; bounded by a weak secondary
  model. Needs minute bars and walk-forward training.
kind: algorithm
id: RK317
rank: 317
family: Machine learning / meta-labelling
roles: [sizer, entry_gate, forecaster]
inputs: [ohlcv_intraday, portfolio_state, trained_model]
timeframe: intraday
asset_classes: [leveraged_etfs, index_etfs, individual_stocks, futures]
project_fit: worth_testing
implemented: "yes"
strategy_ids: [ml_meta_label, ml_reachability_rsp]
code: [research.ml.reachability_sizing:MLReachabilitySizing, research.ml.meta_label_sizing:MetaLabelSizing, research.ml.meta_training:train]
related: [V13, C-ML1, RK294, RK291, RK213]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Meta-Labeling Primary Signals

**Ledger ID RK317** · rank 317 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Meta-labelling separates side from size. A primary rule decides when and which way to trade; a secondary
classifier, trained on whether the primary signal's trades reached their targets (triple-barrier labels),
predicts the chance this one will, and that probability filters or sizes the trade. López de Prado introduced
it; Joubert (2022) tests its components; Meyer, Barziy & Joubert (2023) find calibration helps fixed sizing
rules but not fitted ones. It needs minute bars, the grid's triggers and walk-forward training, all present.
It is built twice: V13's reachability sizers (`ml_reachability_*`, held-out AUC about 0.57–0.60) and
`ml_meta_label` (LightGBM on the champion trigger's triple-barrier labels, trained by `cli.py train`; it can
only skip or shrink a buy), unmeasured on real bars. Verdict: worth testing: the one ML use that respects the
grid's rules; bounded by a weak secondary model.

## The rule

### As published (López de Prado 2018) and here

```text
primary: the grid's buy trigger (side is always long)
label each past trigger: 1 if the lot reached its profit target before the barrier, else 0
secondary: p = P(label = 1 | features at the trigger)       # LightGBM here
size = base_size x f(p), with f mapping [0, 1] to [confidence_floor, 1]   # can only shrink
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Reachability sizing | P(target within horizon) | V13 |
| Calibrated sizing | probability calibration first | Meyer et al. 2023 |
| Trend-scanning labels | different targets | RK213 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Minute bars | `ohlcv_intraday` | features and barrier outcomes (required) | features causal; labels are targets | present | — |
| The grid's triggers and lots | `portfolio_state` | the primary signal | at each trigger | present | — |
| The classifier | `trained_model` | p | walk-forward (`research/ml/meta_training.py`) | present | `cli.py train --config config/ml/meta_label_tqqq.yaml` |

## How it influences the outcome

* **Channel:** lot size (`sizer`) or skip (`entry_gate`) from a trade-outcome `forecaster`.
* **With the grid and the no-loss guard:** it never decides to buy, moves no target and never sells, so it
  cannot strand a lot or realise a loss; sizing down good trades costs return.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Meta-labeller on the champion | `strategy_id: ml_meta_label` | allowed | built, unmeasured on real bars |
| Reachability sizing | `ml_reachability_rsp` / `_cowz` / `_spyd` (V13) | allowed | built, AUC measured |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `leveraged_etfs`, `index_etfs` | weak AUCs | measured (V13; ml_plan Phase 0) | in scope |
| any primary signal | method | published (López de Prado 2018; Joubert 2022) | in scope |

## Evidence

### For

* **López de Prado (2018)**, *AFML* ch. 3. (Not re-checked.)
* **Joubert (2022)**, *JFDS* 4(3): components and their effects in a controlled experiment. (Abstract.)
* **Meyer, Barziy & Joubert (2023)**, *JFDS* 5(2): calibration improves fixed sizing, not fitted sizing.
  (Abstract.)

### Against, and what it means here

* Bounded by the secondary model's skill, weak here.
* Sizing down good trades costs return; the effect on corrections is unmeasured.

### What this repository has measured

* Reachability models' held-out AUCs about 0.57–0.60 (`reachability_sizing.py` docstring;
  [ml_plan.md](../ml_plan.md)).

## Evaluation

Not an isolated-screen candidate. The measurement is ml_plan.md's Phase ML-3: run
`python cli.py train --config config/ml/meta_label_tqqq.yaml --compare` on the warehouse's TQQQ, then the
champion with and without the model over the 2020 and 2022 drawdowns, ranked by total return and Calmar.

## Influence ranking

Unrated.

## Failure modes

1. **Weak secondary model** shrinking good trades.
2. **Overlapping-label leakage** if validation is not purged.

## Related and equivalent algorithms

* [Triple-Barrier Labeled ML](triple-barrier-labeled-ml-strategy.md) (RK294), [Gradient-Boosted Trees](gradient-boosted-trees-return-prediction.md)
  (RK291), [Trend-Scanning Labels](trend-scanning-label-model.md) (RK213).
* V13, C-ML1.

## Open questions

* Does `ml_meta_label` improve the champion's Calmar on held-out sessions?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley. Ch. 3. Not re-checked.
* Joubert, J. F. (2022). "Meta-Labeling: Theory and Framework." *Journal of Financial Data Science* 4(3),
  31–44. Abstract.
* Meyer, M., Barziy, I., Joubert, J. F. (2023). "Meta-Labeling: Calibration and Position Sizing." *Journal
  of Financial Data Science* 5(2), 23–40. Abstract.
* This repository: `research/ml/`, [ml_plan.md](../ml_plan.md).
