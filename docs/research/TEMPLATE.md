# <Name>: <the question, in one line>

<Date> · <Proposed | In progress | Measured | Built | Rejected | Superseded by …> ·
`<strategy_id>` (`research/strategies/<module>.py`), `tools/probe_<study>.py`, `config/<file>.yaml`

<!-- Copy to docs/research/<study>.md. Keep the answer first: a reader who stops after
"Answer" should know what to use and how far to trust it. Delete any section that does not
apply, and these comments. When it is done, add its row to docs/research/README.md, "Every
study", and any lesson that should outlive it to "What has been learned". -->

## The ask

The owner's question, in their words where possible, and what counts as an answer: the metric,
the bar it must clear, and the window.

## Answer

The choice, as a table when it is a configuration: fund, buy, sell, sizing, what is pinned
where. Then the headline measurement beside the bar and beside buy-and-hold, with 2017–2021 and
2022 on apart. Then, plainly, what it buys and what it costs.

## What it builds on

The lessons in [the research index](README.md#what-has-been-learned) this relies on or tests,
the studies it extends, the ledger entries (IDs) it uses or departs from, and why it should come
out differently from anything already ruled out.

## What was built

The algorithm, as parameters. Say what it reduces to with every new parameter off, and the test
that pins that.

## How it was measured

Only where it departs from [Measuring](README.md#measuring). The stages, the number of runs in
each, and the selection rule, fixed before looking at the results.

## Results

One table per stage, with a null beside every signal.

## Robustness

Neighbouring settings (a plateau, or a spike?), each half and each year, the stress paths, fresh
accounts at the worst moments, higher slippage, and the deflated Sharpe or PBO for the number of
trials.

## Caveats

What would make the answer wrong: what was chosen after looking, how much rests on one episode,
what the simulation does not model.

## Open

What this leaves undone, and what it would take.

## Reproducing it

```bash
.venv/bin/python tools/probe_<study>.py --stage <stage> --out output/<study> --jobs 40
.venv/bin/python tools/probe_<study>.py --report output/<study>
```
