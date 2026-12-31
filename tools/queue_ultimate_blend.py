#!/usr/bin/env python
"""
The Ultimate-Blend study (docs/research/ultimate-blend.md) as web-UI runs, so
its results are in Run History and in the warehouse's sim_results.duckdb.

    python tools/queue_ultimate_blend.py --dry-run          # what would be queued
    python tools/queue_ultimate_blend.py                    # books, then final
    python tools/queue_ultimate_blend.py --round library    # the whole library

tools/probe_ultimate_blend.py measures the study in its own files, which no page
reads. This hands the same configurations to the server's queue. Three rounds:

  books    every book of the study's main table, over the whole history and as a
           fresh account over each of its 23 five-year windows
  final    every pair that lasted to the end of the library race, the same way;
           one run per buy rule, grid and window, with its sells as the rows
  library  everything the race could measure, over its three hard windows

Names: "blend study | <algorithm> | STQQQ 2007-2011". Filter Run History by a window
to rank algorithms on it. Names already in Run History or the queue are skipped,
so a second call continues the first.

THE NUMBERS ARE CLOSE TO THE STUDY'S, NOT EQUAL. A browser run has no trading
costs (worth 3-4 points a year to the busiest grids, 1-2 to the exposure books),
starts with $100,000, and trades one fund: STQQQ, whose 2016-2026 is simulated
too, where the study joins it to the real TQQQ. Windows from 2016 on are
therefore also run on TQQQ. Its drawdown is measured minute by minute and the
study's at daily closes, so it reads deeper. Fills are causal and cash earns
nothing, as in the study.
"""

from __future__ import annotations

import argparse
import re
import sys
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

_TOOLS = Path(__file__).resolve().parent
for path in (_TOOLS, _TOOLS.parent):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from sweep_brute_force import FILL, RANK_BY, _get, _post, already_handled

CAMPAIGN = "blend study"
SIMULATED, REAL = "STQQQ", "TQQQ"
REAL_FROM = 2016
EVERYTHING = 10_000_000  # the backtest page's "everything" bars option
# The study's accounts open a year before they are scored; the server warms a
# strategy up on the sessions before its window instead.
SCORED = tuple(range(2000, 2023))
HARD = (2000, 2007, 2017)
# No trained model here, or outside series the warehouse does not hold; and the
# sells that replace the target bayesian_dual_scale estimates, which it refuses.
UNMEASURABLE = re.compile(
    r"ml_|rk(168|204|212|217|221|293|311)_|.* x tft_take_profit "
    r"|bayesian_dual_scale x (scale_out|scale_out_trail|vol_scaled_target) "
)
# The pairs that finished all 23 windows of the race: buy, step/target, sells.
URSP_SELLS = (
    "age_decay daily_harvest daily_ultimate_exit fixed_target inventory_pressure regime_exit "
    "regime_exit_partial scale_out signal_take_profit ultimate_exit vol_scaled_target"
)
FINAL = (
    ("ultimate_ursp", "0.00075/0.3", URSP_SELLS),
    ("ultimate_ursp", "0.005/0.05", URSP_SELLS),
    (
        "ultimate_blend",
        "0.00075/0.3",
        "age_decay daily_harvest daily_ultimate_exit regime_exit regime_exit_partial scale_out "
        "scale_out_trail ultimate_exit",
    ),
    (
        "ultimate_blend",
        "0.005/0.05",
        "age_decay daily_harvest daily_ultimate_exit fixed_target inventory_pressure regime_exit "
        "regime_exit_partial scale_out scale_out_trail signal_take_profit ultimate_exit",
    ),
    ("daily_ultimate", "0.00075/0.3", "scale_out scale_out_trail"),
    ("daily_ultimate", "0.005/0.05", "scale_out scale_out_trail trailing ursp_rebalance"),
    (
        "rk115_ema_pullback",
        "0.00075/0.3",
        "daily_ultimate_exit regime_exit signal_take_profit ultimate_exit",
    ),
    ("rk208_avwap", "0.00075/0.3", "regime_exit"),
    ("rk300_fracdiff", "0.00075/0.3", "regime_exit ultimate_exit"),
    ("rk62_ma_cross", "0.00075/0.3", "rsp_rebalance"),
    ("rk79_gap", "0.00075/0.3", "scale_out_trail trailing"),
    ("ultimate", "0.00075/0.3", "scale_out_trail"),
)


def windows() -> list[tuple[str, int | None]]:
    """(fund, first scored year), the whole history as None."""
    fresh = [(SIMULATED, year) for year in SCORED]
    return [(SIMULATED, None), (REAL, None), *fresh, *((REAL, y) for y in SCORED if y >= REAL_FROM)]


def _body(label: str, fund: str, year: int | None, book: tuple) -> dict:
    model, params, step, target = book
    when = f"{year}-{year + 4}" if year else "all years"
    return {
        "name": f"{CAMPAIGN} | {label} | {fund} {when}",
        "tickers": [fund],
        "grid_steps": [step],
        "targets": [target],
        "model": model,
        "params": params,
        "fill": FILL,
        "intrabar_fill": "causal",
        "cash_yield_pct": 0.0,
        "rank_by": RANK_BY,
        "limit": EVERYTHING,
        "local_only": True,
        **({"start": f"{year}-01-01", "end": f"{year + 4}-12-31"} if year else {}),
    }


def _together(library: dict, buy: str, grid: str, sells: list[str]) -> tuple:
    """One buy rule on one grid with several sells, a row each."""
    pairs = [library[f"{buy} x {sell} {grid}"] for sell in sells]
    _, first, step, target = pairs[0]
    return "composed", {"buy": [first["buy"]], "sell": [p[1]["sell"] for p in pairs]}, step, target


def plan(rounds: list[str]) -> list[dict]:
    import probe_ultimate_blend as study

    out: list[dict] = []
    if "books" in rounds:
        for name, book in study.books().items():
            out += [_body(name, fund, year, book) for fund, year in windows()]
    library = study.library() if {"final", "library"} & set(rounds) else {}
    if "final" in rounds:
        for buy, grid, sells in FINAL:
            book = _together(library, buy, grid, sells.split())
            out += [_body(f"{buy} x sells {grid}", *w, book) for w in windows()]
    if "library" in rounds:
        measurable = [name for name in library if not UNMEASURABLE.match(name)]
        grouped: dict[tuple[str, str], list[str]] = {}
        for name in measurable:
            buy, pair, rest = name.partition(" x ")
            if pair:
                sell, grid = rest.split(" ")
                grouped.setdefault((buy, grid), []).append(sell)
            else:
                out += [_body(name, SIMULATED, year, library[name]) for year in HARD]
        for (buy, grid), sells in grouped.items():
            book = _together(library, buy, grid, sells)
            out += [_body(f"{buy} x every sell {grid}", SIMULATED, year, book) for year in HARD]
    # the library holds two of the books again, configured the same
    return list({body["name"]: body for body in out}.values())


def configurations(body: dict) -> int:
    return len(body["params"]["sell"]) if isinstance(body["params"].get("sell"), list) else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Queue the Ultimate-Blend study on the server.")
    parser.add_argument("--api", default="http://127.0.0.1:8000")
    parser.add_argument(
        "--round", nargs="+", choices=("books", "final", "library"), default=["books", "final"]
    )
    parser.add_argument("--only", help="only runs whose name contains this")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    bodies = [b for b in plan(args.round) if not args.only or args.only in b["name"]]

    def check(body: dict) -> list:
        return _post(args.api, "/api/backtest/validate", body).get("errors") or []

    try:
        have = {f["ticker"] for f in _get(args.api, "/api/backtest/funds")["funds"] if f.get("ok")}
        if missing := {SIMULATED, REAL} - have:
            print(f"the server's warehouse lacks {sorted(missing)}", file=sys.stderr)
            return 1
        with ThreadPoolExecutor(max_workers=12) as pool:
            verdicts = list(pool.map(check, bodies))
    except urllib.error.URLError as exc:
        print(f"UNREACHABLE {args.api}: {getattr(exc, 'reason', exc)}", file=sys.stderr)
        return 1
    valid = [b for b, errors in zip(bodies, verdicts, strict=True) if not errors]
    for body, errors in zip(bodies, verdicts, strict=True):
        if errors:
            print(f"refused: {body['name']}: {str(errors[0])[:160]}")
    print(f"{len(valid)} runs, {sum(map(configurations, valid)):,} configurations")
    if args.dry_run:
        print("--dry-run: nothing queued.")
        return 0

    skip = already_handled(args.api)
    queued = 0
    for body in valid:
        if body["name"] in skip:
            continue
        _post(args.api, "/api/backtest/runs", body)
        queued += 1
    print(f"{queued} queued, {len(valid) - queued} already there. The server owns them now.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
