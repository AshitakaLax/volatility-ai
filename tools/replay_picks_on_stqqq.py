#!/usr/bin/env python
"""
Every stored TQQQ engine pick (the cell a run ranked first, the Algorithms
tab's "Add an engine pick" list, server/history_query.picks) re-run on
STQQQ, the simulated TQQQ back to 1999 (tools/build_stqqq.py).

    python tools/replay_picks_on_stqqq.py --dry-run          # what would run
    python tools/replay_picks_on_stqqq.py --limit 2 --jobs 2 # a smoke test
    python tools/replay_picks_on_stqqq.py --jobs 40          # all of them
    python tools/replay_picks_on_stqqq.py --verify           # every replay in the warehouse?

Each pick is rebuilt from its stored request (server/history.py), with the
cell's own parameters, grid step and target, its fill model, no-loss and
cash-yield settings unchanged, and only the fund and the window changed:
STQQQ's whole history (limit None). Identical configurations run once.
Each replay runs through server/backtest.run_backtest, so its
configuration is recorded in the warehouse's sim_results like every
server run (sweep `server-<replay id>-STQQQ`, the best's trade log in the
executions lake). The parent then writes one row per pick into the
warehouse table market_data.stqqq_pick_replays: the pick, its original
TQQQ metrics, its STQQQ metrics and the sweep id. --verify checks every
replay's sweep is in sim_results and re-runs any that is not.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

OUT = _REPO_ROOT / "data" / "stqqq_replays.jsonl"
TABLE = "stqqq_pick_replays"
DROP = ("batch_id", "batch_index", "batch_total", "tickers", "limit", "start", "end", "jobs")


def picks() -> list[dict]:
    from server import history, history_query

    found = history_query.picks("TQQQ", None, "", False, 5000)["picks"]
    out = []
    for p in found:
        summary = history.load_summary(p["run"]) or {}
        req = dict(summary.get("req") or {})
        cells = (((summary.get("report") or {}).get("funds") or {}).get("TQQQ") or {}).get(
            "cells"
        ) or []
        if not req or p["rank"] >= len(cells):
            continue
        cell = cells[p["rank"]]
        request = {k: v for k, v in req.items() if k not in DROP}
        request.update(
            name=f"STQQQ replay | {p['run']} | {req.get('name') or p['model']}"[:200],
            tickers=["STQQQ"],
            grid_steps=[p["grid"]],
            targets=[p["target"]],
            params={
                k: [v]
                for k, v in (cell.get("params") or {}).items()
                # an empty stored value (NaN) meant unset; bayesian_dual_scale's
                # target_return is set by the server from the grid's target
                if not (isinstance(v, float) and v != v)
                and not (p["model"] == "bayesian_dual_scale" and k == "target_return")
            },
            limit=None,
            jobs=1,
            local_only=True,
        )
        key = json.dumps(
            {
                k: request.get(k)
                for k in (
                    "model",
                    "params",
                    "grid_steps",
                    "targets",
                    "fill",
                    "no_loss",
                    "cash_yield_pct",
                )
            },
            sort_keys=True,
            default=str,
        )
        out.append(
            {
                "pick_run": p["run"],
                "pick_name": p.get("name"),
                "model": p["model"],
                "grid": p["grid"],
                "target": p["target"],
                "tqqq_window": [p.get("start"), p.get("end")],
                "tqqq_metrics": p.get("m") or {},
                "request": request,
                "config_key": hashlib.sha256(key.encode()).hexdigest()[:16],
            }
        )
    return out


def replay(request: dict, replay_id: str) -> dict:
    from server.backtest import run_backtest

    class Control:  # the run id names the warehouse sweep; nothing stops it
        run_id = replay_id

        def __getattr__(self, name):
            return None

    started = time.time()
    try:
        report = run_backtest(request, lambda *a, **k: None, control=None)
    except Exception as exc:  # recorded, not raised
        return {"replay_id": replay_id, "error": repr(exc)[:500]}
    fund = (report.get("funds") or {}).get("STQQQ") or {}
    cell = (fund.get("cells") or [{}])[0]
    return {
        "replay_id": replay_id,
        "metrics": cell.get("m") or {},
        "run_id": report.get("id"),
        "start": report.get("start"),
        "end": report.get("end"),
        "elapsed_s": round(time.time() - started, 1),
    }


def write_table(rows: list[dict]) -> int:
    import pandas as pd

    from engine.warehouse.connection import open_warehouse

    frame = pd.DataFrame(  # noqa: F841 -- read by name in the SQL below (DuckDB replacement scan)
        [
            {
                "pick_run": r["pick_run"],
                "pick_name": r["pick_name"],
                "model": r["model"],
                "grid": r["grid"],
                "target": r["target"],
                "config_key": r["config_key"],
                "replay_id": r["replay_id"],
                "params": json.dumps(r["request"]["params"], default=str),
                "tqqq_window": json.dumps(r["tqqq_window"]),
                "tqqq_metrics": json.dumps(r["tqqq_metrics"]),
                "stqqq_window": json.dumps([r.get("start"), r.get("end")]),
                "stqqq_metrics": json.dumps(r.get("metrics") or {}),
                "stqqq_cagr_pct": (r.get("metrics") or {}).get("cagr_pct"),
                "stqqq_max_drawdown_pct": (r.get("metrics") or {}).get("max_drawdown_pct"),
                "stqqq_return_over_drawdown": (r.get("metrics") or {}).get("return_over_drawdown"),
                "tqqq_cagr_pct": r["tqqq_metrics"].get("cagr_pct"),
                "tqqq_max_drawdown_pct": r["tqqq_metrics"].get("max_drawdown_pct"),
                "error": r.get("error"),
            }
            for r in rows
        ]
    )
    con = open_warehouse(_REPO_ROOT / "warehouse")
    try:
        con.execute(f"CREATE OR REPLACE TABLE market_data.{TABLE} AS SELECT * FROM frame")
        return con.execute(f"SELECT count(*) FROM market_data.{TABLE}").fetchone()[0]
    finally:
        con.close()


def recorded_names() -> set[str]:
    """Replay names whose sweep has simulation rows in the warehouse."""
    from engine.warehouse.connection import open_warehouse

    con = open_warehouse(_REPO_ROOT / "warehouse", read_only=True)
    try:
        rows = con.execute(
            "select w.base_parameters from sim.sweeps w join sim.simulations s using (sweep_id) "
            "where w.sweep_id like 'server-%-STQQQ' group by all"
        ).fetchall()
    finally:
        con.close()
    out = set()
    for (bp,) in rows:
        b = json.loads(bp) if isinstance(bp, str) else bp
        out.add((b.get("server_run") or {}).get("name"))
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--jobs", type=int, default=40)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--rerun-missing",
        action="store_true",
        help="re-run every replay whose sweep is not in the warehouse's sim_results",
    )
    args = parser.parse_args(argv)

    all_picks = picks()
    unique: dict[str, dict] = {}
    for p in all_picks:
        unique.setdefault(p["config_key"], p["request"])
    keys = list(unique)[: args.limit] if args.limit else list(unique)
    print(
        f"{len(all_picks)} TQQQ picks, {len(unique)} distinct configurations, {len(keys)} to run",
        flush=True,
    )
    if args.dry_run:
        return 0
    done = {}
    if OUT.exists():
        for line in OUT.read_text().splitlines():
            r = json.loads(line)
            if not r.get("error"):
                done[r["replay_id"]] = r
    todo = [k for k in keys if k not in done]
    if args.rerun_missing:
        have = recorded_names()
        todo = [k for k in keys if unique[k]["name"] not in have]
        print(f"{len(todo)} replays have no rows in the warehouse; re-running them", flush=True)
    with ProcessPoolExecutor(max_workers=args.jobs) as pool, OUT.open("a") as fh:
        futures = {pool.submit(replay, unique[k], k): k for k in todo}
        for i, fut in enumerate(as_completed(futures), 1):
            r = fut.result()
            fh.write(json.dumps(r, default=str) + "\n")
            fh.flush()
            if not r.get("error"):
                done[r["replay_id"]] = r
            m = r.get("metrics") or {}
            print(
                f"[{i}/{len(todo)}] {r['replay_id']}: "
                + (
                    r.get("error")
                    or f"CAGR {m.get('cagr_pct')} DD {m.get('max_drawdown_pct')} in {r['elapsed_s']}s"
                ),
                flush=True,
            )
    rows = [
        {**p, **done.get(p["config_key"], {"error": "not run"}), "replay_id": p["config_key"]}
        for p in all_picks
        if p["config_key"] in keys
    ]
    n = write_table(rows)
    print(f"market_data.{TABLE}: {n} rows", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
