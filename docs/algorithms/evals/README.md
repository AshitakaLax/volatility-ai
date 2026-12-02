# Isolated evaluations (screens)

One folder per evaluated algorithm, named by its page's slug, written by the
`algo-research` skill (`.claude/skills/algo-research/`). Each is a screen in the sense
of [docs/research](../../research/README.md#measuring): one rule on daily bars against an
exposure-matched null, to decide whether the algorithm deserves a study. Every algorithm page whose
`influence_tier` is not `unrated` has one: the validator
(`tools/algorithm_index.py validate`) checks for its `scorecard.json`.

| File | Written by | Holds |
|---|---|---|
| `README.md` | the researcher, before the first run | the pre-registration: the form tested, the adapter, parameter sets (published default first), asset spread, data sources, what would change the verdict |
| `signal.py` | the researcher | the adapter: `signal(bars, **params)` or `allocate(closes, **params)`, returning the exposure decided at each close; imports the repository's implementation where one exists |
| `run.json` | `tools/algo_eval.py run` | the exact command, settings, data fingerprints (sha256, rows, window), commit and date |
| `causality.json` | the same | the truncation audit per asset |
| `metrics.json` | the same | per parameter set and asset: strategy, buy-and-hold, null distribution and percentile, halves, correction windows |
| `scorecard.json` | the same (or `score`) | the aggregate over core assets and the suggested tier |
| `report.md` | the same | the tables, for a reader |
| `judge.json`, `judge.md` | the judge subagent | the final tier (at most one step from the suggestion), validity concerns, and why |
| `engine.md` | the researcher, when the warehouse is available | the engine-layer A/B on the grid itself |

Bars and other data are never committed here: `run.json`'s fingerprints identify them.
Re-running overwrites a folder; git history keeps the previous evaluation.
