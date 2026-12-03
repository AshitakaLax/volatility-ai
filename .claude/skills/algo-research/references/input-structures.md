# Input structures

An input structure is a dataset an algorithm decides on. It has a shape (a series per
asset, a panel over a universe, an event list, an order book), a frequency, and a
point-in-time rule: the moment its value becomes known. `docs/algorithms/schema.yaml`
`inputs` catalogs every structure algorithms in this repository use. For each one it
records:

- what it is;
- whether the repository holds it (`repo`);
- where it lives (`where`);
- how to check for it (`check`);
- how to obtain it (`obtain`);
- the point-in-time rule (`pit`).

## Contents

1. Enumerating an algorithm's inputs
2. Checking what is here
3. Asking the user for what is missing
4. Point-in-time rules and the leaks they prevent
5. Adding a new input key

## 1. Enumerating an algorithm's inputs

Work through five sources, so nothing is assumed away:

1. **The formula.** Every variable in the rule. Closes for a moving average; highs and
   lows for ATR, ADX or a channel; volume for VWAP or OBV.
2. **The defining source's data section.** What the paper or reference implementation
   actually used: total returns or prices, futures or ETFs, a risk-free hurdle, a
   universe definition.
3. **Variants.** What each variant adds: a T-bill hurdle (`risk_free_rate`), a market
   reference (`benchmark_closes`, lesson L15), implied volatility (`vix_family`), a
   macro filter (`macro_releases`).
4. **Execution and sizing.** Quotes for limit-price logic (`quotes_l1`), volatility for
   a size (`realized_volatility`), the book's own lots and drawdown for a throttle
   (`portfolio_state`).
5. **Learning.** A model artifact trained walk-forward (`trained_model`) and the
   features it reads.

Mark each input **required** (the rule cannot run without it) or **optional** (an
enhancement or variant). The frontmatter `inputs` field lists the required ones first.
The page's input table lists all of them, with what the algorithm can still do without
each optional one.

## 2. Checking what is here

```bash
python tools/algorithm_index.py inputs <keys...> --symbols <the assets you will evaluate>
python tools/algorithm_index.py inputs --symbols TQQQ QQQ      # every key, as a survey
```

Statuses:

| Status | Meaning | Next |
|---|---|---|
| `present` | every source the check knows about was found | use it |
| `partial` | some symbols or files found | ask about the rest, or narrow the spread |
| `absent` | the repository can get it (`available` or `fetchable`) but this checkout lacks it | ask before fetching |
| `needs_symbols` | a per-symbol input was checked without `--symbols` | re-run with symbols |
| `ask_user` | the repository cannot get it (`file_only` or `missing`) | ask for a source |
| `unknown` | not a key in schema.yaml | fix the key, or add one (section 5) |

The check covers three places:

- the warehouse lake, `warehouse/ohlcv/ticker=SYM/` (or `$VAI_WAREHOUSE_DIR`);
- `data/external/<provider>_<key>.csv`, written by `tools/fetch_market_inputs.py`;
- repository modules.

A fresh cloud container usually has none of the data, because `data/` and `warehouse/`
are gitignored.

## 3. Asking the user for what is missing

Ask before fetching anything. Fetching contacts an outside service, may need credentials
or a licence, and changes what the conclusion rests on. Build the question from the
`obtain` and `roadmap` lines, with concrete options:

> RK168 (VIX term-structure gate) decides on VIX and VIX3M closes; neither is in this
> checkout, and the evaluation also needs daily closes for TQQQ, QQQ, SPY, IWM, TLT, GLD
> and AAPL. How should I get them?
> 1. Fetch the free histories with the repository's fetcher:
>    `python tools/fetch_market_inputs.py --provider cboe yahoo`
>    (public CBOE and Yahoo endpoints; writes `data/external/`, gitignored; closes only).
> 2. You have them already: tell me the paths and column names.
> 3. Evaluate only the parts that need data already here, and mark the rest pending.
> 4. Document now and evaluate later.

Use AskUserQuestion when it is available. In a non-interactive run, such as a subagent
or a scheduled job, stop before the evaluation and end with the question and these
options. Never substitute a different series silently, and never fabricate one. If the
user chooses a source, record it in the page's input table and in
`evals/<slug>/README.md`.

Some fetches carry caveats worth saying in the question:

- `tools/fetch_market_inputs.py` sends a User-Agent naming this repository. Offer to
  run it as is, or with a generic client, if the user prefers.
- Alpaca (`python cli.py fetch-data --symbol SYM --days N`) needs credentials. Its
  minute bars land in `data/` and need `python tools/build_warehouse.py --ingest SYM`
  before a backtest can read them.
- Yahoo files hold closes only. Rules that need highs, lows or opens (ATR, ADX, NATR,
  gaps, next-open execution) need Alpaca or warehouse bars.

## 4. Point-in-time rules and the leaks they prevent

A backtest that lets a decision see a value before it existed is wrong silently. It
does not error; it just looks better. The rules:

| Data | Known when | The leak |
|---|---|---|
| Daily bar | after the session's close | deciding with D's close and filling at D's close (same-session; ledger caveat 1) |
| Minute bar | after the bar closes | the trigger including the current bar's close (ledger caveat 2) |
| VIX and other CBOE closes | at the cash close | fine for a next-session decision |
| FRED daily rates | the next day | joining on the observation date |
| Monthly macro (CPI, payrolls) | weeks after the month; revised later | joining on the reference month; using revised values |
| Fundamentals | the filing date | joining on the fiscal period end; restated values |
| Index membership | the announcement / effective date | ranking today's members over the past (survivorship) |
| Dividends | declaration date (signal), ex-date (payment) | using the ex-date as the signal date |
| Adjusted prices | split adjustment is safe; dividend adjustment rescales the past | fine for returns; misleading for price levels such as round-number rules |
| Learned models | only data before each test fold | training on the evaluation window |

`engine/warehouse/queries.py` shifts every external series by its `lag_days` before the
as-of join. Do the same in an adapter (`--extra-lag NAME=sessions` in `tools/algo_eval.py`).
The harness's causality audit catches a signal that reads later rows. It cannot catch a
data file that was already revised or survivorship-biased: say so when the source is
like that.

## 5. Adding a new input key

When an algorithm needs something no key covers, add it to `schema.yaml` `inputs` with:

```yaml
  my_new_input:
    label: What it is, in a few words
    repo: missing            # available | fetchable | file_only | missing
    roadmap: engine/roadmap.md §n   # when the repository cannot get it
    where: where it lives when it does
    check: {external: ["provider_KEY"]}   # or warehouse: true, or module: path; omit if missing
    obtain: how to get it (the command, or "ask the user")
    pit: when a value becomes known
```

Then run `python tools/algorithm_index.py validate`. The test suite requires `label`,
`obtain` and `pit` on every key, and a `check` on every `available` or `fetchable` one.
