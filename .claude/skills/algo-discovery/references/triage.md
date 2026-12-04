# Triage

Work through the questions in order; the first decisive answer sets the outcome.

## Contents

1. Is it a rule?
2. Is it already here?
3. Does a form survive the owner's rules?
4. How strong is the evidence?
5. Could it matter here?
6. Is the data here?
7. Outcomes, fit and ledger marks

## 1. Is it a rule?

A rule maps inputs to a decision to a position, precisely enough to implement: a formula,
parameters, a decision time. Platforms, frameworks ("use AI to trade"), vendor black boxes
and buzzwords are not rules. **Dropped**, with the reason in the log.

## 2. Is it already here?

Run `scripts/discovery.py dedupe` with the name, its synonyms and the authors, then read
the closest hits' entries or pages. Classify:

| Relationship | Test | Outcome |
|---|---|---|
| **Equivalent** | the same rule under another name or parameterisation | evidence for the existing entry |
| **Variant** | same family, different form | new ID only if it changes the channel (role) or the inputs; otherwise evidence for the existing entry |
| **Distinct** | a different rule | continue |

Equivalences that recur (check the cited entry first):

| A "new" rule that is... | Is mostly | Existing entry |
|---|---|---|
| a moving-average crossover, price above an MA, a channel or Donchian breakout | time-series momentum (any linear filter of past prices is a weighted sum of past returns; Levine & Pedersen 2016) | RK1, RK17, RK62 |
| relative strength plus an absolute filter | dual momentum | RK3 |
| scaling by 1/σ, ATR sizing | volatility targeting | RK22, RK67 |
| RSI-2, Connors-style pullback buys | short-term reversal | RK146 |
| first-half-hour predicts last-half-hour | market intraday momentum | X1 |
| equal risk contribution under another name | risk parity | RK61 |
| a regime from realized volatility against its own median | the NATR regime in use | N5, V17 |

A duplicate is still a good find when it brings a replication or critique the entry lacks:
record it under "New evidence for existing entries" with the full citation and what was
read. algo-research folds it in when it next revises that page.

## 3. Does a form survive the owner's rules?

The rules (ledger §1): long stocks and ETFs only, leveraged long ETFs included; no shorts,
options, futures, inverse or volatility ETFs, managed-futures ETFs; a lot sells below cost
only through a regime exit (`lots_to_liquidate` + `execution.allow_signal_exit`); no price
stops, no end-of-day flatten.

Look for the allowed form before declaring it out of scope:

| Published form | Allowed form to look for |
|---|---|
| long/short time-series signal | long-or-cash on the same signal |
| long/short cross-section | long the top bucket |
| a futures or options signal | the same information timing an ETF (option-implied skew timing the index, not trading options) |
| a price stop-loss | a profit-only exit, or the trigger recast as a regime exit for the whole book |
| market making, pairs | usually none: ⛔ |

If no form survives: **ledger only**, ⛔, with what would bring it in scope (the roadmap
item, if any).

## 4. How strong is the evidence?

Grade from the best source actually read (schema `evidence`):

| Grade | When |
|---|---|
| `strong` | several peer-reviewed or replicated studies on the task, out of sample |
| `published` | at least one published evaluation of the rule or a close variant |
| `thin` | only an unrefereed in-sample backtest, a practitioner post, or a source that could not be read |
| `none` | no evaluation found (say how many searches) |

Weigh the critique beside it: an edge that a replication found to halve after publication
or vanish after costs is still `published`, and the brief says so prominently.

## 5. Could it matter here?

The project's lessons decide which channels move its objective
(`docs/research/README.md`, "What has been learned"):

- Regime and exit decisions changed results most: the NATR regime with its regime exit is
  the core of every measured book (L1).
- Buy gates moved CAGR about ±0.5 points and did little inside Ultimate (L3); another gate
  needs an unusually strong case.
- Sizing levers traded return against drawdown (S4, V11).
- Gaps listed in "Where something different could come from": regime alternatives,
  exits, sizing, other funds, option-implied information, extended hours.

A candidate that acts through a channel the lessons say matters, or fills a listed gap,
ranks above one that does not. `aspects.md` gives each aspect's bar.

## 6. Is the data here?

Map its inputs to `schema.yaml` keys and run `tools/algorithm_index.py inputs`. Missing
data does not stop a brief; it goes in the brief's Inputs table and the batch's data
questions. A candidate that needs data the owner would have to buy ranks below an
equivalent that runs on what is here.

## 7. Outcomes, fit and ledger marks

| proposed_fit | Meaning (schema `project_fit`) | Outcome | Ledger mark |
|---|---|---|---|
| `worth_testing` | fits the rules, published evidence on its task, not measured here | brief | ⏳ |
| `candidate` | fits in some form; evidence thin or untested | brief | ⏳ |
| `reference_only` | fits but adds nothing the repository lacks, or evidence weak | ledger only | ⏳ (the text says reference only) |
| `not_useful` | no evidence in finance for the method, or fits too poorly to matter | ledger only | ❌ |
| `rejected` | argued or measured against | ledger only | ❌ |
| `out_of_scope` | needs excluded instruments or loss exits as published, no allowed form | ledger only | ⛔ |

The fit is provisional: algo-research confirms or changes it on the page.
