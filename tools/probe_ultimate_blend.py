"""
Every book a deployment may run, and Ultimate-Blend, under one protocol on a
TQQQ that has lived through 2000 and 2008 (docs/research/ultimate-blend.md).

The studies that chose the live books measured them on 2017-2026, one path
with one bear. Here the fund is TQQQ27: STQQQ (3x QQQ, tools/build_stqqq.py)
before 2016-01-04 and TQQQ's own bars after it, regular session, causal
intrabar fills, dynamic slippage, $250,000, no cash yield.

Stages (--stage, rows appended to <out>/<stage>.jsonl and never run twice):

  windows    a fresh account every January from 1999 to 2021, held six years
             and scored over the last five: 23 windows a book
  full       one continuous account, 1999-2026
  neighbours the blend with one setting moved at a time, continuous
  lookback   the regime's NATR lookback moved, then voted across lookbacks, on
             2016-2026: the window the live books were chosen on
  voted      the windows again, the grid books on that voted regime
  synthetic  2016-2026 with its minutes replaced by build_stqqq's: whether the
             synthetic years are a fair test of a grid
  stress     tools/stress_paths.py's bears, and its calm-session crash
  funds      the other funds in the warehouse, nothing retuned
  rsp        RSP's own profiles, ultimate_rsp and the blend: one account from
             2016, and a fresh one each January to 2021
  library    every algorithm in the repository: each registered strategy, each
             catalog signal, and each buy policy with each sell policy, at its
             committed defaults on two grids, over three hard windows
  finalists  the 23 windows for whatever came within FINALIST_MARGIN of the
             blend's median Sharpe in `library`, and for what ran out of time
             there. To win, one must beat the blend on median Sharpe AND on its
             one-in-ten bad window's CAGR. Both rules were fixed before either
             stage ran; one that can no longer win is not run further
  report     the tables, from whatever has run

    .venv/bin/python tools/probe_ultimate_blend.py --stage windows --out DIR --jobs 50
"""

from __future__ import annotations

import argparse
import functools
import itertools
import json
import logging
import multiprocessing
import random
import signal
import sys
import warnings
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO_ROOT))

from tools import build_stqqq, stress_paths
from tools import probe_daily_ultimate as runner

FUND = "TQQQ27"
SPLICE = "2016-01-04"
FIRST = "1999-03-10"
STAGES = (
    "windows",
    "full",
    "neighbours",
    "lookback",
    "voted",
    "synthetic",
    "stress",
    "funds",
    "rsp",
    "library",
    "finalists",
)
# The library's (step, target) grids: Ultimate's own, and a plain one. Its
# windows: into the 2000 bust, into 2008, and 2017-2021.
GRIDS_TRIED = ((0.00075, 0.30), (0.005, 0.05))
HARD_YEARS = (2006, 2016, 1999)
FINALIST_MARGIN = 0.15
# A run past this is recorded as failed, not waited for.
RUN_SECONDS = {"library": 1200, "finalists": 5400}
# The finalists' windows, those that rule most out first (by the blend's own
# and the grids' worst starts).
FINAL_YEARS = (2011, 2004, 2012, 2003, 2010, 2001, 2013, 2000, 2005, 2002, 2007)
FINAL_YEARS += (2017, 2021, 2020, 2018, 2019, 2008, 2009, 2014, 2015, 2006, 2016, 1999)
FUNDS = ("QQQ", "SPY", "RSP", "IWM", "EEM", "XBI", "SOXL", "URSP_SIM")
# The risk governor's profile needs outside series that do not reach 1999, and
# forecast_window is Daily Harvest 60 outside its window.
NOT_RUN = ("daily-ultimate-governed-tqqq", "forecast-window-aggressive-tqqq")
GRIDS = ("daily-harvest-60-dd-forecast", "daily_ultimate_tqqq", "daily-ultimate-reserve-tqqq")
LOOKBACKS = (60, 80, 90, 100, 110, 120, 150, 200, 250)
NEIGHBOURS: dict[str, dict] = {
    "band 0.05": {"rebalance_band": 0.05},
    "band 0.2": {"rebalance_band": 0.2},
    "band 0.3": {"rebalance_band": 0.3},
    "at the open": {"execute_minute": 0},
    "minute 180": {"execute_minute": 180},
    "minute 380": {"execute_minute": 380},
    "calm 60": {"calm_lookbacks": "60"},
    "calm 250": {"calm_lookbacks": "250"},
    "calm 500": {"calm_lookbacks": "500"},
    "calm period 5": {"calm_periods": "5"},
    "calm period 30": {"calm_periods": "30"},
    "gate 0.2/0.5": {"bear_gates": "0.2/0.5"},
    "gate 0.4/0.7": {"bear_gates": "0.4/0.7"},
    "no gate": {"bear_gates": "0.98/0.99"},
    "bear window 125": {"bear_window": 125},
    "bear window 500": {"bear_window": 500},
    "votes PLUS_DM only": {"pd_weight": 1.0},
    "votes ADOSC only": {"pd_weight": 0.0},
    "vote lookbacks 60,150": {"pd_lookbacks": "60,150", "ad_lookbacks": "60,150"},
    "vote lookbacks 150,350": {"pd_lookbacks": "150,350", "ad_lookbacks": "150,350"},
}

Book = tuple[str, dict, float, float]  # strategy_id, params, step, target


def blend(**params) -> Book:
    return "ultimate_blend", params, 0.001, 10.0


BLENDS = {
    "blend": blend(),
    "blend x0.75": blend(exposure_scale=0.75),
    "blend x0.5": blend(exposure_scale=0.5),
}


def books(fund: str = "TQQQ") -> dict[str, Book]:
    """`fund`'s profiles a deployment may switch to, and the pinned configs
    beside them, as they are committed."""
    import yaml

    out: dict[str, Book] = {}
    for path in sorted((_REPO_ROOT / "config" / "live_profiles").glob("*.yaml")):
        raw = yaml.safe_load(path.read_text())
        if fund in raw.get("symbols", ()) and raw["id"] not in NOT_RUN:
            # No report database in a 27-year run: the fund's own volatility
            # stands in, as it does for a session without a report.
            params = {k: v for k, v in raw["strategy_params"].items() if k != "forecast_from_db"}
            out[raw["id"]] = (raw["strategy_id"], params, raw["step"], raw["profit_target"])
    for name in ("daily_ultimate_tqqq", "ultimate_rsp", "ultimate_ursp"):
        raw = yaml.safe_load((_REPO_ROOT / "config" / f"{name}.yaml").read_text())
        strategy, grid = raw["strategy"], raw["grid"]
        out[name] = (
            strategy["strategy_id"],
            strategy["strategy_params"],
            grid["steps"][0],
            grid["profit_targets"][0],
        )
    return {k: v for k, v in out.items() if v[0] != "ultimate_blend"} | BLENDS


@functools.cache
def frame(fund: str):
    """A fund's regular-session bars. TQQQ27 is spliced; SYNTH<n> is TQQQ
    with every session's minutes redrawn from its own daily bar."""
    import pandas as pd

    from engine.warehouse.bars import load_frame

    if fund == FUND:
        cut = pd.Timestamp(SPLICE, tz="UTC")
        simulated, real = frame("STQQQ"), frame("TQQQ")
        return pd.concat([simulated[simulated.index < cut], real[real.index >= cut]])
    if fund.startswith("SYNTH"):
        return _resynthesised(int(fund.removeprefix("SYNTH")))
    bars = load_frame(fund)
    if bars.empty:
        raise RuntimeError(f"no {fund} bars in the warehouse (or it is locked): try again")
    local = bars.index.tz_convert(runner.TZ)
    minute = local.hour * 60 + local.minute
    return bars[(minute >= 570) & (minute < 960)]


def daily(bars):
    days = bars.index.tz_convert(runner.TZ).tz_localize(None).normalize()
    return bars.groupby(days).agg(
        {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}
    )


def _resynthesised(seed: int):
    import numpy as np
    import pandas as pd

    rng, sessions = np.random.default_rng(seed), daily(frame("TQQQ"))
    return pd.concat(
        build_stqqq.synthetic_day(day, r.open, r.high, r.low, r.close, r.volume, rng)
        for day, r in zip(sessions.index, sessions.itertuples(), strict=True)
    )


def voted_regime() -> dict:
    """{session: calm}: NATR's percentile rank under one half on average over
    three periods and seven lookbacks, with the grids' own bear filter and
    five-session hold -- their regime without its one lucky lookback."""
    from research.strategies.natr_regime import debounce, shift_to_next_session, wilder_natr

    sessions = daily(frame(FUND))
    rank = 0.0
    for period in (10, 14, 20):
        natr = wilder_natr(sessions, period)
        for lookback in (60, 80, 100, 120, 150, 200, 250):
            rank = rank + natr.rolling(lookback).rank(pct=True) / 21
    high = sessions["close"].rolling(250, min_periods=1).max()
    calm = ((rank <= 0.5) & (sessions["close"] >= 0.5 * high)).iloc[250:]
    flags = {day.date(): bool(flag) for day, flag in calm.items()}
    return debounce(shift_to_next_session(flags), 5)


def _spec(stage: str, name: str, book: Book, fund: str, start: str, **more) -> dict:
    strategy_id, params, step, target = book
    risk = {"max_concurrent_lots": 6000, "max_total_exposure": None}
    config = runner._config(fund, strategy_id, params, step, target, risk=risk)
    config["backtest"]["initial_cash"] = 250_000.0
    return {
        "stage": stage,
        "name": name,
        "fund": fund,
        "config": config,
        "meta": {},
        "start": start,
        "end": None,
        "score_from": "1900-01-01",
        **more,
    }


def plan(stage: str, out: Path) -> list[dict]:
    every = books()
    if stage == "windows":
        return [
            _spec(stage, name, book, FUND, max(FIRST, f"{year}-01-01"), end=f"{year + 5}-12-31")
            for name, book in every.items()
            for year in range(1999, 2022)
        ]
    if stage == "full":
        return [_spec(stage, name, book, FUND, FIRST) for name, book in every.items()]
    if stage == "neighbours":
        return [_spec(stage, n, blend(**p), FUND, FIRST) for n, p in NEIGHBOURS.items()]
    if stage == "lookback":
        grids = [
            _spec(stage, f"{name} | {n}", (s, {**p, "natr_lookback": n}, st, t), "TQQQ", SPLICE)
            for name in GRIDS
            for s, p, st, t in [every[name]]
            for n in LOOKBACKS
        ]
        calm = [
            _spec(stage, f"blend | {n}", blend(calm_lookbacks=str(n)), "TQQQ", SPLICE)
            for n in LOOKBACKS
        ]
        regime = {"regime_by_date": voted_regime()}
        voted = [
            _spec(stage, f"{name} | voted", (s, {**p, **regime}, st, t), "TQQQ", SPLICE)
            for name in GRIDS
            for s, p, st, t in [every[name]]
        ]
        return grids + voted + calm
    if stage == "voted":
        regime = {"regime_by_date": voted_regime()}
        return [
            _spec(
                stage,
                name,
                (s, {**p, **regime}, st, t),
                FUND,
                max(FIRST, f"{year}-01-01"),
                end=f"{year + 5}-12-31",
            )
            for name in GRIDS
            for s, p, st, t in [every[name]]
            for year in range(1999, 2022)
        ]
    if stage == "synthetic":
        funds = ("TQQQ", "SYNTH1", "SYNTH2", "SYNTH3")
        return [_spec(stage, n, b, fund, SPLICE) for n, b in every.items() for fund in funds]
    if stage == "stress":
        return [
            _spec(stage, n, b, "TQQQ", SPLICE, stress=scenario)
            for n, b in every.items()
            for scenario in (*stress_paths.SCENARIOS, "crash")
        ]
    if stage == "funds":
        return [
            _spec(stage, n, b, fund, "2003-05-01" if fund == "URSP_SIM" else SPLICE)
            for n, b in every.items()
            for fund in FUNDS
        ]
    if stage == "rsp":
        # daily_ultimate's pinned config is for TQQQ alone.
        ours = {k: v for k, v in books("RSP").items() if v[0] != "daily_ultimate"}
        whole = [_spec(stage, n, b, "RSP", SPLICE) for n, b in ours.items()]
        return whole + [
            _spec(stage, f"{n} | fresh", b, "RSP", f"{year}-01-04", end=f"{year + 5}-12-31")
            for n, b in ours.items()
            for year in range(2016, 2022)
        ]
    if stage == "library":
        return [
            _window(stage, name, book, year)
            for name, book in library().items()
            for year in HARD_YEARS
        ]
    if stage == "finalists":
        rows, everything = load(out / "library.jsonl"), library()
        return [
            _window(stage, name, everything[name], year)
            for name in finalists(rows) + timed_out(rows)
            for year in FINAL_YEARS
        ]
    raise ValueError(f"unknown stage {stage!r}")


def _window(stage: str, name: str, book: Book, year: int) -> dict:
    start = max(FIRST, f"{year}-01-01")
    return _spec(stage, name, book, FUND, start, end=f"{year + 5}-12-31")


def library() -> dict[str, Book]:
    """Every algorithm this repository can build, at its committed defaults:
    the registered strategies, the catalog's signals on the exposure book, and
    each buy policy with each sell policy."""
    from research.composition import catalog, entries, exits
    from research.strategies.param_schema import CATALOG_SIGNALS, STRATEGY_DEFAULTS
    from research.strategies.strategy_registry import STRATEGIES

    exposure = ("ultimate_rsp", "ultimate_ursp", "ultimate_blend", "catalog_exposure")
    out: dict[str, Book] = {}
    for strategy_id in STRATEGIES:
        if strategy_id in ("composed", "catalog_exposure"):
            continue
        params = dict(STRATEGY_DEFAULTS[strategy_id])
        if strategy_id in exposure:
            out[strategy_id] = (strategy_id, params, 0.001, 10.0)
            continue
        for step, target in GRIDS_TRIED:
            own = {**params, **_same_target(strategy_id, target)}
            out[f"{strategy_id} {step:g}/{target:g}"] = (strategy_id, own, step, target)
    for name in CATALOG_SIGNALS:
        params = {**STRATEGY_DEFAULTS["catalog_exposure"], "catalog_signal": name}
        out[f"catalog {name}"] = ("catalog_exposure", params, 0.001, 10.0)
    for buy, sell in itertools.product(entries.entry_ids(), exits.EXITS):
        for step, target in GRIDS_TRIED:
            buying = {**catalog.defaults_for("buy", buy), **_same_target(buy, target)}
            params = {
                "buy": {"id": buy, "params": buying},
                "sell": {"id": sell, "params": catalog.defaults_for("sell", sell)},
            }
            out[f"{buy} x {sell} {step:g}/{target:g}"] = ("composed", params, step, target)
    return out


def _same_target(strategy_id: str, target: float) -> dict:
    """bayesian_dual_scale estimates the chance of reaching its own target and
    refuses to run on a grid with another."""
    return {"target_return": target} if strategy_id == "bayesian_dual_scale" else {}


def timed_out(rows: list[dict]) -> list[str]:
    """Pairs that failed though each half was measured in another pair: they
    lack no data, only time."""
    measured = {row["name"] for row in rows if not row.get("error")}

    def halves(name: str) -> tuple[str, str]:
        buy, _, rest = name.partition(" x ")
        return buy, rest.split(" ")[0]

    buys, sells = zip(*(halves(n) for n in measured if " x " in n), strict=True)
    failed = {row["name"] for row in rows if row.get("error") and " x " in row["name"]}
    return sorted(
        n for n in failed - measured if halves(n)[0] in set(buys) and halves(n)[1] in set(sells)
    )


def finalists(rows: list[dict]) -> list[str]:
    """Whatever finished all three windows within FINALIST_MARGIN of the
    blend's median Sharpe over them."""
    table = _table(rows)
    sharpe = table.groupby("name")["sharpe"].agg(["size", "median"])
    sharpe = sharpe[sharpe["size"] == len(HARD_YEARS)]["median"]
    return sorted(sharpe[sharpe >= _bar(table)].index)


def key(row: dict) -> str:
    return "|".join(str(row.get(k)) for k in ("name", "fund", "start", "stress"))


def _run(spec: dict) -> dict:
    logging.disable(logging.CRITICAL)
    warnings.simplefilter("ignore")
    signal.alarm(RUN_SECONDS.get(spec["stage"], 0))
    try:
        row = runner.run_one(spec, load=frame)
    except Exception as exc:
        row = {"error": f"{type(exc).__name__}: {exc}"}
    finally:
        signal.alarm(0)
    row.pop("params", None)
    if spec["stage"] in RUN_SECONDS:
        row.pop("equity", None)  # thousands of runs: the figures are enough
    same = {k: spec.get(k) for k in ("stage", "name", "fund", "start", "stress")}
    return {**row, **same, "key": key(spec)}


def _too_slow(_signum, _frame) -> None:
    raise TimeoutError("past RUN_SECONDS")


def run_stage(stage: str, out: Path, jobs: int) -> None:
    specs = plan(stage, out)
    if stage == "finalists":
        for year in FINAL_YEARS:
            lost = _cannot_win(out)
            window = [s for s in specs if s["start"][:4] == str(year) and s["name"] not in lost]
            _run_specs(stage, window, out, jobs, known=load(out / "library.jsonl"))
        return
    if stage != "library":
        _run_specs(stage, specs, out, jobs)
        return
    # The blend first, which sets the bar; then a window at a time, leaving out
    # whatever has missed the bar in two of the three: its median cannot pass.
    _run_specs(stage, [s for s in specs if s["name"] == "ultimate_blend"], out, jobs)
    for year in HARD_YEARS:
        lost = _hopeless(load(out / "library.jsonl"))
        window = [s for s in specs if s["start"][:4] == str(year) and s["name"] not in lost]
        _run_specs(stage, window, out, jobs)


def _bar(table) -> float:
    return table[table["name"] == "ultimate_blend"]["sharpe"].median() - FINALIST_MARGIN


def _hopeless(rows: list[dict]) -> set[str]:
    failed = {row["name"] for row in rows if row.get("error")}
    table = _table(rows)
    misses = table[table["sharpe"].fillna(-9.0) < _bar(table)].groupby("name").size()
    return failed | set(misses[misses >= 2].index)


def _cannot_win(out: Path) -> set[str]:
    """Finalists that no remaining window can save: the bad-window CAGR of 23
    lies between the third and fourth lowest, and their median is the twelfth,
    so four CAGRs under the blend's or twelve Sharpes under its median end it."""
    windows = _table(load(out / "windows.jsonl"))
    blend = windows[windows["name"] == "blend"]
    rows = load(out / "library.jsonl") + load(out / "finalists.jsonl")
    table = _table(rows).drop_duplicates(["name", "start"])
    bad = (table["cagr"].fillna(-100) < blend["cagr"].quantile(0.1)).groupby(table["name"]).sum()
    weak = (table["sharpe"].fillna(-9) < blend["sharpe"].median()).groupby(table["name"]).sum()
    slow = {r["name"] for r in load(out / "finalists.jsonl") if r.get("error")}
    return slow | set(bad[bad >= 4].index) | set(weak[weak >= 12].index)


def _run_specs(
    stage: str, specs: list[dict], out: Path, jobs: int, known: list[dict] | None = None
) -> None:
    signal.signal(signal.SIGALRM, _too_slow)
    path = out / f"{stage}.jsonl"
    done = {row["key"] for row in load(path) + (known or []) if not row.get("error")}
    todo = [spec for spec in specs if key(spec) not in done]
    print(f"{stage}: {len(todo)} to run, {len(done)} done", flush=True)
    random.Random(1).shuffle(todo)  # so a part of a long stage is a fair sample of it
    for fund in {spec["fund"] for spec in todo}:
        frame(fund)  # once, before the fork: the workers share it
    pool = multiprocessing.get_context("fork").Pool(jobs, maxtasksperchild=3)
    with pool, path.open("a") as handle:
        for row in pool.imap_unordered(_run, todo):
            handle.write(json.dumps(row, default=str) + "\n")
            handle.flush()
            if row.get("error"):
                print(f"  {row['key']}: {row['error'][:200]}", flush=True)


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.open()] if path.exists() else []


def _table(rows: list[dict]):
    import pandas as pd

    figures = ("cagr", "max_dd", "calmar", "sharpe")
    return pd.DataFrame(
        [
            {k: row[k] for k in ("name", "fund", "start", "stress")}
            | {k: row["metrics"][k] for k in figures}
            for row in rows
            if not row.get("error") and row.get("metrics")
        ]
    )


def report(out: Path) -> str:
    """The study's tables, as Markdown-ready text, for the stages that ran."""
    parts: list[str] = []
    for stage in STAGES:
        rows = load(out / f"{stage}.jsonl")
        if stage == "finalists":  # three of their 23 windows were the library's
            names = {row["name"] for row in rows}
            rows += [row for row in load(out / "library.jsonl") if row["name"] in names]
        table = _table(rows)
        if table.empty:
            continue
        parts.append(f"## {stage}\n")
        if stage == "library":
            wide = table.pivot(index="name", columns="start", values=["cagr", "max_dd", "sharpe"])
            wide["median sharpe"] = wide["sharpe"].median(axis=1)
            shown = wide.sort_values("median sharpe", ascending=False).head(40)
        elif stage in ("windows", "voted", "finalists"):
            early = table["start"] < "2011"
            by = table.groupby("name")
            summary = by.agg(
                windows=("cagr", "size"),
                median_cagr=("cagr", "median"),
                p10_cagr=("cagr", lambda x: x.quantile(0.1)),
                worst_cagr=("cagr", "min"),
                median_dd=("max_dd", "median"),
                worst_dd=("max_dd", "max"),
                median_sharpe=("sharpe", "median"),
            )
            summary["cagr_from_1999_2010"] = table[early].groupby("name")["cagr"].median()
            summary["cagr_from_2011_2021"] = table[~early].groupby("name")["cagr"].median()
            shown = summary.sort_values("median_sharpe", ascending=False)
            if stage == "finalists":  # the rest were stopped once they could not win
                shown = shown[shown["windows"] == len(FINAL_YEARS)]
        elif stage == "rsp":
            fresh = table["name"].str.endswith("| fresh")
            shown = table[~fresh].set_index("name").drop(columns=["fund", "start", "stress"])
            parts.append(shown.round(2).to_string() + "\n")
            shown = table[fresh].pivot(index="start", columns="name", values=["cagr", "max_dd"])
        elif stage in ("synthetic", "funds", "stress"):
            across = "stress" if stage == "stress" else "fund"
            shown = table.pivot(index="name", columns=across, values=["cagr", "max_dd"])
        else:
            shown = table.set_index("name").drop(columns=["fund", "start", "stress"])
        parts.append(shown.round(2).to_string() + "\n")
    return "\n".join(parts)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--stage", nargs="+", choices=(*STAGES, "report"), required=True)
    parser.add_argument("--out", default="output/ultimate_blend")
    parser.add_argument("--jobs", type=int, default=8)
    args: Any = parser.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for stage in args.stage:
        if stage == "report":
            print(report(out))
        else:
            run_stage(stage, out, args.jobs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
