#!/usr/bin/env python
"""
The Dec 2026 - Apr 2027 forecast window, measured: every candidate book on
many draws of each of the forecast's four branches (tools/build_forecast_paths.py),
through the real engine, the way the web server runs a windowed backtest
(the window's minutes, the history before it as the strategy's warm-up).
docs/research/forecast-window-2027.md reads the results.

    python tools/probe_forecast_window.py --seeds 12 --jobs 8      # every book, 12 draws a branch
    python tools/probe_forecast_window.py --books forecast_window daily_harvest_60 --seeds 40
    python tools/probe_forecast_window.py --report                  # the tables from results.jsonl

A draw is a seed whose path fits its branch's ranges (build_forecast_paths.fits);
draw 0 of each branch is the canonical path the warehouse's FTQQQ_<BRANCH>_2027
holds. Results append to <out>/results.jsonl, one row a (book, branch, draw),
and a rerun skips rows already there.

The account is the report's: $300,000, whole shares, the engine's intrabar
causal fills and dynamic slippage, and idle cash earning 4% a year (the
report's T-bill assumption, fed funds 4.00-4.25%). The forecast's expected
result is each branch's mean weighted by the report's branch weights
(20 / 35 / 30 / 15).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import cache
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parent.parent
for _p in (_REPO_ROOT, _REPO_ROOT / "tools"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import yaml

CASH = 300_000.0
CASH_YIELD = 0.04
# Scratch: draws are rebuilt from their seeds, and the doc keeps the tables.
# --out sets it, through the environment so the pool's workers see it too.
OUT = Path(
    __import__("os").environ.get("VAI_FORECAST_WINDOW_OUT")
    or Path(__import__("tempfile").gettempdir()) / "forecast_window"
)
TZ = "America/New_York"
SLIPPAGE = {"model_type": "dynamic_slippage", "base_bps": 0.5, "vol_multiplier": 0.3}


def _yaml_book(path: str, **over: Any) -> dict:
    cfg = yaml.safe_load((_REPO_ROOT / path).read_text())
    params = dict(cfg["strategy"]["strategy_params"])
    params.pop("forecast_from_db", None)  # no report database in a synthetic window
    params.update(over.pop("params", {}))
    return {
        "strategy_id": cfg["strategy"]["strategy_id"],
        "params": params,
        "step": over.get("step", cfg["grid"]["steps"][0]),
        "target": over.get("target", cfg["grid"]["profit_targets"][0]),
    }


def books() -> dict[str, dict]:
    """Every candidate: the committed books as their configs hold them, and
    the forecast's own book (research/strategies/forecast_window_sizing.py)."""
    from research.strategies.param_schema import STRATEGY_DEFAULTS

    out = {
        "ultimate": _yaml_book("config/ultimate_tqqq.yaml"),
        "daily_ultimate": _yaml_book("config/daily_ultimate_tqqq.yaml"),
        "reserve": _yaml_book("config/daily_ultimate_reserve_tqqq.yaml"),
        "forecast_harvest": _yaml_book("config/forecast_harvest_tqqq.yaml"),
        "daily_harvest_60": _yaml_book("config/daily_harvest_60_dd_forecast_tqqq.yaml"),
        "daily_harvest_70": _yaml_book("config/daily_harvest_70_dd_forecast_tqqq.yaml"),
        "champion_grid": {
            "strategy_id": "hf_local_reference",
            "params": dict(STRATEGY_DEFAULTS["hf_local_reference"]),
            "step": 0.00075,
            "target": 0.3,
        },
    }
    if "forecast_window" in STRATEGY_DEFAULTS:
        out["forecast_window"] = {
            "strategy_id": "forecast_window",
            "params": dict(STRATEGY_DEFAULTS["forecast_window"]),
            "step": FORECAST_WINDOW_STEP,
            "target": FORECAST_WINDOW_TARGET,
        }
    return out


# The forecast book's grid (the backtest page's step and target fields).
FORECAST_WINDOW_STEP = 0.002
FORECAST_WINDOW_TARGET = 0.2


# --------------------------------------------------------------- data


@cache
def warm_up_daily():
    """Real TQQQ's sessions before the window, as the server hands a windowed
    run's strategy its warm-up (server/backtest.warm_up_history)."""
    import pandas as pd
    from build_forecast_paths import _real

    from research.strategies.natr_regime import daily_bars

    history = _real("TQQQ")
    daily = daily_bars(history)
    daily["volume"] = history["volume"].resample("1D").sum().reindex(daily.index)
    return daily[daily.index < pd.Timestamp("2026-12-12", tz=daily.index.tz)]


@cache
def draw_seeds(branch: str, n: int) -> tuple[int, ...]:
    """Draw 0 is the canonical path; the rest are the next fitting seeds
    from an independent stream."""
    from build_forecast_paths import BRANCHES, seed_for

    b = BRANCHES[branch]
    seeds = [seed_for(b)]
    start = 10_000 * (list(BRANCHES).index(branch) + 1)
    while len(seeds) < n:
        s = seed_for(b, start)
        seeds.append(s)
        start = s + 1
    return tuple(seeds)


PATHS = OUT / "paths"


def _path_file(branch: str, seed: int) -> Path:
    return PATHS / f"{branch}_{seed}"


def frame_for(branch: str, seed: int):
    """The draw's window minutes and statistics, built once and kept under
    <out>/paths (a draw is deterministic in its seed)."""
    import pandas as pd
    from build_forecast_paths import BRANCHES, window_bars

    base = _path_file(branch, seed)
    pkl, meta = base.with_suffix(".pkl"), base.with_suffix(".json")
    if pkl.exists() and meta.exists():
        return pd.read_pickle(pkl), json.loads(meta.read_text())
    bars, stats = window_bars(BRANCHES[branch], seed)
    base.parent.mkdir(parents=True, exist_ok=True)
    bars.to_pickle(pkl)
    meta.write_text(json.dumps(stats))
    return bars, stats


# --------------------------------------------------------------- one run


def config(book: dict) -> dict:
    from research.strategies.strategy_registry import may_realize_loss

    return {
        "strategy": {"strategy_id": book["strategy_id"], "strategy_params": book["params"]},
        "grid": {"steps": [book["step"]], "profit_targets": [book["target"]]},
        "backtest": {"symbol": "TQQQ", "initial_cash": CASH},
        "costs": SLIPPAGE,
        "risk": {},
        "search": {"strategy": "grid", "rank_by": "Total Return %"},
        "execution": {
            "on_flat_reentry": "stale_reference",
            "intrabar_priority": "sell_first",
            "fill_model": "intrabar",
            "intrabar_fill": "causal",
            "enforce_no_loss": True,
            "allow_signal_exit": may_realize_loss(book["strategy_id"], book["params"]),
            "cash_yield_pct": CASH_YIELD,
        },
        "output": {"return_full_results": False},
    }


def run(book_name: str, book: dict, branch: str, draw: int, seed: int) -> dict:
    import pandas as pd

    from engine.core.config import BacktestConfig
    from research.optimization.optimization_controller import OptimizationController
    from research.strategies.strategy_registry import resolve_strategy, session_bars

    started = time.time()
    cfg = BacktestConfig.from_dict(config(book))
    cls = resolve_strategy(cfg.strategy.strategy_id)
    bars, stats = frame_for(branch, seed)
    frame = session_bars(cls, bars, cfg.strategy.strategy_params)
    kwargs = cfg.to_run_sweep_kwargs(cls)
    kwargs.update(n_jobs=1, return_full_results=False, symbol="TQQQ")
    if callable(getattr(cls, "warm_up", None)):
        kwargs["warm_up_daily"] = warm_up_daily()
    out: dict[str, Any] = {
        "book": book_name,
        "branch": branch,
        "draw": draw,
        "seed": seed,
        "path": {k: v for k, v in stats.items() if k != "template_sessions"},
    }

    class Sink:
        def open_sweep(self, **_):
            return "probe_forecast_window"

        def record(self, *, row, sim_result, elapsed_ms):
            curve = sim_result.equity_curve
            idx = pd.DatetimeIndex(curve.index).tz_convert(TZ).tz_localize(None)
            daily = pd.Series(curve.to_numpy(float), index=idx).groupby(idx.normalize()).last()
            if len(daily) and row.get("Final Equity") is not None:
                daily.iloc[-1] = float(row["Final Equity"])
            eq = daily.to_numpy(float)
            peak = pd.Series(eq).cummax().to_numpy()
            out["metrics"] = {
                "return_pct": round((eq[-1] / CASH - 1) * 100, 3),
                "max_dd_pct": round(float(((peak - eq) / peak).max()) * 100, 3),
                "low_pct": round((eq.min() / CASH - 1) * 100, 3),
                "trades": row.get("Trade Count"),
                "signal_exits": row.get("Signal Exit Count"),
            }
            out["equity"] = [round(float(v), 2) for v in eq]
            diag = getattr(sim_result, "strategy_diagnostics", None) or row.get("diagnostics")
            if isinstance(diag, dict):
                out["diagnostics"] = {
                    k: v for k, v in diag.items() if isinstance(v, (int, float, str, bool))
                }

        def close_sweep(self):
            pass

    OptimizationController(historical_data=frame).run_sweep(**kwargs, result_sink=Sink())
    out["elapsed_s"] = round(time.time() - started, 1)
    return out


def buy_and_hold(branch: str, draw: int, seed: int) -> dict:
    """TQQQ bought at the window's first open in whole shares, cash at 4%."""
    from tools.build_stqqq import regular_closes

    bars, stats = frame_for(branch, seed)
    first = float(bars["open"].iloc[0])
    shares = math.floor(CASH / first)
    cash = CASH - shares * first
    closes = regular_closes(bars).to_numpy(float)
    days = len(closes)
    eq = [shares * c + cash * (1 + CASH_YIELD) ** ((i + 1) / 252) for i, c in enumerate(closes)]
    import numpy as np

    eq = np.array(eq)
    peak = np.maximum.accumulate(eq)
    return {
        "book": "buy_and_hold",
        "branch": branch,
        "draw": draw,
        "seed": seed,
        "path": {k: v for k, v in stats.items() if k != "template_sessions"},
        "metrics": {
            "return_pct": round((eq[-1] / CASH - 1) * 100, 3),
            "max_dd_pct": round(float(((peak - eq) / peak).max()) * 100, 3),
            "low_pct": round((eq.min() / CASH - 1) * 100, 3),
            "trades": 1,
            "sessions": days,
        },
        "equity": [round(float(v), 2) for v in eq],
    }


# --------------------------------------------------------------- real history

# Every "fresh correction" since STQQQ begins: the first close 12-20% below the
# Nasdaq-100 (QQQ) record after the index had been within 10% of it, the
# window the next 95 sessions -- the report's conditional state ("starting
# 12-20% below the record"), found by analog_starts(). Then the report's own
# stress windows, which a fresh-correction filter cannot find because the
# drawdown never re-arms: the 2000 and 2008 busts, 2022's hiking bear, and
# the live 2026 decline. STQQQ before 2016 (its minutes synthetic from daily
# bars), TQQQ after. Each runs with its own anchor: the forecast book's
# window_from is the analog's first session, so its branch lines are the
# report's, applied to a market that did not read the report.
ANALOGS: tuple[tuple[str, str, str, str], ...] = (
    ("2000-01 V-then-bust", "STQQQ", "2000-01-07", "2000-05-23"),
    ("2014-10 dip", "STQQQ", "2014-10-13", "2015-02-27"),
    ("2015-08 flash crash", "STQQQ", "2015-08-25", "2016-01-08"),
    ("2016-01 range", "TQQQ", "2016-01-19", "2016-06-02"),
    ("2018-10 hike selloff", "TQQQ", "2018-10-30", "2019-03-19"),
    ("2020-02 covid", "TQQQ", "2020-02-28", "2020-07-14"),
    ("2020-09 dip", "TQQQ", "2020-09-24", "2021-02-09"),
    ("2022-01 hiking bear", "TQQQ", "2022-01-24", "2022-06-08"),
    ("2023-10 dip", "TQQQ", "2023-10-26", "2024-03-13"),
    ("2024-08 carry unwind", "TQQQ", "2024-08-06", "2024-12-18"),
    ("2025-03 tariff crash", "TQQQ", "2025-03-11", "2025-07-25"),
    ("stress 2000-03 bust", "STQQQ", "2000-03-28", "2000-08-10"),
    ("stress 2000-09 bust", "STQQQ", "2000-09-05", "2001-01-18"),
    ("stress 2008-09 credit", "STQQQ", "2008-09-02", "2009-01-16"),
    ("stress 2022-04 bear leg", "TQQQ", "2022-04-04", "2022-08-16"),
    ("stress 2022-08 bear leg", "TQQQ", "2022-08-17", "2022-12-30"),
    ("stress 2026-10 decline", "TQQQ", "2026-10-06", "2026-12-11"),
)


@cache
def _fund(fund: str):
    from engine.warehouse.bars import load_frame

    frame = load_frame(fund)
    if frame.empty:  # a lock held past load_frame's wait reads as "no data"
        raise RuntimeError(f"{fund}: the warehouse returned no bars (locked or absent); retry")
    return frame[["open", "high", "low", "close", "volume"]].astype(float)


def analog_frame(fund: str, start: str, end: str):
    import pandas as pd

    from research.strategies.natr_regime import daily_bars

    full = _fund(fund)
    lo = pd.Timestamp(start, tz="UTC")
    hi = pd.Timestamp(end, tz="UTC") + pd.Timedelta(days=1)
    window = full[(full.index >= lo) & (full.index < hi)]
    history = full[full.index < window.index[0]]
    daily = daily_bars(history)
    daily["volume"] = history["volume"].resample("1D").sum().reindex(daily.index)
    return window, daily


def run_analog(book_name: str, book: dict, analog: tuple) -> dict:
    import numpy as np
    import pandas as pd

    from engine.core.config import BacktestConfig
    from research.optimization.optimization_controller import OptimizationController
    from research.strategies.strategy_registry import resolve_strategy, session_bars
    from tools.build_stqqq import regular_closes

    name, fund, start, end = analog
    window, daily = analog_frame(fund, start, end)
    out: dict[str, Any] = {"book": book_name, "branch": f"ANALOG:{name}", "draw": 0, "seed": 0}
    out["path"] = {"fund": fund, "start": start, "end": end}
    if book_name == "buy_and_hold":
        first = float(window["open"].iloc[0])
        shares = math.floor(CASH / first)
        cash = CASH - shares * first
        closes = regular_closes(window).to_numpy(float)
        eq = np.array(
            [shares * c + cash * (1 + CASH_YIELD) ** ((i + 1) / 252) for i, c in enumerate(closes)]
        )
        peak = np.maximum.accumulate(eq)
        out["metrics"] = {
            "return_pct": round((eq[-1] / CASH - 1) * 100, 3),
            "max_dd_pct": round(float(((peak - eq) / peak).max()) * 100, 3),
        }
        return out
    book = {**book, "params": dict(book["params"])}
    if book["strategy_id"] == "forecast_window":
        book["params"]["window_from"] = start
    if "trade_from" in book["params"]:
        book["params"]["trade_from"] = start
    cfg = BacktestConfig.from_dict(config(book))
    cls = resolve_strategy(cfg.strategy.strategy_id)
    frame = session_bars(cls, window, cfg.strategy.strategy_params)
    kwargs = cfg.to_run_sweep_kwargs(cls)
    kwargs.update(n_jobs=1, return_full_results=False, symbol=fund)
    if callable(getattr(cls, "warm_up", None)):
        kwargs["warm_up_daily"] = daily

    class Sink:
        def open_sweep(self, **_):
            return "probe_forecast_window"

        def record(self, *, row, sim_result, elapsed_ms):
            curve = sim_result.equity_curve
            idx = pd.DatetimeIndex(curve.index).tz_convert(TZ).tz_localize(None)
            d = pd.Series(curve.to_numpy(float), index=idx).groupby(idx.normalize()).last()
            if len(d) and row.get("Final Equity") is not None:
                d.iloc[-1] = float(row["Final Equity"])
            eq = d.to_numpy(float)
            peak = np.maximum.accumulate(eq)
            out["metrics"] = {
                "return_pct": round((eq[-1] / CASH - 1) * 100, 3),
                "max_dd_pct": round(float(((peak - eq) / peak).max()) * 100, 3),
                "trades": row.get("Trade Count"),
                "signal_exits": row.get("Signal Exit Count"),
            }

        def close_sweep(self):
            pass

    OptimizationController(historical_data=frame).run_sweep(**kwargs, result_sink=Sink())
    return out


def analog_report(rows: list[dict]) -> str:
    import numpy as np

    rows = [r for r in rows if str(r.get("branch", "")).startswith("ANALOG:") and "metrics" in r]
    books_ = sorted({r["book"] for r in rows})
    names = [a[0] for a in ANALOGS]
    cell = {(r["book"], r["branch"][7:]): r["metrics"] for r in rows}
    head = "| window | " + " | ".join(books_) + " |"
    lines = [head, "|---|" + "---:|" * len(books_)]
    for n in names:
        vals = []
        for b in books_:
            m = cell.get((b, n))
            vals.append("--" if m is None else f"{m['return_pct']:+.1f} ({m['max_dd_pct']:.0f})")
        lines.append(f"| {n} | " + " | ".join(vals) + " |")
    for label, keep in (
        ("mean, fresh corrections", lambda n: not n.startswith("stress")),
        ("mean, stress windows", lambda n: n.startswith("stress")),
        ("mean, all", lambda n: True),
    ):
        vals = []
        for b in books_:
            ms = [cell[(b, n)] for n in names if keep(n) and (b, n) in cell]
            if not ms:
                vals.append("--")
                continue
            ret = np.mean([m["return_pct"] for m in ms])
            dd = np.mean([m["max_dd_pct"] for m in ms])
            worst = max(m["max_dd_pct"] for m in ms)
            vals.append(f"{ret:+.1f} ({dd:.0f}; worst {worst:.0f})")
        lines.append(f"| **{label}** | " + " | ".join(vals) + " |")
    return "\n".join(lines)


def _task(args):
    book_name, book, branch, draw, seed = args
    if branch.startswith("ANALOG:"):
        analog = next(a for a in ANALOGS if a[0] == branch[7:])
        return run_analog(book_name, book, analog)
    if book_name == "buy_and_hold":
        return buy_and_hold(branch, draw, seed)
    return run(book_name, book, branch, draw, seed)


# --------------------------------------------------------------- report

WEIGHTS = {"BULL": 0.20, "RANGE": 0.35, "BEAR": 0.30, "CRASH": 0.15}


def load(out: Path) -> list[dict]:
    path = out / "results.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def summary(rows: list[dict]) -> dict[str, dict]:
    import numpy as np

    by: dict[str, dict[str, list]] = {}
    for r in rows:
        if "metrics" not in r:
            continue
        by.setdefault(r["book"], {}).setdefault(r["branch"], []).append(r)
    table = {}
    for book, branches in by.items():
        line: dict[str, Any] = {}
        expected = 0.0
        dd_expected = 0.0
        complete = True
        for b, w in WEIGHTS.items():
            rs = branches.get(b, [])
            if not rs:
                complete = False
                continue
            ret = np.array([r["metrics"]["return_pct"] for r in rs])
            dd = np.array([r["metrics"]["max_dd_pct"] for r in rs])
            canon = [r for r in rs if r["draw"] == 0]
            line[b] = {
                "n": len(rs),
                "mean": round(float(ret.mean()), 2),
                "p10": round(float(np.percentile(ret, 10)), 2),
                "p90": round(float(np.percentile(ret, 90)), 2),
                "dd_mean": round(float(dd.mean()), 2),
                "dd_max": round(float(dd.max()), 2),
                "canonical": canon[0]["metrics"]["return_pct"] if canon else None,
            }
            expected += w * float(ret.mean())
            dd_expected += w * float(dd.mean())
        line["expected_pct"] = round(expected, 2) if complete else None
        line["expected_dd_pct"] = round(dd_expected, 2) if complete else None
        table[book] = line
    return table


def report(out: Path) -> str:
    table = summary(load(out))
    order = sorted(table, key=lambda k: -(table[k]["expected_pct"] or -1e9))
    lines = [
        "| book | expected (weighted) | exp. max DD | BULL mean (p10..p90) | RANGE | BEAR | CRASH | worst DD |",
        "|---|---:|---:|---|---|---|---|---:|",
    ]
    for k in order:
        t = table[k]

        def cell(b, t=t):
            c = t.get(b)
            return f"{c['mean']:+.1f} ({c['p10']:+.1f}..{c['p90']:+.1f})" if c else "--"

        worst = max((t[b]["dd_max"] for b in WEIGHTS if b in t), default=float("nan"))
        e = t["expected_pct"]
        d = t["expected_dd_pct"]
        lines.append(
            f"| {k} | {'--' if e is None else f'{e:+.2f}%'} | {'--' if d is None else f'{d:.1f}%'} | "
            f"{cell('BULL')} | {cell('RANGE')} | {cell('BEAR')} | {cell('CRASH')} | {worst:.1f}% |"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--books", nargs="+", help="default: every book and buy-and-hold")
    parser.add_argument("--branches", nargs="+", default=list(WEIGHTS))
    parser.add_argument("--seeds", type=int, default=8, help="draws per branch (draw 0 canonical)")
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--out", default=str(OUT))
    parser.add_argument("--report", action="store_true")
    parser.add_argument("--analogs", action="store_true", help="real history instead of draws")
    parser.add_argument("--rerun", action="store_true", help="replace these books' rows")
    parser.add_argument(
        "--variant",
        action="append",
        default=[],
        metavar="NAME=JSON",
        help='an ad-hoc book: {"base": <book>, "params": {...}, "step": s, "target": t}',
    )
    args = parser.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    global PATHS
    PATHS = out / "paths"
    __import__("os").environ["VAI_FORECAST_WINDOW_OUT"] = str(out)
    if args.report:
        print(report(out))
        print()
        print(analog_report(load(out)))
        return 0
    catalog = books()
    for item in args.variant:
        name, _, raw = item.partition("=")
        spec = json.loads(raw)
        base = dict(catalog[spec.get("base", "daily_harvest_60")])
        if spec.get("strategy_id") == "composed":
            # A composition names its own sides, each at its committed defaults
            # (what the web's composed form and tools/sweep_composed.py send).
            from research.composition.catalog import defaults_for

            sides = {}
            for side in ("buy", "sell"):
                raw = dict(spec["params"][side])
                raw["params"] = {**defaults_for(side, raw["id"]), **raw.get("params", {})}
                sides[side] = raw
            base["params"] = sides
        else:
            base["params"] = {**base["params"], **spec.get("params", {})}
        if "strategy_id" in spec:
            base["strategy_id"] = spec["strategy_id"]
        for key in ("step", "target"):
            if key in spec:
                base[key] = spec[key]
        catalog[name] = base
    names = args.books or ["buy_and_hold", *catalog]
    if args.variant and not args.books:
        names = [item.partition("=")[0] for item in args.variant]
    done = load(out)
    if args.rerun:
        keep = [r for r in done if r["book"] not in names]
        (out / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in keep))
        done = keep
    have = {(r["book"], r["branch"], r["draw"]) for r in done}
    tasks = []
    if args.analogs:
        for analog in ANALOGS:
            for name in names:
                if (name, f"ANALOG:{analog[0]}", 0) not in have:
                    tasks.append((name, catalog.get(name, {}), f"ANALOG:{analog[0]}", 0, 0))
    else:
        for branch in args.branches:
            for draw, seed in enumerate(draw_seeds(branch, args.seeds)):
                for name in names:
                    if (name, branch, draw) not in have:
                        tasks.append((name, catalog.get(name, {}), branch, draw, seed))
    print(f"{len(tasks)} runs to do ({len(have)} done)", flush=True)
    for branch, seed in sorted({(t[2], t[4]) for t in tasks if not t[2].startswith("ANALOG:")}):
        frame_for(branch, seed)  # each draw built once, here, before the pool reads it
    started = time.time()
    with (
        ProcessPoolExecutor(max_workers=args.jobs) as pool,
        (out / "results.jsonl").open("a") as fh,
    ):
        futures = {pool.submit(_task, t): t for t in tasks}
        for n, fut in enumerate(as_completed(futures), 1):
            t = futures[fut]
            try:
                row = fut.result()
            except Exception as exc:  # one failed run never ends the stage
                row = {"book": t[0], "branch": t[2], "draw": t[3], "seed": t[4], "error": repr(exc)}
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            m = row.get("metrics") or {}
            print(
                f"[{n}/{len(tasks)} {time.time() - started:.0f}s] {t[0]} {t[2]}#{t[3]}: "
                f"{m.get('return_pct', float('nan')):+.2f}% DD {m.get('max_dd_pct', float('nan')):.1f}%"
                + (f" ERROR {row['error'][:200]}" if "error" in row else ""),
                flush=True,
            )
    print(analog_report(load(out)) if args.analogs else report(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
