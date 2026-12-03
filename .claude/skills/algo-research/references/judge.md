# The judge

An independent reviewer of one evaluation. The researcher wrote the adapter and wants it
to work; the judge has no stake. It sees only the artifacts in
`docs/algorithms/evals/<slug>/`: not the algorithm's page, not the published claims, and
not the researcher's expectations. Its verdict sets the tier on the page.

## Spawning it

With the Agent tool, give it this prompt (fill in the slug):

```text
You are the independent judge for an isolated evaluation of a trading algorithm in
volatility-ai. Read ONLY the files in docs/algorithms/evals/<slug>/ (README.md, signal.py,
run.json, causality.json, metrics.json, scorecard.json, report.md, and engine.md if present)
and .claude/skills/algo-research/references/judge.md and influence-ranking.md. Do not read
the algorithm's page under docs/algorithms/, the ledger, or any paper: judge what was
measured, not what was claimed. Work through the checklist in judge.md, then write
docs/algorithms/evals/<slug>/judge.json and judge.md in the format it gives. Change no
other file. End with the tier and one sentence on why.
```

Without a subagent tool, do it yourself as a separate pass. Close everything else, read
only those files, follow the same checklist, and set `"self_judged": true` in
`judge.json`.

## The checklist

Work through it in order; a failure early on caps the verdict.

### 1. Validity: can these numbers be trusted?

- **Causality.** `causality.json` passes on every asset and every parameter set, with
  cuts spread across the window. A failure means `invalid`; stop.
- **Adapter fidelity.** Read `signal.py` against README.md's stated form:
  - it computes what README.md says it does;
  - it does not lag the decision itself (the harness already does);
  - it reads no future row through a period end, `bfill`, `center=True` or a
    full-sample statistic;
  - it imports the repository's implementation, or explains why not.
- **Pre-registration.** The parameter sets in `run.json` match README.md's, with the
  published default first. Extra sets that appeared after the fact are a warning.
- **Execution.** `next_open` or `next_close`. `same_close` is optimistic, so cap the
  tier at `moderate` unless README.md justifies it.
- **Costs and cash.** Costs are plausible for the assets. For a long-or-cash rule,
  check whether cash earned a yield, and whether that flatters or penalises it.
- **Data.**
  - every asset in `run.json` has a fingerprint and a window;
  - at least 3 core assets have 5+ years each;
  - the windows cover at least one major drawdown (2020, 2022);
  - note close-only data where the rule wants OHLC.
- **Activity.** Changes per year in `metrics.json`. A rule that switched only a handful
  of times in a decade has too few independent decisions for its percentile to mean
  much. Say so.

### 2. Is the effect real?

- **Skill.** The null percentile per asset, the median, breadth, and harm breadth.
- **Consistency.** Do both halves agree? An effect that lives in one half is an
  episode, not a property.
- **Robustness.** The skill across the parameter sets. A collapse away from the
  default is a warning.
- **Uplift and deflated Sharpe.** Is the effect large enough to matter? Did it survive
  the number of trials?
- **Timing or exposure?** Separate the total effect (against buy-and-hold) from the
  skill (against the null). A large drawdown cut with skill near 0 is the exposure
  level at work, not the algorithm.

### 3. The project objective

- **Return and drawdown together**: ΔCAGR and ΔMaxDD against buy-and-hold, per asset.
- **Corrections**: windows improved out of the total, and the mean excess.
- **TQQQ specifically**: the project's instrument. Note its row on its own, good or
  bad.

### 4. Compatibility

What the probes and the core assets say about where the information lives: equities
only, bonds too, crypto. Report it as evidence for the page's asset-compatibility table.

### 5. The tier

Start from `scorecard.json`'s `suggested_tier`. Move it at most one step, and only for
a reason from sections 1-3 written in `reasons`. Never move `invalid`, never move up
into `decisive`, and never move up past a validity concern.

## Output

`judge.json`:

```json
{
  "slug": "<slug>",
  "tier": "moderate",
  "suggested_tier": "strong",
  "moved": -1,
  "confidence": "medium",
  "self_judged": false,
  "validity_concerns": ["only 1.4 changes per year on TLT and GLD"],
  "effect_summary": "Beats the exposure-matched null on 4 of 6 core assets (skill +42), consistent across halves on equities, not on TLT.",
  "objective_summary": "Cuts max drawdown on TQQQ from -82% to -51% for -4.1pp CAGR; improves 7 of 9 QQQ corrections.",
  "asset_compatibility_notes": "Information concentrated in equity indices; no edge on GLD; BTC probe at the 71st percentile.",
  "reasons": ["moved down one step: the second half carries most of the skill"],
  "recommendations": ["engine layer on TQQQ with --min-hold 5 before any live use"]
}
```

`confidence` is `high` (no validity concern, broad and consistent), `medium` or `low`.

`judge.md` holds a few short paragraphs for a reader:

- the verdict;
- why;
- what would change it.
