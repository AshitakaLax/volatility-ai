# The algorithm page format

Every page in `docs/algorithms/` (and `concepts/`) is built like a skill. A small YAML
frontmatter block says what the algorithm is and when to use it. A markdown body holds the
depth. An agent scanning the catalog reads only frontmatter, through `INDEX.md`, `query` or
grep. An agent working on one algorithm reads the body. Both must be right.

## Contents

1. Frontmatter fields: how to decide each
2. Writing the description
3. The body template, and converting an old page
4. A worked example
5. Checks

## 1. Frontmatter fields

The vocabulary for every enumerated field is in `docs/algorithms/schema.yaml`; the
validator rejects anything else. Write each list as a one-line flow list
(`roles: [entry_gate, sizer]`) so `grep -l "roles:.*entry_gate"` finds it.

| Field | How to decide it |
|---|---|
| `name` | The file's slug. Never changes once a page exists: ledger, README and INDEX link it. |
| `title` | The algorithm's name as the ledger gives it. |
| `description` | See section 2. |
| `kind` | `algorithm` for one specific rule. `concept` for a description shared by many of the ranked list's title-generated rows (`concepts/`). |
| `id` | The ledger ID: `RK<rank>` for the ranked list's ranks 1-425; `X<n>`, `C-…` for the ledger's other entries. Omit it for concepts. |
| `rank` | The ranked list's Potential Effectiveness Rank (ledger §8C; 1 = strongest). For a concept, its best-ranked member. |
| `family` | The ranked list's Algorithm Family, or for a concept its task. |
| `roles` | Every way it can act on a book (schema `roles`), most natural first. A breakout rule is a `signal`. Used to pause buys it is also an `entry_gate`. Roles describe the algorithm, not only how this project uses it. |
| `inputs` | Every input structure the rule needs, required ones first (schema `inputs`). Optional enhancements go in the body's input table, not here. |
| `timeframe` | The cadence it decides on. A monthly-rebalanced factor is `monthly` even if its data is daily. |
| `asset_classes` | Where it can work: published, measured or mechanism. Not only where the owner's rules allow it. |
| `project_fit` | The verdict under the owner's rules (ledger §1) for its most usable form: `in_use`, `worth_testing` (fits, has evidence, unmeasured here), `candidate` (fits in some form, evidence thin or untested), `reference_only`, `not_useful`, `out_of_scope` (needs excluded instruments or exits as published), `rejected` (argued or measured against). |
| `implemented` | Exactly `implementation_status.csv`'s status: `yes`, `partial`, `research`, `no`. Quote it (`"yes"`): unquoted yes/no are YAML booleans. |
| `strategy_ids` | What a user selects to run it: `rk<N>_<signal>` strategy ids, `book:<allocator>` for `tools/portfolio_book.py --allocator <allocator>`. |
| `code` | `module:qualname` or `tools/x.py` references, as the status CSV cites them. |
| `related` | Ledger IDs of equivalent and related algorithms, from step 0. |
| `evidence` | `strong` (several studies, out of sample), `published` (at least one evaluation), `thin` (a reference that could not be read), `none` (nothing found). |
| `influence_tier` | `unrated` until an evaluation; then the judge's tier. `invalid` if the evaluation failed its causality audit or lacked data. |
| `influence_score` | The scorecard's `skill_score` (-100 to 100), else `null`. |
| `evaluated` | The evaluation's date, quoted, else `null`. |
| `doc_status` | `migrated` (mechanical metadata, unverified), `researched` (every field checked, body on the template), `evaluated` (researched plus an evaluation with a judge verdict). |
| `updated` | Today, quoted (`"2026-12-02"`), whenever the frontmatter changes. |

## 2. Writing the description

It is the field that decides whether an agent opens the page, so write it the way a
skill's description is written. Say what the rule does, then when to reach for it, then
its key requirement or limit, in at most about 80 words, in plain sentences. Name the
inputs and assets only when they narrow where it applies.

Good:

> Long while the asset's trailing 12-month return beats T-bills, cash otherwise
> (Antonacci's absolute momentum, the long-or-cash form of TSMOM). Use as a slow
> re-entry permission on top of a volatility regime, not as the exit for a leveraged
> grid: a 12-month signal turns late, and the published edge comes mostly from
> volatility scaling and the short side. Needs daily closes and a T-bill series.

Weak:

> Time-series momentum strategy based on past returns. (Says nothing about use or limits.)

> Moskowitz, Ooi and Pedersen (2012) document significant time series momentum in
> equity index, currency, commodity, and bond futures for each of the 58 liquid
> instruments we consider... (An abstract, not a description.)

## 3. The body template

`assets/algorithm_template.md` is the target. Its sections, in order:

1. At a glance
2. The rule (as published, then variants)
3. Input structures (table)
4. How it influences the outcome
5. Ways to use it (table)
6. Asset compatibility (table)
7. Evidence: for, against, and what this repository has measured
8. Evaluation
9. Influence ranking
10. Failure modes
11. Related and equivalent algorithms
12. Open questions
13. References

### Converting an existing page

The pages researched in October 2026 use an older layout. Move their content; do not
delete it:

| Old heading or table row | Goes to |
|---|---|
| Header table (Family, ranks, Fit, Implemented, Related) | frontmatter (`family`, `rank`, `project_fit`, `implemented`, `related`); delete the table |
| "In one paragraph" | "At a glance" (extend it with inputs, assets and verdict), and the seed of `description` |
| "The rule", "As published", "Variants worth knowing" | "The rule" |
| "Evidence for" | "Evidence → For" |
| "Evidence against, and what it means here" | "Evidence → Against" |
| "What this repository has already measured" | "Evidence → What this repository has measured" |
| "Fit with volatility-ai" constraint table | "Ways to use it" (Owner's rules column) and "Asset compatibility" |
| "How to test it here" | "Evaluation" (as the plan, until step 7 replaces it with results) |
| "Failure modes", "Open questions", "References" | the same headings |
| "Useful for volatility-ai" verdict (ranks 101-199) | `project_fit`, and one sentence in "At a glance" |

Keep the byline (ledger ID, rank, research date) and add "revised <today>". Keep the
"Full texts could not be opened…" note on references when it still applies.

## 4. A worked example (frontmatter only)

```yaml
---
name: 10-month-moving-average-risk-filter
title: 10-Month Moving-Average Risk Filter
description: >-
  Hold the asset while its month-end close is above its 10-month simple moving average,
  T-bills otherwise (Faber's tactical asset allocation filter). Use as a slow long-or-cash
  regime on an unleveraged index or as a re-entry permission for a leveraged grid; it
  sidesteps long bear markets, whipsaws in sideways years, and turns late in fast crashes.
  Needs only monthly closes.
kind: algorithm
id: RK17
rank: 17
family: Trend / allocation
roles: [regime_filter, signal]
inputs: [ohlcv_daily, risk_free_rate]
timeframe: monthly
asset_classes: [index_etfs, leveraged_etfs, sector_etfs, bond_etfs, commodity_etfs]
project_fit: worth_testing
implemented: "yes"
strategy_ids: []
code: [research.strategies.trend_regimes:sma_risk_on]
related: [V16, RK1, RK62]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-02"
---
```

(Illustrative: check each value against the page, the status CSV and the code before
writing it.)

## 5. Checks

```bash
python tools/algorithm_index.py validate    # every page against schema.yaml
python tools/algorithm_index.py build       # regenerate INDEX.md
python tools/algorithm_index.py show RK17   # how the frontmatter reads back
```

`tools/tests/test_algorithm_index.py` fails CI on an invalid page or a stale
`INDEX.md`, so run `build` after every frontmatter change.
