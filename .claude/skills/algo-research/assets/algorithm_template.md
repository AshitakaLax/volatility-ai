---
name: <slug: the file name without .md>
title: <Display Name (ABBREVIATION)>
description: >-
  <What the rule does, in one sentence.> <When to reach for it: the role it plays and the
  situation it suits.> <Its key requirement or limit: inputs, assets, or the rule it breaks.>
  At most ~80 words.
kind: algorithm
id: <RK<n> or another ledger ID; delete the line if it has none>
rank: <its rank in the ledger's ranked list, §8C; delete if none>
family: <the ranked list's Algorithm Family>
roles: [<roles from schema.yaml>]
inputs: [<input keys from schema.yaml>]
timeframe: <tick | intraday | daily | weekly | monthly | event>
asset_classes: [<asset classes from schema.yaml>]
project_fit: <in_use | worth_testing | candidate | reference_only | not_useful | out_of_scope | rejected>
implemented: "<yes | partial | research | no>, as implementation_status.csv says"
strategy_ids: [<rk<N>_<signal>, book:<allocator>, or empty>]
code: [<module:qualname or tools/x.py references>]
related: [<ledger IDs of related and equivalent algorithms>]
evidence: <strong | published | thin | none>
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "<YYYY-MM-DD>"
---
# <Display Name (ABBREVIATION)>

**Ledger ID <id>** · rank <n> of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched <first research date> · revised <today>

## At a glance

<One paragraph a busy agent can stop after: the rule in plain words, the role it plays,
what it needs, where it works, what the evidence says, what this repository measured, and
the verdict for this project. Name the single most important caveat.>

## The rule

### As published (<Author, Year>)

<The rule precisely enough to implement: the signal's formula, its parameters and their
published defaults, when it decides (at which bar's close), when it acts, and how a
decision becomes a position. Pseudocode or the repository's code, abridged.>

### Variants

| Variant | What changes | Source |
|---|---|---|
| <name> | <the difference> | <citation> |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| <Daily closes> | `ohlcv_daily` | <the signal> | <known after the close; act next session> | <present / absent / file only / missing> | <command, or the user's answer from step 1> |

<What the algorithm can still do without each optional input, and what the user said about
data that was missing.>

## How it influences the outcome

<The channel (its roles), what it changes in the book (exposure timing, size, entry price,
exit timing, weights, cost), the direction of the effect on return, drawdown and turnover,
the regimes where it helps and hurts, and how it interacts with the grid and the no-loss
guard.>

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| <Long-or-cash regime on TQQQ> | <`--regime x` on tools/leverage_stepdown.py> | <allowed / excluded: why> | <built / not built / blocked by roadmap §n> |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | <yes / partly / no> | <published (cite) / measured (evals) / mechanism> | <in or out of scope> |

## Evidence

### For

* **<Author (Year)>**, <venue>: <the finding, with the numbers that matter>. (<what was
  checked: abstract, full text, summary>)

### Against, and what it means here

* **<Author (Year)>**: <the finding>. *For this project:* <the consequence>.

### What this repository has measured

* <Ledger ID / experiment: the measurement, with its caveats (lookahead, intrabar
  booking).>

## Evaluation

<Filled in step 9: the form tested, the asset spread, the data window, the scorecard's
headline numbers (skill score, breadth, ΔCalmar and ΔMaxDD against buy-and-hold,
corrections improved), the judge's verdict and main caveat, and a link to
[evals/<slug>/](evals/<slug>/). Before an evaluation: "Not evaluated yet", and what
blocks it.>

## Influence ranking

<The tier, the skill score, and two or three sentences on why, from the judge. Or
"unrated".>

## Failure modes

1. **<Name>.** <How it fails, and when.>

## Related and equivalent algorithms

* <[Page](page.md)> (<ID>): <equivalent / variant / distinct, and the relationship.>

## Open questions

* <What would change the verdict, and how to test it.>

## References

Each item says what was checked.

* <Author, A. (Year). "Title." *Venue* volume(issue), pages. <https://doi.org/...>.
  Abstract / full text / summary.>
