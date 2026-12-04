# Search playbook

## Contents

1. From a question to queries
2. Three passes
3. Reading a paper
4. Red flags in published backtests
5. When to stop
6. The search log

## 1. From a question to queries

Break the batch's question into the **task** (what the rule must decide: exit timing,
position size, when to hold leverage), the **setting** (long-only, ETFs, leveraged ETFs,
daily or intraday, corrections) and the **evidence words** that find tested work
(out-of-sample, replication, transaction costs, robustness). Combine one or two of each.

Example, for "exits for a long-only leveraged-ETF grid that cut drawdown in corrections":

- `profit-taking rule out-of-sample equity index`
- `trailing stop momentum strategy drawdown evidence`
- `leveraged ETF holding period volatility decay rebalancing`
- `time-series momentum exit rule crash` and `momentum crashes managing`
- `survey stop-loss rules performance` (a survey finds the rest)

Use WebSearch's standard mode first; switch to extended for niche, very recent or
hard-to-find topics. Vary vocabulary: academic papers say "time-series momentum" where
practitioners say "trend following"; "volatility-managed" where they say "risk targeting".

## 2. Three passes

1. **Map.** Search for surveys and reviews of the task ("survey", "review", "literature",
   "a century of evidence"). One good survey lists the defining papers, their replications
   and their critics.
2. **Define.** For each candidate, find the defining source: the paper that states the
   rule and tests it. Practitioner pages usually cite it; follow the citation.
3. **Challenge.** For each candidate still standing:
   - replication: `"<name>" replication`, `"<name>" out-of-sample`, `"<name>" international`;
   - critique: `"<name>" transaction costs`, `"<name>" data snooping`, `"<name>" fails`,
     `revisiting "<name>"`;
   - forward citations through OpenAlex or Semantic Scholar (`sources.md` section 2), most
     cited first; titles with *revisit*, *reexamine*, *illusory*, *puzzle*, *does not*,
     *after costs* are the critiques.

Snowball in both directions: backward through the defining paper's references (what it
builds on), forward through citations (what tested it since).

## 3. Reading a paper

Extract these, which the brief needs and practitioner write-ups most often leave out:

| Item | Why it matters here |
|---|---|
| The rule: formula, every parameter, published defaults | algo-research and the evaluation start from the published default |
| When it decides and when it acts (close of t, open of t+1, next close) | same-bar execution is the lookahead both of this ledger's measurement caveats came from |
| The data: instruments, universe, frequency, period, total return or price | decides the asset classes and inputs, and whether results include 2008, 2020, 2022 |
| Long/short legs and leverage | decides the long-only form and whether the edge lives in the short leg |
| Costs and turnover | small edges vanish after costs; intraday ones first |
| Out-of-sample design | in-sample only means `thin` at best |
| Headline numbers, with their period | the brief quotes them with the period, never alone |
| Drawdown and crash behaviour | the project's objective weighs corrections and 2022 as much as CAGR |

## 4. Red flags in published backtests

- Executes at the same close the signal was computed from.
- Parameters, normalisation or thresholds chosen on the full sample.
- A universe of today's index members (survivorship).
- Fundamentals or macro series as revised, not as first published.
- Many variants tried, the best reported, no correction for multiple testing.
- No costs, or costs far below the turnover's reality.
- A sample ending before 2020 for a rule that claims crash protection.

Note each flag in the brief's Evidence section; they are what algo-research's causality
audit and evaluation will have to work around.

## 5. When to stop

- **Saturation:** two consecutive queries return only entries the catalog holds or papers
  already seen.
- **Budget:** a Scout batch screens 10-20 candidates and briefs the best few; a Lead batch
  stops once the lead and its close variants are triaged.
- Depth beats breadth: one candidate with its replication and critique found is worth more
  than five with only their defining papers.

## 6. The search log

Every query goes in the batch README's log as it runs:

| Date | Source | Query | Looked at | Kept |
|---|---|---|---|---|
| 2026-12-04 | WebSearch | `trailing stop momentum strategy drawdown evidence` | 8 results, 3 abstracts | one defining paper (lead) |
| 2026-12-04 | OpenAlex `cites:W…` | forward citations of that paper, top 25 | 25 titles, 2 abstracts | one critique |

The next batch reads it to avoid repeating the same ground, and a reviewer reads it to see
how thorough the search was.
