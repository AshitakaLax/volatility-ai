---
candidate: <D<n>, from `discovery.py next-id`>
name: <the page slug algo-research will use: lowercase title, non-alphanumerics as hyphens>
title: <the algorithm's name as its defining source gives it>
description: >-
  <Draft page description, at most ~80 words: what the rule does; when to reach for it here
  (its role and the situation it suits); its key requirement or limit.>
family: <its family or task, e.g. Trend / exits, Exposure scaling, Regime>
roles: [<schema.yaml roles, most natural first>]
inputs: [<schema.yaml input keys it needs to decide, required first>]
timeframe: <tick | intraday | daily | weekly | monthly | event>
asset_classes: [<schema.yaml asset classes where it can work: published or mechanism>]
proposed_fit: <worth_testing | candidate>
evidence: <strong | published | thin | none>
related: [<ledger IDs of the closest existing entries>]
aspect: <entry | exit | sizing | regime | allocation | risk_overlay | execution | information | other>
discovered: "<YYYY-MM-DD>"
batch: <the batch folder name>
status: brief
---
# <Title> (<D<n>>)

Discovery brief for [algo-research](../../../../.claude/skills/algo-research/SKILL.md) ·
ledger entry <D<n>> in [§8D](../../../algorithm_ledger.md#8d-discovery-batches) · batch
[<batch>](README.md)

## Why it is here

<The aspect and question it answers, the channel it acts through, and why it could beat
what the books do now in that aspect (cite the lesson or the bar in references/aspects.md). What result would make it
matter, and what result would rule it out. Two to five sentences.>

## The rule as published

<Author (Year), section or equation where the rule is stated.>

```text
<the formula, every parameter with its published default, when it decides (which bar's
close), when it acts, and how a decision becomes a position>
```

- **Data tested on:** <instruments or universe, frequency, period; total return or price>
- **Long/short and leverage:** <the legs, and where the published return comes from>
- **Costs and turnover:** <what was assumed>
- **Out-of-sample design:** <walk-forward, holdout, post-publication, none>
- **Headline result:** <the numbers that matter, with their period>

### Variants

| Variant | What changes | Source |
|---|---|---|
| <name> | <the difference> | <citation> |

## The form the owner's rules allow

<The long-only or long-or-cash form, and where it would plug in here: a regime filter for
the grid, a buy gate (`rk<N>_<signal>` on `hf_entry_gated`), a sizer, a sell policy in the
buy x sell composition, an allocator in `tools/portfolio_book.py`, an input to another
algorithm. Say what the published form loses in this form (often the short leg).>

## Inputs

| Input | Key | Required? | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| <Daily closes> | `ohlcv_daily` | required | <known after the close; act next session> | <present / partial / absent / needs_symbols / ask_user> | <the `obtain` line, or "-"> |

<What the rule can still do without each optional input.>

## Evidence

### For

* **<Author (Year)>**, <venue>: <the finding, with numbers and period>. [checked: <level>]

### Against

* **<Author (Year)>**, <venue>: <the finding>. [checked: <level>]

### Red flags and gaps

* <lookahead, survivorship, full-sample tuning, no costs, sample ends before 2020 ...>
* <what was searched and not found: "no replication found by two searches (queries in the
  batch log)">

## Closest existing entries

| ID | Relationship | Why |
|---|---|---|
| <RK1> | <variant / distinct> | <the difference that makes this worth its own entry> |

## Evaluation sketch

- **Form:** <exposure (one asset at a time) or allocator (one portfolio), or engine-only
  (an exit or an intraday rule the daily screen cannot represent)>
- **Parameters:** <the published default first; at most three alternatives, chosen now>
- **Assets:** <core spread TQQQ QQQ SPY IWM TLT GLD AAPL, plus any its classes call for>
- **What would count:** <the result that would earn a study, in the project's terms>

## Open questions

* <What algo-research should settle, and how.>

## References

* <Author, A., Author, B. (Year). "Title." *Venue* volume(issue), pages.
  <https://doi.org/...> or a stable URL.> [checked: <abstract | full text | summary |
  secondary | cited only>]
