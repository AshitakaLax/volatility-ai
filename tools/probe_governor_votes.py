#!/usr/bin/env python
"""
The governor-votes study (docs/research/governor-votes.md): do the two
signals the market-state study found worth a study -- D39, economic policy
uncertainty, and D45, the bond variance-risk-premium proxy -- improve the
risk governor's buy pause on the books it guards?

    python tools/probe_governor_votes.py --stage arms   --out DIR [--jobs N]
    python tools/probe_governor_votes.py --stage null   --out DIR
    python tools/probe_governor_votes.py --stage stress --out DIR
    python tools/probe_governor_votes.py --stage slip   --out DIR
    python tools/probe_governor_votes.py --report DIR

--------------------------------------------------------------------
THE BOOKS

  plain    config/daily_ultimate_tqqq.yaml (the paper trial's book)
  reserve  the Daily Ultimate reserve, tools/probe_daily_reserve.CHOSEN (the
           book the risk governor was measured on)
  rsp      the plain design scaled to RSP's volatility
           (tools/probe_market_state_signals.book)

Every run as tools/probe_daily_ultimate.py measures one: the real engine,
causal intrabar fills, dynamic slippage, no cash yield, warehouse minute
bars from 2016-01-04, scored from 2017-01-03.

--------------------------------------------------------------------
THE ARMS (fixed before any run)

Every arm is a {session: paused} map, the calm grid buying nothing on a
paused session (DailyUltimateSizing's caution_by_date). Votes are read for
the session they apply to: the governor's from its own table
(research/strategies/risk_governor.py, its core five), the new ones from
the market-state study's primary flags read at the previous close.

  A0  off
  A1  the core governor: 4 of its 5 votes (the measured incumbent)
  A2  D39 alone: EPU's 5-session EMA above its 90th percentile
  A3  D45 alone, as a pause: the bond VRP proxy above its 85th percentile
  A4  D39 or D45
  A5  A1 or D39
  A6  A1 or D45
  A7  seven votes (core five, D39, D45), pause at 4
  A8  seven votes, pause at 3
  A9  the wide set: the seven, D40 (OFR funding stress) and D11 (sector
      dispersion), plus any round-2b candidate in WIDE_EXTRA, pause at 4

THE SELECTION (fixed before any run): on the plain book, the arm among
A2-A9 with the highest 2017-2021 Calmar whose 2017-2021 CAGR is within one
point of A1's; its 2022-on result is the walk-forward test. The same rule is
reported for the reserve.

  null    A2, A3, A5, A6, A7 on plain and reserve: the NEW votes moved
          round their calendar by NULL_SHIFTS random offsets (at least a
          year), the core votes left in place
  stress  A0, A1, A2, A3 and the selected arm on plain and reserve under
          tools/stress_paths.py's scenarios and an account opened at the
          2021 top (the fund's bars stressed, the outside series history's)
  slip    the same arms on plain and reserve with slippage x4
"""

from __future__ import annotations

import argparse
import functools
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from tools import probe_daily_reserve as dr
from tools import probe_daily_ultimate as du
from tools import probe_market_state_signals as msp
from tools import probe_risk_governor as rg
from tools import stress_paths

BOOKS = {"plain": "TQQQ", "reserve": "TQQQ", "rsp": "RSP"}
ARMS = ("A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9")
NULL_ARMS = ("A2", "A3", "A5", "A6", "A7")
NULL_SHIFTS = 20
NULL_SEED = 20261206
SLIP_X = 4.0
# Round-2b candidates that passed the market-state study's bar (TQQQ
# dCalmar > 0 with a null rank of 0.85 or better on their primary form),
# filled in from that study before this one runs.
# Decided 2026-12-05 from the round-2b engine results, before any run here:
# D30 p (TQQQ dCalmar +0.059, null rank 0.90; its pause half, uncertainty
# above its 80th percentile, is the vote) and D44 p (+0.046, null rank
# 1.00; the heavy-shorting up-day flag). D29, D36, D40 c and D46 c failed.
WIDE_EXTRA: tuple[tuple[str, str], ...] = (("D30", "p"), ("D44", "p"))


# --------------------------------------------------------------- votes


@functools.cache
def votes(fund: str) -> dict:
    """{name: {session: 0/1}} for every vote, keyed by the session it applies to."""
    import numpy as np

    from research.strategies.risk_governor import CORE_SIGNALS, RiskGovernor

    days = [ts.date() for ts in msp.fund_daily(fund).index]
    table = RiskGovernor.from_directory(msp.EXTERNAL).table()
    table.index = [ts.date() if hasattr(ts, "date") else ts for ts in table.index]
    out = {}
    for name in CORE_SIGNALS:
        col = table[name]
        out[name] = {d: int(col.get(d, 0) == 1.0) for d in days}
    forms = msp.candidate_forms(fund)

    def flag(cand, form="p"):
        f = next(x for x in forms[cand] if x[0] == form)
        payload = f[3]
        if isinstance(payload, list):  # a multi form: its first lever's flag (D30: the pause)
            payload = payload[0][1]
        series = payload[0] if isinstance(payload, tuple) else payload
        values = series.to_numpy(float)
        keyed = [ts.date() for ts in series.index]
        # read at the previous close, applied to the session after it
        m = {
            keyed[i + 1]: int(np.isfinite(values[i]) and values[i] > 0.5)
            for i in range(len(keyed) - 1)
        }
        return {d: m.get(d, 0) for d in days}

    out["D39"] = flag("D39")
    out["D45"] = flag("D45")
    out["D40"] = flag("D40")
    out["D11"] = flag("D11")
    for cand, form in WIDE_EXTRA:
        out[f"{cand}{form}"] = flag(cand, form)
    return out


def arm_map(arm: str, v: dict, shifted: dict | None = None) -> dict:
    """{session: True} where `arm` pauses; `shifted` replaces the new votes."""
    from research.strategies.risk_governor import CORE_MIN_VOTES, CORE_SIGNALS

    nv = {**v, **(shifted or {})}
    days = sorted(v["D39"])

    def core(d):
        return sum(v[s][d] for s in CORE_SIGNALS)

    def paused(d) -> bool:
        if arm == "A0":
            return False
        if arm == "A1":
            return core(d) >= CORE_MIN_VOTES
        if arm == "A2":
            return bool(nv["D39"][d])
        if arm == "A3":
            return bool(nv["D45"][d])
        if arm == "A4":
            return bool(nv["D39"][d] or nv["D45"][d])
        if arm == "A5":
            return core(d) >= CORE_MIN_VOTES or bool(nv["D39"][d])
        if arm == "A6":
            return core(d) >= CORE_MIN_VOTES or bool(nv["D45"][d])
        seven = core(d) + nv["D39"][d] + nv["D45"][d]
        if arm == "A7":
            return seven >= 4
        if arm == "A8":
            return seven >= 3
        if arm == "A9":
            extra = nv["D40"][d] + nv["D11"][d] + sum(nv[f"{c}{f}"][d] for c, f in WIDE_EXTRA)
            return seven + extra >= 4
        raise ValueError(arm)

    return {d: True for d in days if paused(d)}


def shifted_votes(v: dict, offset: int, names=("D39", "D45")) -> dict:
    days = sorted(v["D39"])
    n = len(days)
    out = {}
    for name in names:
        vals = [v[name][d] for d in days]
        out[name] = {days[i]: vals[(i - offset) % n] for i in range(n)}
    return out


# --------------------------------------------------------------- configs


def config(book: str, caution: dict, slip: float = 1.0) -> dict:
    if book == "plain":
        cfg = rg.daily("plain")
    elif book == "reserve":
        cfg = rg.reserve()
    else:
        cfg = msp.book("RSP")
    if caution:
        cfg["strategy"]["strategy_params"]["caution_by_date"] = caution
    if slip != 1.0:
        costs = dict(cfg["costs"])
        costs["base_bps"] = costs["base_bps"] * slip
        costs["vol_multiplier"] = costs["vol_multiplier"] * slip
        cfg["costs"] = costs
    return cfg


def _spec(stage: str, name: str, book: str, caution: dict, **meta) -> dict:
    fund = BOOKS[book]
    cfg = config(book, caution, meta.get("slip", 1.0))
    return du._spec(
        stage, du._name(stage, book, "|", name), fund, cfg, book=book, paused=len(caution), **meta
    )


def plan_arms() -> list[dict]:
    out = []
    for book, fund in BOOKS.items():
        v = votes(fund)
        for arm in ARMS:
            out.append(_spec("arms", arm, book, arm_map(arm, v), arm=arm))
    return out


def plan_null() -> list[dict]:
    rng = random.Random(NULL_SEED)
    out = []
    for book in ("plain", "reserve"):
        v = votes(BOOKS[book])
        n = len(v["D39"])
        offsets = [rng.randrange(252, n - 252) for _ in range(NULL_SHIFTS)]
        for arm in NULL_ARMS:
            for i, off in enumerate(offsets):
                m = arm_map(arm, v, shifted_votes(v, off))
                out.append(_spec("null", f"{arm} shift{i:02d}", book, m, arm=arm, shift=off))
    return out


def selected(out_dir: Path, book: str = "plain") -> str | None:
    rows = [r for r in load(out_dir) if r["stage"] == "arms" and r["meta"]["book"] == book]
    by = {r["meta"]["arm"]: r for r in rows}
    if "A1" not in by:
        return None
    floor = by["A1"]["windows"]["2017-21"]["cagr"] - 1.0
    pool = [
        r
        for a, r in by.items()
        if a not in ("A0", "A1") and r["windows"]["2017-21"]["cagr"] >= floor
    ]
    if not pool:
        return None
    best = max(pool, key=lambda r: _calmar(r["windows"]["2017-21"]))
    return best["meta"]["arm"]


# Added AFTER the arms stage (post hoc, labelled so in the write-up): the two
# arms that did best on the plain book without being the rule's selection.
POST_HOC_ARMS = ("A5", "A9")


def _robust_arms(out_dir: Path) -> list[str]:
    pick = selected(out_dir)
    return list(
        dict.fromkeys(["A0", "A1", "A2", "A3"] + ([pick] if pick else []) + list(POST_HOC_ARMS))
    )


def plan_nullx() -> list[dict]:
    """Post hoc: A9's null, with every non-core vote moved."""
    rng = random.Random(NULL_SEED + 9)
    names = ("D39", "D45", "D40", "D11", *(f"{c}{f}" for c, f in WIDE_EXTRA))
    out = []
    for book in ("plain", "reserve"):
        v = votes(BOOKS[book])
        n = len(v["D39"])
        for i in range(NULL_SHIFTS):
            off = rng.randrange(252, n - 252)
            m = arm_map("A9", v, shifted_votes(v, off, names))
            out.append(_spec("nullx", f"A9 shift{i:02d}", book, m, arm="A9", shift=off))
    return out


def plan_stress(out_dir: Path) -> list[dict]:
    out = []
    for book in ("plain", "reserve"):
        v = votes(BOOKS[book])
        for arm in _robust_arms(out_dir):
            for scen in (*stress_paths.SCENARIOS, "top"):
                spec = _spec(
                    "stress", f"{arm} {scen}", book, arm_map(arm, v), arm=arm, scenario=scen
                )
                out.append(dr._under(spec, scen))
    return out


def plan_slip(out_dir: Path) -> list[dict]:
    out = []
    for book in ("plain", "reserve"):
        v = votes(BOOKS[book])
        for arm in _robust_arms(out_dir):
            out.append(
                _spec("slip", f"{arm} x{SLIP_X:g}", book, arm_map(arm, v), arm=arm, slip=SLIP_X)
            )
    return out


# --------------------------------------------------------------- running


def run(spec: dict) -> dict:
    try:
        row = du.run_one(spec)
    except Exception as exc:  # recorded, not raised
        return {k: spec.get(k) for k in ("stage", "name", "fund", "meta")} | {"error": repr(exc)}
    params = row.get("params", {})
    if "caution_by_date" in params:
        row["params"] = {
            **params,
            "caution_by_date": f"<{len(params['caution_by_date'])} sessions>",
        }
    row["windows"] = {
        "2017-21": du.window_metrics(row, None, du.SPLIT),
        "2022-on": du.window_metrics(row, du.SPLIT, None),
    }
    if spec["stage"] in ("null", "nullx"):
        row.pop("equity", None)
    return row


def load(out_dir: Path) -> list[dict]:
    return [r for r in du.load_results(out_dir) if not r.get("error") and r.get("metrics")]


def execute(specs: list[dict], out_dir: Path, jobs: int) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    done = {r["name"] for r in du.load_results(out_dir) if not r.get("error")}
    todo = [s for s in specs if s["name"] not in done]
    print(f"{len(specs)} runs planned, {len(todo)} to run, {jobs} jobs", flush=True)
    with ProcessPoolExecutor(max_workers=jobs) as pool, (out_dir / "results.jsonl").open("a") as fh:
        futures = [pool.submit(run, s) for s in todo]
        for i, fut in enumerate(as_completed(futures), 1):
            row = fut.result()
            fh.write(json.dumps(row, default=str) + "\n")
            fh.flush()
            m = row.get("metrics") or {}
            print(
                f"[{i}/{len(todo)}] {row['name']}: "
                + (row.get("error") or f"CAGR {m.get('cagr', 0):.2f} DD {m.get('max_dd', 0):.2f}"),
                flush=True,
            )


# --------------------------------------------------------------- report


def _calmar(m: dict) -> float:
    return m["cagr"] / m["max_dd"] if m.get("max_dd") else float("nan")


def summarize(out_dir: Path) -> dict:
    rows = load(out_dir)
    arms = {(r["meta"]["book"], r["meta"]["arm"]): r for r in rows if r["stage"] == "arms"}
    nulls: dict[tuple, list[float]] = {}
    for r in rows:
        if r["stage"] in ("null", "nullx"):
            nulls.setdefault((r["meta"]["book"], r["meta"]["arm"]), []).append(
                _calmar(r["metrics"])
            )
    out = {
        "arms": [],
        "stress": [],
        "slip": [],
        "selected": {b: selected(out_dir, b) for b in ("plain", "reserve", "rsp")},
    }
    for (book, arm), r in sorted(arms.items()):
        m, w = r["metrics"], r["windows"]
        f = {
            "book": book,
            "arm": arm,
            "paused": r["meta"]["paused"],
            "cagr": m["cagr"],
            "max_dd": m["max_dd"],
            "calmar": _calmar(m),
            "y2022": m["years"].get("2022"),
            "cagr_17_21": w["2017-21"]["cagr"],
            "calmar_17_21": _calmar(w["2017-21"]),
            "cagr_22_on": w["2022-on"]["cagr"],
            "dd_22_on": w["2022-on"]["max_dd"],
            "calmar_22_on": _calmar(w["2022-on"]),
            "exposure": (r.get("exposure") or {}).get("avg_exposure"),
        }
        null = nulls.get((book, arm))
        if null:
            f["null_n"] = len(null)
            f["null_rank"] = sum(1 for x in null if x < f["calmar"]) / len(null)
            f["null_median"] = sorted(null)[len(null) // 2]
        out["arms"].append(f)
    for stage in ("stress", "slip"):
        for r in rows:
            if r["stage"] == stage:
                m = r["metrics"]
                out[stage].append(
                    {
                        "book": r["meta"]["book"],
                        "arm": r["meta"]["arm"],
                        "scenario": r["meta"].get("scenario"),
                        "cagr": m["cagr"],
                        "max_dd": m["max_dd"],
                        "calmar": _calmar(m),
                        "worst_month": m.get("worst_month"),
                    }
                )
    return out


def report(out_dir: Path) -> str:
    s = summarize(out_dir)
    (out_dir / "summary.json").write_text(json.dumps(s, indent=1, default=float))
    lines = [
        f"selected: {s['selected']}",
        "",
        "| book | arm | paused | CAGR | MaxDD | Calmar | 2022 | 17-21 CAGR | 22-on CAGR | 22-on DD | null rank |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for f in s["arms"]:
        lines.append(
            f"| {f['book']} | {f['arm']} | {f['paused']} | {f['cagr']:.2f} | {f['max_dd']:.2f} | {f['calmar']:.3f} | "
            f"{f['y2022']} | {f['cagr_17_21']:.2f} | {f['cagr_22_on']:.2f} | {f['dd_22_on']:.2f} | {f.get('null_rank', '')} |"
        )
    for stage in ("stress", "slip"):
        if s[stage]:
            lines += [
                "",
                f"| {stage} book | arm | scenario | CAGR | MaxDD | Calmar |",
                "|---|---|---|---|---|---|",
            ]
            for f in sorted(s[stage], key=lambda f: (f["book"], f.get("scenario") or "", f["arm"])):
                lines.append(
                    f"| {f['book']} | {f['arm']} | {f.get('scenario') or 'x4'} | {f['cagr']:.2f} | {f['max_dd']:.2f} | {f['calmar']:.3f} |"
                )
    text = "\n".join(lines) + "\n"
    (out_dir / "report.md").write_text(text)
    return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--stage", choices=("arms", "null", "nullx", "stress", "slip"))
    parser.add_argument("--out", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--jobs", type=int, default=16)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if args.report:
        print(report(args.report))
        return 0
    if not (args.stage and args.out):
        parser.error("--stage and --out are required (or --report DIR)")
    plans = {
        "arms": plan_arms,
        "null": plan_null,
        "nullx": plan_nullx,
        "stress": lambda: plan_stress(args.out),
        "slip": lambda: plan_slip(args.out),
    }
    specs = plans[args.stage]()
    if args.dry_run:
        for s in specs:
            print(s["name"], s["meta"].get("paused"))
        print(len(specs), "runs")
        return 0
    execute(specs, args.out, args.jobs)
    print(report(args.out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
