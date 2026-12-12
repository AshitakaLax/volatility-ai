#!/usr/bin/env python
"""
Queue the Forecast Window study's backtests on the web server, so every one is
in Run History and opens on the Results page (year by year, beside buy and
hold) -- docs/research/forecast-window-2027.md.

    python tools/submit_forecast_window.py --dry-run     # the plan
    python tools/submit_forecast_window.py               # queue it, at the front

Two sets, each run one configuration:

  BRANCHES  every book on each of the forecast's four branch funds
            (FTQQQ_<BRANCH>_2027, tools/build_forecast_paths.py --ingest),
            from 2026-12-14: the forecast's window.
  HISTORY   the forecast books beside Ultimate and Daily Harvest on real
            windows that started from the report's state (12-20% below the
            record) or are its stress tests, each with its own window_from.

The runs are moved to the front of the queue (op "next"), local to this
machine, and named "<fund> forecast window 2026-12 causal -- <book>"; a rerun
skips names already in Run History or the queue.

FILLS. Causal by default (--intrabar-fill), the research protocol's booking:
a price the bar traded, no buy level from the bar it fills on. Under the
server's default "level" booking the forecast book's turbulent grid sizes a
buy at a stale level far above the market, reads the index from that price,
caps itself shut and stops for weeks -- a booking artefact, not the strategy
(docs/research/forecast-window-2027.md, "Browser runs"). The first 56 runs,
named without "causal", were level; --intrabar-fill level reproduces them.
"""

from __future__ import annotations

import argparse
import sys
import urllib.error
from pathlib import Path

_TOOLS = Path(__file__).resolve().parent
for _p in (_TOOLS, _TOOLS.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import yaml
from sweep_brute_force import _post, already_handled

CAMPAIGN = "forecast window 2026-12"
CASH_YIELD = 0.04  # the report's T-bill assumption
BRANCH_FUNDS = ("FTQQQ_BULL_2027", "FTQQQ_RANGE_2027", "FTQQQ_BEAR_2027", "FTQQQ_CRASH_2027")
WINDOW = ("2026-12-14", "2027-04-30")

# The forecast book's three profiles (the doc's "Profiles"): the cap schedules
# in the Nasdaq-100's move since the anchor.
PROFILES = {
    "aggressive": {},  # the committed defaults (param_schema STRATEGY_DEFAULTS)
    "balanced": {
        "cap_range": "-0.05:0.45,0.0:0.35,0.06:0.05",
        "cap_bull": "0.0:0.8",
        "cap_bear": "-0.12:0.3,-0.05:0.2",
        "cap_crash": "-0.25:0.2,-0.12:0.1",
    },
    "conservative": {
        "cap_range": "-0.05:0.25,0.0:0.18,0.06:0.03",
        "cap_bull": "0.0:0.5",
        "cap_bear": "-0.12:0.15,-0.05:0.1",
        "cap_crash": "-0.25:0.1,-0.12:0.05",
    },
}

HISTORY = (
    ("2018-10 hike selloff", "TQQQ", "2018-10-30", "2019-03-19"),
    ("2020-02 covid", "TQQQ", "2020-02-28", "2020-07-14"),
    ("2022-01 hiking bear", "TQQQ", "2022-01-24", "2022-06-08"),
    ("2025-03 tariff crash", "TQQQ", "2025-03-11", "2025-07-25"),
    ("stress 2008-09 credit", "STQQQ", "2008-09-02", "2009-01-16"),
    ("stress 2026-10 decline", "TQQQ", "2026-10-06", "2026-12-11"),
)


def _yaml(path: str) -> tuple[str, dict, float, float]:
    cfg = yaml.safe_load((_TOOLS.parent / path).read_text())
    params = dict(cfg["strategy"]["strategy_params"])
    params.pop("forecast_from_db", None)  # no report database for these windows
    return (
        cfg["strategy"]["strategy_id"],
        params,
        cfg["grid"]["steps"][0],
        cfg["grid"]["profit_targets"][0],
    )


def books(window_from: str, window_until: str) -> dict[str, tuple[str, dict, float, float]]:
    from research.strategies.param_schema import STRATEGY_DEFAULTS

    out = {}
    for name, caps in PROFILES.items():
        params = {
            **STRATEGY_DEFAULTS["forecast_window"],
            **caps,
            "window_from": window_from,
            "window_until": window_until,
        }
        out[f"forecast_window {name}"] = ("forecast_window", params, 0.002, 0.2)
    out["ultimate"] = _yaml("config/ultimate_tqqq.yaml")
    out["daily_harvest_dd 60"] = _yaml("config/daily_harvest_60_dd_forecast_tqqq.yaml")
    out["forecast_harvest"] = _yaml("config/forecast_harvest_tqqq.yaml")
    out["daily_ultimate"] = _yaml("config/daily_ultimate_tqqq.yaml")
    out["daily_ultimate reserve"] = _yaml("config/daily_ultimate_reserve_tqqq.yaml")
    return out


def body(
    fund: str, label: str, book: tuple, start: str, end: str, intrabar_fill: str = "causal"
) -> dict:
    model, params, step, target = book
    tag = "" if intrabar_fill == "level" else f" {intrabar_fill}"
    return {
        "name": f"{fund} {CAMPAIGN}{tag} -- {label}",
        "tickers": [fund],
        "grid_steps": [step],
        "targets": [target],
        "model": model,
        "params": params,
        "fill": "intrabar",
        **({} if intrabar_fill == "level" else {"intrabar_fill": intrabar_fill}),
        "cash_yield_pct": CASH_YIELD,
        "rank_by": "Total Return %",
        "start": start,
        "end": end,
        "limit": 10_000_000,
        "local_only": True,
    }


def plan(
    history_books=(
        "forecast_window aggressive",
        "forecast_window balanced",
        "ultimate",
        "daily_harvest_dd 60",
    ),
    intrabar_fill: str = "causal",
) -> list[dict]:
    out = []
    for fund in BRANCH_FUNDS:
        for label, book in books(*WINDOW).items():
            out.append(body(fund, label, book, *WINDOW, intrabar_fill))
    for name, fund, start, end in HISTORY:
        catalog = books(start, end)
        for label in history_books:
            out.append(body(fund, f"{name}: {label}", catalog[label], start, end, intrabar_fill))
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--api", default="http://127.0.0.1:8000")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--branches-only", action="store_true")
    parser.add_argument(
        "--intrabar-fill", choices=("causal", "open_or_level", "level"), default="causal"
    )
    args = parser.parse_args(argv)
    bodies = plan(intrabar_fill=args.intrabar_fill)
    if args.branches_only:
        bodies = [b for b in bodies if b["tickers"][0] in BRANCH_FUNDS]
    errors = []
    for b in bodies:
        try:
            e = _post(args.api, "/api/backtest/validate", b).get("errors") or []
        except urllib.error.URLError as exc:
            print(f"UNREACHABLE {args.api}: {exc}", file=sys.stderr)
            return 1
        if e:
            errors.append((b["name"], e))
    print(f"{len(bodies)} runs, {len(errors)} refused")
    for name, e in errors[:10]:
        print(f"  refused: {name}: {str(e[0])[:160]}")
    if args.dry_run or errors:
        if errors:
            print("Nothing queued: fix the refusals first.")
        return 1 if errors else 0
    skip = already_handled(args.api)
    queued = []
    for b in bodies:
        if b["name"] in skip:
            continue
        job = _post(args.api, "/api/backtest/runs", b)
        queued.append(job.get("id"))
    # To the front, the plan's first run first.
    for run_id in reversed([q for q in queued if q]):
        _post(args.api, f"/api/backtest/runs/{run_id}", {"op": "next"})
    print(
        f"{len(queued)} run(s) queued at the front ({len(bodies) - len(queued)} already handled)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
