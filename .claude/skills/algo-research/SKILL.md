---
name: algo-research
description: >-
  Research, document, evaluate and rank one trading algorithm in volatility-ai's catalog
  (docs/algorithms/, ledger IDs like RK44): map every input structure it decides on and
  check whether this repo has that data (asking the user how to obtain what is missing),
  explain how it influences the outcome and the ways it can be used here, identify the
  asset classes it works on, rewrite its page in the skill-like format (YAML frontmatter
  + markdown), run causal isolated evaluations across a spread of assets with a stats
  referee and an independent judge, and assign an influence tier for the leaderboard.
  Also answers catalog lookups ("which algorithms need VIX data, work on crypto, or can
  gate the grid's buys?"). Use it whenever someone wants to research, document, test,
  evaluate, compare, rank or look up a trading algorithm, strategy, indicator, signal,
  regime filter, sizer, exit or allocator, or improve a page under docs/algorithms --
  even if they never say "algo-research".
---

# Algorithm research

One algorithm at a time: understand it, write its page so the next agent grasps it in a
minute, screen how much it actually matters, and rank it. Where things live:

- **`docs/research/README.md`**: read it first. It holds the owner's brief, how studies
  measure, the algorithms built so far, the measured lessons and every study.
- **`docs/algorithm_ledger.md`**: every published algorithm considered, with its
  verdict.
- **`docs/algorithms/`**: the ledger's in-scope entries in long form (about 150
  algorithm pages and 29 concept pages). Each page opens with YAML frontmatter whose
  vocabulary is `docs/algorithms/schema.yaml`, and the pages are indexed by
  `docs/algorithms/INDEX.md` (generated).

Two tools do the mechanical work:

- `tools/algorithm_index.py`: `show`, `query`, `related`, `inputs`, `validate`, `build`
- `tools/algo_eval.py`: `run`, `audit`, `score` (the isolated evaluation)

Use `.venv/bin/python` if it exists, else `python3`.

## Pick the mode

| The user wants | Mode | Ends with |
|---|---|---|
| A question about the catalog: which algorithms need X, work on Y, play role Z, rank highest | **Lookup** (below) | an answer citing pages; nothing written |
| One algorithm understood and documented | **Research**: steps 0-6 | `doc_status: researched` |
| Its impact measured and ranked | **Evaluate**: steps 7-9, after research | `doc_status: evaluated`, a tier on the leaderboard |

"Research X" with no qualifier means research **and** evaluate: the point of the work is
knowing how much the algorithm matters, not only what it is. If the evaluation's data is
missing, finish the research, ask for the data (step 1), and say the evaluation is
pending.

The evaluation here is a **screen**: one rule, isolated, on daily bars, against an
exposure-matched null. It decides which algorithms deserve a **study**. A study is the
real engine measurement that `docs/research/README.md` ("Starting a study",
"Measuring") describes, written up from `docs/research/TEMPLATE.md`. Say which of the
two a number came from.

## Ground rules, and why

- **The owner's rules decide fit, not compatibility.** They are in
  `docs/research/README.md`, "The brief", and the ledger's §1:
  - long stocks and ETFs only, leveraged long ETFs included;
  - no shorts, options, futures, inverse or volatility ETFs;
  - a lot sells below cost only through a regime exit (`lots_to_liquidate` +
    `execution.allow_signal_exit`);
  - the objective is better return for the drawdown taken, with QQQ corrections and
    2022 counting as much as CAGR.

  Document where an algorithm works in general (asset classes, roles), then say what
  survives the rules (project fit). An algorithm out of scope today may not be tomorrow
  (`engine/roadmap.md` items 10-15).
- **A page is for an entry a study could build.** `docs/algorithms/` keeps only in-scope
  entries; out-of-scope ones keep their verdict in the ledger alone
  (`docs/algorithms/README.md`, "Adding a page").
- **Causality before any number.** Both measurement caveats in the ledger (§1) were
  silent lookahead. Every evaluation runs the causality audit; a failure means the
  number is invalid, not merely worse. Never weaken the audit to pass it: fix the
  adapter.
- **Data acquisition is the user's call.** Fetching contacts outside services, can need
  credentials or a licence, and changes what the result rests on. Check what is here
  first; when something is missing, ask how to obtain it with concrete options (step 1),
  and never fabricate or silently substitute data.
- **Say what was checked.** The existing pages distinguish "abstract", "full text",
  "publisher summary", "not re-checked". Keep that honesty, never invent a DOI, a number
  or a finding, and keep published evidence separate from measurements made here.
- **Keep the research that exists.** Most pages hold real work (evidence, failure modes,
  repo measurements). Restructure it into the template; do not discard it.
- **Research does not touch the trading path.** No edits to `engine/`, live configs or
  registered strategies as part of research. Evaluation code lives in
  `docs/algorithms/evals/<slug>/` as an adapter that imports repository code.

## Lookup mode

Answer from the frontmatter instead of reading 800 pages:

```bash
python tools/algorithm_index.py query --role entry_gate --input vix_family
python tools/algorithm_index.py query --asset leveraged_etfs index_etfs --in-scope --available
python tools/algorithm_index.py query --fit worth_testing candidate --tier unrated --limit 20
python tools/algorithm_index.py query --text "breakout|channel" --kind algorithm --json
python tools/algorithm_index.py show RK44
```

Filters combine (AND); values within one filter are alternatives (OR). `--in-scope`
keeps pages with an asset class the owner's rules allow; `--available` keeps pages
whose every input the repository holds or can fetch. The leaderboard is the top of
`INDEX.md`.

Two cautions. A `doc_status: migrated` page's roles, inputs, timeframe and asset
classes were keyword-guessed from the CSV import: before asserting one of them, open
the page and confirm it, or say the answer rests on migrated metadata. And
`leveraged_etfs` appears only where a source names leveraged funds: an algorithm that
works on `index_etfs` usually applies to TQQQ too, with the volatility drag and the
deeper drawdowns that `references/asset-classes.md` describes.

## Research workflow

### Step 0: Locate it, and check it is not already covered

```bash
python tools/algorithm_index.py show <RK id | slug | title words>
python tools/algorithm_index.py related <RK id | slug>
```

Read the page, its row in `docs/algorithms/implementation_status.csv`, and the code its
`code` field cites. Check what is already known: "What has been learned" and "Every
study" in `docs/research/README.md`, the ledger's §2 summary and the algorithm's own
entry. An idea already ruled out needs a reason it would come out differently this
time. Then read the frontmatter and summaries of the top `related` candidates and
decide which each is:

- **equivalent**: the same rule under another name or parameterisation (any linear
  filter of past prices is a weighted sum of time-series momentum signals, so a
  moving-average crossover is a TSMOM variant; Levine & Pedersen 2016);
- **variant**: same family, different form or role;
- **distinct**.

Record equivalents and variants in `related` and in the page's "Related and equivalent
algorithms" section. If the algorithm is equivalent to one already *evaluated*, say so
and reuse that evaluation rather than repeating it, unless the user asks otherwise.

An algorithm with no page:

- **Out of scope** under the brief: record it, with its verdict and reason, in the
  ledger only.
- **In scope**: give it a page from `assets/algorithm_template.md` (slug = the
  lowercase title with non-alphanumerics as hyphens). Then link it from its ledger
  entry and the README's table, add its `implementation_status.csv` row if it has
  code, and register its ID in `research/catalog/registry.py`.

A candidate found outside the repository by the `algo-discovery` skill arrives with a
brief: its ledger entry (`D<n>`, §8D) links
`docs/algorithms/discovery/<batch>/<slug>.md`. The brief already holds the ledger ID
and registry entry, the page slug, the rule as published, the allowed form, every input
with its availability, the evidence with what was read, the duplicate check and an
evaluation sketch. Start from it: verify its claims rather than search again, and use
its slug for the page. When the page exists, set the brief's `status: researched` and
add `page: <slug>.md`.

### Step 1: Input structures, and whether they are here

List everything the algorithm could decide on: each variable in its formula, what the
defining paper's data section uses, what each variant adds, and what execution, sizing
and risk need (quotes for a limit order, volatility for a size, the book's own lots for
a drawdown rule). Map each to a key in `schema.yaml` `inputs`. If nothing fits, add a
key there with `label`, `repo`, `where`, `check`, `obtain` and `pit`, and say so.
`references/input-structures.md` covers enumeration, point-in-time rules and common
leaks.

Then check this checkout, with the symbols you intend to evaluate:

```bash
python tools/algorithm_index.py inputs ohlcv_daily vix_term_structure --symbols TQQQ QQQ SPY
```

`present` is ready. For anything `absent`, `partial`, `needs_symbols` or `ask_user`,
**ask the user how to obtain it before fetching anything**. Use AskUserQuestion when you
have it. Build the options from the report's `obtain` and `roadmap` lines. Typical
options are:

- run the repository's fetcher for a free public source;
- Alpaca via `cli.py fetch-data` (needs credentials);
- a CSV the user already has (ask for the path and its columns);
- a reduced variant that needs only what is here;
- document now and evaluate later.

In a non-interactive run, stop before the evaluation and end your answer with the
question and its options. Record the decision in the page's input table.

### Step 2: How it influences the outcome

Say which channel it acts through. These are its `roles`: signal, regime filter, entry
gate, sizer, entry level, exit rule, allocator, risk overlay, forecaster, execution,
relative value, market making or options structure. Then say what that does to the
result:

- **Exposure timing**: when the book is in or out.
- **Size**: how much each position is.
- **Entry price**: where buys trigger.
- **Exit timing**: when lots are sold.
- **Cross-asset weights**: how capital splits across assets.
- **Cost**: execution quality.

Then the direction of each effect on return, on drawdown and on turnover, the regimes
where it helps and where it hurts, and how it interacts with the grid and the no-loss
guard. A gate never sells, so it shapes inventory. A regime exit realises losses. A
sizer scales inventory into a decline. `references/roles-and-utilization.md` has the
mechanics for each role.

### Step 3: Ways it could be used

Enumerate the realistic ways to use it, standalone and as a component. For each, give
how to run it here (a `strategy_ids` entry such as `rk55_adx`, a `tools/` command, a
config field), whether the owner's rules allow it, and what is missing if it cannot run
yet. The usual set is:

- **Standalone**: a long-or-cash signal.
- **Regime filter**: for the champion grid.
- **Buy gate**: `rk<N>_<signal>` on `hf_entry_gated`.
- **Sizer**.
- **Buy policy**: in the buy × sell composition.
- **Allocator**: in `tools/portfolio_book.py`.
- **Ensemble or meta-label feature**.
- **Input to another algorithm**.

### Step 4: Asset compatibility

Classify it against `schema.yaml` `asset_classes`, and give a basis for each class:
**published** (tested there: cite it), **measured** (this repository's evaluation,
including probes), or **mechanism** (reasoned from what the algorithm needs: trend
persistence, mean reversion, carry, cross-sectional breadth, shorting, 24/7 trading,
futures roll, options). Mark each class in or out of scope. See
`references/asset-classes.md`.

### Step 5: References

Find the defining source, the strongest replication and the strongest critique. Search
the web when you can. Cite each with what was actually read. Where nothing could be
found, say so plainly ("no published evaluation found by two searches") and set
`evidence` accordingly. Link the repository's own measurements (ledger IDs, experiment
names, `docs/research/` logs) separately from published ones.

### Step 6: Write the page

Rewrite the page from `assets/algorithm_template.md`. `references/doc-format.md` gives
each frontmatter field's rule, the mapping from the old headings, and an example. The
description matters most: it is what an agent reads to decide whether to open the page.
Write it like a skill description: what the rule does, then when to reach for it, then
its key requirement or limit, in 80 words or fewer.

Set `doc_status: researched` and `updated` to today. If the implementation changed,
change `implemented` and `implementation_status.csv` together: the validator holds them
equal. Then:

```bash
python tools/algorithm_index.py validate && python tools/algorithm_index.py build
```

## Evaluation workflow

### Step 7: Isolated evaluation

Read `references/evaluation-protocol.md` before the first run. In short:

1. **Choose the form to test.** Use the one the owner's rules allow (often the
   long-or-cash variant of a long/short rule), in `exposure` mode (one asset at a time)
   or `allocator` mode (one portfolio across the spread).
2. **Write the adapter.** It goes in `docs/algorithms/evals/<slug>/signal.py`: a
   function returning the exposure decided at each session's close from data up to that
   close. Import the repository's implementation where one exists rather than
   re-deriving the rule.
3. **Pre-register.** Write `evals/<slug>/README.md` before running: the form, the
   parameter sets (published default first, at most three alternatives, chosen before
   seeing any result), the asset spread and the data source. Tuning on the evaluation
   is what deflated Sharpe exists to punish.
4. **Use the asset spread.** Core: TQQQ QQQ SPY IWM TLT GLD AAPL, plus extras the
   algorithm's classes call for. Pass out-of-scope classes as `--probes` (BTC-USD for
   crypto): they show compatibility and never decide the tier.
5. **Run it:**

   ```bash
   python tools/algo_eval.py run --signal docs/algorithms/evals/<slug>/signal.py:signal \
       --assets TQQQ QQQ SPY IWM TLT GLD AAPL --probes BTC-USD --bars data/external \
       --params lookback=200 --params lookback=150 --out docs/algorithms/evals/<slug>
   ```

6. **If the causality audit fails,** the adapter is reading the future: fix it and
   re-run. Record what was wrong.
7. **Propose a study when the screen earns one,** and run it only if the user agrees.
   The bar is a tier of moderate or better, or a clear effect on TQQQ. A study needs the
   warehouse's minute bars and the real engine. It is a study in
   `docs/research/<study>.md` from `docs/research/TEMPLATE.md`, measured as that
   README's "Measuring" says; see the protocol's engine section. Link it from
   `evals/<slug>/README.md` and the page.

The run writes `run.json`, `causality.json`, `metrics.json`, `scorecard.json` and
`report.md`. Commit these text artifacts. Never commit the bars: the fingerprints in
`run.json` identify the data.

### Step 8: The judge

Spawn a judge subagent with the prompt in `references/judge.md`, giving it only the
`evals/<slug>/` folder. It does not get the page's claims or your expectations: an
evaluator who wrote the adapter wants it to work. It writes `judge.json` and `judge.md`
and may move the suggested tier one step, in writing. Without a subagent tool, do the
judging as a separate pass that reads only the artifacts, and set `"self_judged": true`.

### Step 9: Rank and record

Set the frontmatter fields:

- `influence_tier`: the judge's tier.
- `influence_score`: the scorecard's `skill_score`.
- `evaluated`: today's date.
- `doc_status`: `evaluated`.

Fill the page's Evaluation and Influence ranking sections with the numbers, the judge's
summary and a link to `evals/<slug>/`. Then `python tools/algorithm_index.py build`:
the leaderboard at the top of `INDEX.md` updates. `references/influence-ranking.md`
defines the tiers and what "influence" means here: timing skill against an
exposure-matched null on the project objective, with the total effect against
buy-and-hold beside it. The tier ranks screened influence. When a study measures the
algorithm, the study's result is the one to quote, and the page says so.

## Before you finish

```bash
python tools/algorithm_index.py build --check
.venv/bin/python -m pytest -q tools/tests/test_algorithm_index.py tools/tests/test_algo_eval.py
```

Then tell the user, briefly:

- **The algorithm**: what it is, in one sentence.
- **Inputs**: which it needs, which are missing, and the question you asked about them.
- **Influence**: how it influences the outcome, and its best use here.
- **Assets**: which asset classes it fits, with the basis for each.
- **Ranking**: the tier and skill score with the two or three numbers that justify
  them, and the judge's main caveat.
- **Files**: which files changed.

If the evaluation is pending, say exactly what blocks it.

## Reference files

| File | Read it when |
|---|---|
| `references/doc-format.md` | writing or converting a page (fields, template, old-heading mapping, example) |
| `references/input-structures.md` | step 1: enumerating inputs, point-in-time rules, asking for data |
| `references/roles-and-utilization.md` | steps 2-3: how each role acts on the book and where it plugs in |
| `references/asset-classes.md` | step 4 and choosing the evaluation spread |
| `references/evaluation-protocol.md` | step 7: adapters, parameters, spread, execution, engine layer |
| `references/judge.md` | step 8: the judge's prompt, checklist and output |
| `references/influence-ranking.md` | step 9 and reading a scorecard: tiers, thresholds, leaderboard |
| `assets/algorithm_template.md` | step 6: the page template |
