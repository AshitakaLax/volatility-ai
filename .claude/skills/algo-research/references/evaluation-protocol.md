# The isolated evaluation protocol

"Isolated" means one algorithm, in one stated form, with nothing else changing. It is
measured against what the same book would have done without it (buy-and-hold) and
against what any rule with the same exposure would have done (the null). It runs across
a spread of assets, causally. Two layers:

1. **Standalone** (`tools/algo_eval.py`). Is the algorithm's information worth anything,
   on which assets, and how robustly? It runs anywhere there are daily bars. In
   `docs/research/README.md`'s terms this is a **screen**: simplified execution and
   costs, one rule in isolation.
2. **Engine**: a **study**. What does the algorithm do to the books this project actually
   trades, measured the way `docs/research/README.md` ("Measuring") requires? It needs
   the warehouse's minute bars and the real engine.

Run the standalone layer for every evaluation. Propose the engine layer when the screen
earns it (section 7), and run it with the user's agreement: a study is a larger
commitment.

## Contents

1. Choose the form
2. Write the adapter (patterns 1-5)
3. Pre-register
4. The asset spread and the data
5. Run it
6. Read the artifacts
7. The engine layer
8. When things go wrong

## 1. Choose the form

Test the form the owner's rules allow, and say so in the pre-registration:

| As published | Form to test | Mode |
|---|---|---|
| Long/short signal on one asset | long-or-cash | `exposure` |
| Regime switch | risk-on = 1, risk-off = 0 | `exposure` |
| Buy gate | open = 1, shut = 0 (its information; the grid effect is engine-layer) | `exposure` |
| Sizer or multiplier | the multiplier, `--max-exposure` above 1 if it levers | `exposure` |
| Cross-asset weights | long-only weights | `allocator` |
| Long/short spread, options, market making | usually none: compatibility from the literature; a long-only projection only if it is a meaningful rule | — |

Add the published long/short form as a probe with `--allow-short` only when it helps
characterise compatibility, and keep it out of the tier.

## 2. Write the adapter

`docs/algorithms/evals/<slug>/signal.py` holds a function the harness calls once per
asset:

```python
def signal(bars: pd.DataFrame, **params) -> pd.Series:
    """bars: one asset's daily bars by session date (close, and open/high/low/volume
    when the source has them). Return the exposure DECIDED AT EACH SESSION'S CLOSE
    from rows up to and including it; NaN while warming up."""
```

The harness then trades each decision at the next session's open (`next_open`, when
every asset has opens) or the next close (`next_close`), charges costs on turnover, and
earns `--cash-yield` on cash. Do not lag the decision yourself: the harness does, and a
second lag distorts the result.

Reuse the repository's implementation where one exists (`code` in the frontmatter).
A re-derivation is a second implementation that can drift.

### Pattern 1: a repository function that returns a same-session flag

```python
"""RK17 as a daily long-or-cash rule on a 200-session SMA (Gayed & Bilello's form)."""

import pandas as pd

from research.strategies.trend_regimes import sma_risk_on


def signal(bars: pd.DataFrame, window: int = 200) -> pd.Series:
    flag = sma_risk_on(bars, window=window)  # decided at each close from closes up to it
    return flag.astype(float).reindex(bars.index)  # NaN before the window fills
```

### Pattern 2: a rule that decides on period ends (monthly, weekly)

Decide from **completed** periods only. On truncated history the last, partial month
looks complete, so a rule reading "this month's close" fails the audit, rightly: it
cannot know the month is over without seeing the next session.

```python
def signal(bars: pd.DataFrame, months: int = 10) -> pd.Series:
    close = bars["close"]
    period = close.index.to_period("M")
    month_close = close.groupby(period).last()  # the current month's is partial
    sma = month_close.rolling(months).mean()
    above = (month_close > sma).astype(float).where(sma.notna())
    by_month = above.shift(1)  # this month trades last month's verdict
    return pd.Series(by_month.reindex(period).to_numpy(), index=bars.index)
```

This acts one session after the month's last close, which is a small, conservative
delay. State it in the pre-registration.

### Pattern 3: a repository function with a built-in shift

Some catalog functions already shift their output ("known at t-1"), as
`research.catalog.trend_following.tsmom_weights` does. Do not undo that with
`shift(-1)`: on truncated history the last row has no successor, and the audit flags
it. Re-derive the unshifted decision from the same building blocks, and cross-check it
on a sample against the function shifted forward by one.

```python
def signal(bars, lookback=252):
    past = bars["close"] / bars["close"].shift(lookback) - 1.0
    return (past > 0).astype(float).where(past.notna())  # long-or-cash TSMOM
```

### Pattern 4: extra inputs (VIX, a benchmark, a macro series)

Declare an `extras` parameter. Pass each series with `--extra NAME=path.csv`, and pass
its publication lag in sessions with `--extra-lag NAME=n`. A value dated D arrives at
the decision of session D + n.

```python
def signal(bars, extras, lookback=252, threshold=0.8):
    vix = extras["vix"]  # aligned to bars.index, lagged
    rank = vix.rolling(lookback).rank(pct=True)
    # contrarian: risk-on when fear is high
    return (rank >= threshold).astype(float).where(rank.notna())
```

### Pattern 5: an allocator

Repository allocators (`research/strategies/allocators.py`, `allocator_library.py`)
return one weight vector for the latest date. Call them on an expanding window and
rebalance every few sessions to keep it fast:

```python
import pandas as pd

from research.strategies.allocators import inverse_volatility


def allocate(closes: pd.DataFrame, lookback: int = 63, every: int = 21) -> pd.DataFrame:
    rows = {}
    for i in range(lookback, len(closes), every):
        rows[closes.index[i]] = inverse_volatility(closes.iloc[: i + 1], lookback=lookback)
    return pd.DataFrame(rows).T.reindex(closes.index).ffill()
```

### Grid components

Components that consume bars one at a time (`signal_gates` classes, the
`signal_library` components, the HF strategies) belong in the engine layer. For the
standalone screen, express the component's daily rule in pandas, mirror the class's
parameters exactly, and state the cross-check you did. Or skip the standalone layer for
it and say why.

## 3. Pre-register

Write `evals/<slug>/README.md` before the first run:

- **Form**: the form tested, and why that one.
- **Adapter**: what `signal.py` does and which repository code it reuses.
- **Parameter sets**: the published default first, then at most three alternatives,
  each with a reason (for example the paper's robustness range), all chosen before
  seeing a result.
- **Asset spread**: the assets and the probes.
- **Data**: the source of each series, with what the user said about it.
- **Expectations**: what result would change the page's verdict.

The scorecard's tier uses the **first** parameter set. The others measure robustness:
the decisive and strong tiers require the worst of them to clear a floor. Every set
counts toward the deflated Sharpe's number of trials. If results tempt a new parameter
set, add it as a *new* pre-registration in the README and re-run all sets. Never
quietly replace the first.

## 4. The asset spread and the data

**Core, in scope:** TQQQ (the project's instrument), QQQ (its index; the correction
reference), SPY (broad market), IWM (small caps; more range-bound), TLT (long bonds: a
different regime), GLD (a commodity), AAPL (one large stock). The tier needs at least
three of these with five or more years of data. Keeping the core fixed is what makes
tiers comparable across algorithms.

**Extras** from the algorithm's asset classes:

- sector rotation: XLK XLE XLF XLU XLP;
- currency: UUP FXE (currency ETFs are in scope);
- crypto probe: BTC-USD with `--probes`.

Futures, options and spot FX have no free source in the repository: assess them from
the literature.

**Data:** `data/external/yahoo_<KEY>.csv` covers all of the above with daily closes
only, via `python tools/fetch_market_inputs.py --provider yahoo`. OHLC rules need
Alpaca or warehouse bars (`--warehouse` reads the lake). Ask the user before fetching
(input-structures.md §3).

Costs per unit of turnover: 5 bps for ETFs (the default), 10 bps for single stocks, 20
bps for crypto probes. `--cash-yield` defaults to 0. For a long-or-cash rule over a
period when T-bills paid, pass the period's average T-bill yield and say so; otherwise
the cash leg is understated.

## 5. Run it

```bash
python tools/algo_eval.py audit --signal docs/algorithms/evals/<slug>/signal.py:signal \
    --assets QQQ --bars data/external                 # quick causality check first

python tools/algo_eval.py run --signal docs/algorithms/evals/<slug>/signal.py:signal \
    --assets TQQQ QQQ SPY IWM TLT GLD AAPL --probes BTC-USD --bars data/external \
    --params window=200 --params window=150 --params window=100 \
    --out docs/algorithms/evals/<slug>
```

Useful flags:

- `--mode allocator`: the adapter is `allocate`.
- `--execution next_close | next_open | same_close`: same_close is optimistic and
  flagged in the report.
- `--cost-bps`, `--cash-yield`, `--max-exposure`, `--allow-short`.
- `--null 200 --seed 7`: the null's size and seed.
- `--audit-cuts 120`: truncation points in the causality audit (0: every session; use
  0 for a rule that decides on period ends).
- `--windows-from QQQ --correction-depth 0.10`: the correction reference.

`python tools/algo_eval.py score <folder>` rewrites the scorecard and report from
`metrics.json` without re-running.

## 6. Read the artifacts

- `causality.json`: pass or fail, per asset.
- `metrics.json`: for each parameter set and asset:
  - strategy and buy-and-hold metrics (CAGR, max drawdown, Calmar, Sharpe, exposure,
    changes per year);
  - the null's Calmar distribution, and the algorithm's percentile in it;
  - halves;
  - correction windows.
- `scorecard.json`: the aggregate over the core assets, the suggested tier and its
  reasons. See influence-ranking.md.
- `report.md`: the tables.

Two numbers answer different questions. Keep both in the page:

- **Total effect** (against buy-and-hold): what using it did. A regime in cash half the
  time halves the drawdown whether or not its timing is any good.
- **Skill** (against the null): whether its timing carried information. This is what
  the tier rests on.

## 7. The engine layer: a study

A screen that earns a tier of `moderate` or better, or a clear effect on TQQQ, is a
candidate for a study. Propose it to the user rather than starting it: a study is days
of engine runs, not minutes. The study follows `docs/research/README.md`:

- **Starting a study** (its steps 1-8): the owner's question and bar, what is already
  known, `cp docs/research/TEMPLATE.md docs/research/<study>.md`, the algorithm in
  `research/strategies/`, a `tools/probe_<study>.py` with named stages (reuse
  `tools/probe_daily_ultimate.py`'s `run_one`), the write-up, and its row in "Every
  study".
- **Measuring**: the real engine, causal intrabar fills, the dynamic-slippage costs,
  warehouse minute bars from 2016, whole shares on $250,000, 2017-2021 and 2022 apart,
  QQQ corrections, stress paths, a null beside every signal, and the number of trials.

The study needs warehouse bars:
`python tools/algorithm_index.py inputs ohlcv_intraday --symbols TQQQ` should report
`present`. Ask the user if it does not.

A quick look before a study is still a screen (level fills or simplified costs), so
label it as one. It is useful for deciding whether the study is worth it:

- **A grid component** with an `rk<N>_<signal>` id. Copy a config whose strategy is
  `hf_entry_gated` (for example `config/hf_entry_gated_rsp.yaml`) twice into
  `evals/<slug>/`:
  - `engine_on.yaml`: `strategy_id: rk<N>_<signal>`;
  - `engine_off.yaml`: the same, with `strategy_params.signal: "off"`, which is
    `hf_entry_gated` exactly.

  Then run each with
  `python cli.py backtest --config docs/algorithms/evals/<slug>/engine_on.yaml --output output/<slug>-on`.
- **A regime**: `python -m tools.leverage_stepdown --regime <name> --regime-from qqq --lag 1 --min-hold 5`,
  against `--regime natr`, the measured incumbent.
- **An allocator**: `python -m tools.portfolio_book --allocator <name> --universe QQQ RSP TLT GLD`.
- **A buy or sell policy**: `python tools/sweep_composed.py --buy <id> --local-only`
  (composition).

Put a quick look's commands and numbers in `evals/<slug>/engine.md`, labelled as a
screen. Link a study from `evals/<slug>/README.md` and from the page's Evaluation
section. Keep `output/` out of git.

## 8. When things go wrong

| Symptom | Meaning | Do |
|---|---|---|
| Causality audit FAIL | the adapter reads later rows: a centred window, bfill, a full-sample statistic, `shift(-1)`, a period end read from the next row | fix the adapter; re-run; note the bug in the README |
| `timing: none` | constant exposure | a constant multiplier is leverage, not information; report it, tier `negligible` |
| Fewer than 3 core assets with 5+ years | not enough evidence | `invalid`; get more data (ask the user), or say so |
| One asset errors | its bars lack a column the rule needs | fix the data or drop the asset, and record which |
| Suggested tier looks wrong | the scorecard is mechanical | the judge may move it one step, in writing; never edit the numbers |
