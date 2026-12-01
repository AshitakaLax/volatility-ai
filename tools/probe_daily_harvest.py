#!/usr/bin/env python
"""
The Daily Harvest sweep (docs/research/daily-harvest.md): four TQQQ books in
whole shares that take profit day by day, each allowed a drawdown -- 40, 50,
60 and 70% -- and each reading the session's forecast for how much it buys
and sells. research/strategies/daily_harvest_dd_sizing.py is the strategy;
config/live_profiles/daily-harvest-{40,50,60,70}-dd-forecast.yaml the four.

    python tools/probe_daily_harvest.py --stage frontier --out DIR --proxy PROXY [--jobs N]
    python tools/probe_daily_harvest.py --stage core     --out DIR --proxy PROXY --chronos CHRONOS
    python tools/probe_daily_harvest.py --stage budget   --out DIR --proxy PROXY --chronos CHRONOS
    python tools/probe_daily_harvest.py --stage fresh    --out DIR --proxy PROXY --chronos CHRONOS
    python tools/probe_daily_harvest.py --stage forecast --out DIR --proxy PROXY --chronos CHRONOS
    python tools/probe_daily_harvest.py --stage refine   --out DIR --proxy PROXY --chronos CHRONOS \
        --budget 60
    python tools/probe_daily_harvest.py --stage robust   --out DIR --proxy PROXY --chronos CHRONOS
    python tools/probe_daily_harvest.py --report DIR

PROXY is tools/build_proxy_reports.py's archive for TQQQ; CHRONOS a directory
of Chronos-2 reports for past sessions, one JSON each under reports/ (the
morning forecast service's generator run for each session at 08:00 ET from
data before it: docs/research/daily-harvest.md, "The forecaster's record").
Every run is measured as tools/probe_daily_ultimate.py measures (its
run_one): intrabar fills booked causally, dynamic slippage, no cash yield,
$250,000, bars from 2016-01-04, scored from 2017-01-03. A run already in
DIR/results.jsonl is skipped.

--------------------------------------------------------------------
THE CHOICE (each budget B in 40, 50, 60, 70)

The drawdown binds -- the ask's first target. The highest geometric daily
return among runs whose max drawdown is at most B% on the history, in each
fresh account (the fresh stage: $250,000 started at the worst moments, on the
real path, the bears deeper than 2022 and the calm-session crash) and on the
full-history stress paths where they were run; preferring, where any inside B
does, the runs whose invested sessions bank a profit at least half the time
(Forecast Harvest's rule). Runs within NOISE (0.002% a session) of the best
are a tie, broken by the most sessions banked (to the whole point), then the
least worst-case drawdown. With none inside B, the one that comes closest.
The frontier and core stages read the causal proxy reports (they explore; the
budget stage re-runs the bases it needs); the budget and fresh stages read
Chronos-2's (what a deployment reads), stressed paths no report; the forecast
stage may change the report's source, and its runs inherit their pick's
stress and fresh results (the robust stage re-measures a forecast pick).

--------------------------------------------------------------------
THE STAGES

  frontier  the structure, the proxy's reports: lot (0.8%, 1.6%, 3.2% of
            capital) x lots compounded or fixed x the regime exit (all,
            profitable, none) x the turbulent book (reversal lots 10% x 2,
            20% x 4, or a turbulent grid at half size and three times the
            step beside the 10% x 2 reversal lots). 54 runs, plus Forecast
            Harvest itself.
  core      a calm core beside Forecast Harvest's pinned book: 0.25-1.0 of
            equity plain, and 0.4-0.85 volatility-managed on the proxy's or
            Chronos-2's sigma (target 3% or 4% a day, only ever shrinking the
            core), with and without the trim; at 0.55 a short and a long core
            target, a core bought at minute 30, quarter-book core lots, and a
            managed core allowed to grow to 1.5x. 43 runs.
  budget    the turbulent book's capitulation bet (reversal lots 10% x 2,
            20% x 4, 30% x 3), each with no floor and with the Grossman-Zhou
            floor at each budget -- dd_budget B at 2.5x the cushion, at a
            multiple set by the forecast's 5% tail (0.15 / |p05|, 1-6x), and,
            beside the smallest and largest bet, at 1/0.6 = 1.67x (the
            multiple that survives a 60% day) -- on the history, the three
            bears deeper than 2022.
  fresh     $250,000 started at the worst moments (FRESH): the 2022 bear's
            peak as it was, deeper and as a grind, the 2020 crash's peak made
            fast, and the calm crash's eve and three months before it, for
            each of FRESH_DESIGNS. A full-history run's fixed-dollar lots are
            a sliver of the grown account by the time the bears come; a fresh
            account's are not.
  forecast  each budget's choice with no report and with the proxy's (beside
            its own, Chronos-2's), and on Chronos-2 each forecast lever: the
            day level at 1 and 2.5 x p75 (+ tilt), volatility targeting,
            banking winners ahead of a wide day, and a report leaning down
            banking more of each lot (the floor's multiple from the forecast's
            tail was the budget stage's).
  refine    one budget's crash-proof book (--budget), one change at a time
            (REFINE): the floor's multiple at 1.62 and 1.64, the day part at
            half and 60% of a lot, calm lots of 1.2% and 1.6%, the 20% x 4
            bet, and the two forecast levers -- then REFINE_COMBOS, what
            might bank more under the floor, and REFINE_NEIGHBOURS, the
            choice's neighbours (never candidates: the report says whether
            one beats the choice by more than NOISE). Each in its own fresh
            accounts; the report's last choice reads only designs measured
            there.
  robust   each budget's choice against synthetic reports of chosen
            accuracy (rho -0.3, 0, 0.3, 0.6), under paper-ultimate's own
            drawdown throttle (as that deployment would trade it), started at
            the four real closes 43% below the high, and -- a choice the
            forecast stage changed -- its fresh accounts and the bears
            deeper than 2022 again (tools/stress_paths.py).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import date
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from tools import probe_daily_ultimate as pdu
from tools import probe_forecast_harvest as pfh

TZ = "America/New_York"
FUND = "TQQQ"
CAPITAL = 250_000.0
STRATEGY = "daily_harvest_dd"
BUDGETS = (40, 50, 60, 70)
DAILY_SHARE = 50.0
NOISE = 0.002  # % a session: closer than this, two runs are a tie (THE CHOICE)
SPLIT = "2022-01-01"
# The last session every run is scored to. The warehouse gains a session each
# day; without this, a stage run later reads more of them than the earlier
# stages it is compared with.
END = "2026-11-27"
LOTS = (0.008, 0.016, 0.032)
EXITS = ("all", "profitable", "none")
TURBULENT = {
    "rev10x2": {"reversal_lot_pct": 0.1, "reversal_max_lots": 2},
    "rev20x4": {"reversal_lot_pct": 0.2, "reversal_max_lots": 4},
    "grid": {
        "reversal_lot_pct": 0.1,
        "reversal_max_lots": 2,
        "turbulent_grid_scale": 0.5,
        "turbulent_step_scale": 3.0,
    },
}
MULTIPLIERS = (1.5, 2.5, 4.0)
# The calm core (the core stage): its weight, plain at every one and
# volatility-managed (core_vol_target) at the middle four, the forecast's
# sigma from the proxy's reports or Chronos-2's, with and without the trim.
# A managed core only shrinks from its weight (core_vol_max 1): one allowed to
# grow takes the grid's cash on calm days and the daily profits with it (a
# smoke run at 0.55 x up to 2 banked a profit on 12% of invested sessions).
# The budget stage: the turbulent book's capitulation bet, each with no floor
# and with the Grossman-Zhou floor at each budget (a fixed multiple of the
# cushion, or one set by the forecast's 5% tail), on the history and on the
# three bears deeper than 2022.
REVERSALS = {
    "rev10x2": {"reversal_lot_pct": 0.1, "reversal_max_lots": 2},
    "rev20x4": {"reversal_lot_pct": 0.2, "reversal_max_lots": 4},
    "rev30x3": {"reversal_lot_pct": 0.3, "reversal_max_lots": 3},
}
FLOORS = {
    "m2.5": {"dd_multiplier": 2.5},
    "tail": {"dd_tail_k": 0.15, "dd_multiplier_min": 1.0, "dd_multiplier_max": 6.0},
    # Black & Perold's multiple for a gap: the cushion survives a fall of
    # 1/m, so 1/0.6 survives the calm-session crash (60% in a day). Measured
    # beside the smallest and the largest capitulation bet.
    "m1.67": {"dd_multiplier": round(1 / 0.6, 4)},
    # ... and between: survives a 50% day.
    "m2.0": {"dd_multiplier": 2.0},
    "m1.6": {"dd_multiplier": 1.6},
}
FLOOR_REVERSALS = {"m1.67": ("rev10x2", "rev30x3"), "m2.0": ("rev30x3",), "m1.6": ()}
# tools/stress_paths.py's three bears deeper than 2022, on the full history.
# Its calm-session crash (a 1987 on a 3x fund, 60% in a day while the regime
# reads calm) is run on the fresh accounts only, where it binds: on the full
# history the grown account's fixed-dollar lots are a sliver of it.
STRESSES = ("deeper", "grind", "fast")
# The buy floor (buy_floor_k: no grid buy past k x the session's forecast 5%
# quantile), on the smallest capitulation bet, alone and under a floor: run
# on the history and the fresh accounts (whose bears and crash are harsher
# than the full-history paths, so those are not re-run for these).
GUARDS = {"guard2": {"buy_floor_k": 2.0}, "guard1": {"buy_floor_k": 1.0}}
GUARDED = (
    ("guard2", None, None),
    ("guard1", None, None),
    ("guard2", 60, "m1.67"),
    ("guard2", 50, "m1.67"),
    ("guard2", 50, "m2.0"),
    ("guard2", 40, "m1.67"),
    ("guard2", 40, "m2.0"),
    ("guard1", 50, "m2.0"),
    ("guard1", 40, "m2.0"),
)
# The crash-proof floor with a margin (1.6: survives a 62.5% day), on the
# smallest capitulation bet at each budget: history and fresh accounts.
MARGINED = tuple(("rev10x2", b, "m1.6") for b in BUDGETS)
# Fresh accounts: $250,000 started at the worst moments -- the 2022 bear's
# peak (as it was, and made deeper or a grind), the 2020 crash's peak (made
# fast), and the calm crash's eve and three months before it. A full-history
# run understates these: its fixed-dollar lots are 0.8% of the START, a
# sliver of an account grown twentyfold by 2024; a fresh account's lots are
# 0.8% of what it has.
FRESH = {
    "top": ("2021-11-19", None),
    "top-deeper": ("2021-11-19", "deeper"),
    "top-grind": ("2021-11-19", "grind"),
    "top-fast": ("2020-02-19", "fast"),
    "crash-eve": ("2024-12-17", "crash"),
    "crash-q": ("2024-09-03", "crash"),
}
FRESH_DESIGNS = (
    *(
        pdu._name("budget", "rev10x2", g, f"b{b}" if b else "nofloor", m or "")
        for g, b, m in GUARDED
    ),
    *(pdu._name("budget", rev, f"b{b}", tag) for rev, b, tag in MARGINED),
    "budget rev10x2 b70 m1.67",
    "budget rev10x2 b60 m1.67",
    "budget rev10x2 b50 m1.67",
    "budget rev10x2 b40 m1.67",
    "budget rev10x2 nofloor",
    "budget rev30x3 nofloor",
    "budget rev30x3 b40 m1.67",
    "budget rev30x3 b50 m1.67",
    "budget rev30x3 b60 m1.67",
    "budget rev30x3 b40 m2.0",
    "budget rev30x3 b50 m2.0",
    "budget rev30x3 b40 m2.5",
    "budget rev30x3 b50 m2.5",
    "budget rev30x3 b40 tail",
    "budget rev30x3 b50 tail",
)
HISTORY_SOURCE = "chronos"  # the reports a deployment reads
CORES = (0.25, 0.4, 0.55, 0.7, 0.85, 1.0)
# paper-ultimate's risk section (config/ultimate_paper.yaml), which a profile
# switched in from the Live page keeps.
DEPLOYED_RISK = {
    "max_concurrent_lots": 6000,
    "max_total_exposure": None,
    "dd_exposure_start": 0.05,
    "dd_exposure_full": 0.2,
    "dd_exposure_floor_pct": 0.1,
}
MANAGED_CORES = (0.4, 0.55, 0.7, 0.85)
CORE_VOL_TARGETS = (0.03, 0.04)
CORE_EXTRAS = {
    "target0.08": {"core_target": 0.08},
    "target1.0": {"core_target": 1.0},
    "minute30": {"core_minute": 30},
    "lot0.25": {"core_lot": 0.25},
    "vt0.03 chronos grow1.5": {"core_vol_target": 0.03, "core_vol_max": 1.5},
}
LEVERS = {
    "base": {},
    "k1": {"day_k": 1.0},
    "k2.5tilt": {
        "day_k": 2.5,
        "day_target_min": 0.003,
        "day_target_max": 0.08,
        "forecast_tilt": 0.5,
    },
    "voltarget": {"forecast_vol_target": 0.04, "forecast_vol_min": 0.5, "forecast_vol_max": 2.0},
    "bank": {"bank_sigma_ratio": 1.5, "bank_minute": 30, "bank_min_gain": 0.01},
    "dftilt": {"day_fraction_tilt": 0.5},
}
SOURCES = ("none", "proxy", "chronos")
RHOS = (-0.3, 0.0, 0.3, 0.6)
SEEDS = 1
# The refine stage (one budget, --budget): around its crash-proof book
# (MARGINED: 10% x 2 reversal lots, the floor at 1.6x the cushion), one change
# at a time -- the floor's multiple toward 1/0.6, the day part's share of a
# lot (Forecast Harvest's sweep found half earns more and banks less), the
# calm lot, the larger capitulation bet, and the two forecast levers the
# forecast stage found on the history -- then REFINE_COMBOS, joining what
# the first round found. Each on the history and in every fresh account
# (a lever changes what is held when the crash comes).
REFINE = {
    "m1.62": {"dd_multiplier": 1.62},
    "m1.64": {"dd_multiplier": 1.64},
    "frac0.5": {"day_fraction": 0.5},
    "frac0.6": {"day_fraction": 0.6},
    "lot0.012": {"per_lot_pct": 0.012},
    "lot0.016": {"per_lot_pct": 0.016},
    "rev20x4": REVERSALS["rev20x4"],
    "dftilt": LEVERS["dftilt"],
    "voltarget": LEVERS["voltarget"],
}
# The first round at 60%: the day part's share trades daily banking for
# return (half a lot +0.0055% a session, banking 48% -> 35%), and the floor's
# multiple buys a little of both (1.64: +0.002%, 49%; worst fresh account
# 59.7%, against 59.2% at 1.6). Lots, the forecast levers and 20% x 4 add
# nothing inside 60%. So the second: what banks more under the floor (a
# larger day part, smaller lots, a day part sold from +0.1%), alone and at
# 1.64, and 1.64 with the 60% day part.
REFINE_COMBOS: dict[str, dict] = {
    "frac0.85": {"day_fraction": 0.85},
    "frac0.9": {"day_fraction": 0.9},
    "lot0.006": {"per_lot_pct": 0.006},
    "min0.001": {"day_target_min": 0.001, "harvest_min_gain": 0.001},
    "m1.64 frac0.85": {"dd_multiplier": 1.64, "day_fraction": 0.85},
    "m1.64 frac0.6": {"dd_multiplier": 1.64, "day_fraction": 0.6},
    "m1.64 lot0.006": {"dd_multiplier": 1.64, "per_lot_pct": 0.006},
    "m1.64 min0.001": {"dd_multiplier": 1.64, "day_target_min": 0.001, "harvest_min_gain": 0.001},
}
# The third round: the second's choice (1.64 with day parts sold from +0.1%,
# the one design inside 60% banking half its invested sessions near the best
# return) sits at both thresholds -- so its neighbours: a smaller multiple,
# the day part's floor either side, a 70% day part, and the closing sale from
# minute 360. A neighbour is not a candidate (THE CHOICE never reads one): it
# shows whether the choice is a knife-edge, and would replace it only by
# beating it by more than NOISE inside the budget at the same banking
# preference -- the report's neighbours table says whether one does.
REFINE_NEIGHBOURS: dict[str, dict] = {
    "m1.62 min0.001": {"dd_multiplier": 1.62, "day_target_min": 0.001, "harvest_min_gain": 0.001},
    "m1.64 min0.0005": {
        "dd_multiplier": 1.64,
        "day_target_min": 0.0005,
        "harvest_min_gain": 0.0005,
    },
    "m1.64 min0.0015": {
        "dd_multiplier": 1.64,
        "day_target_min": 0.0015,
        "harvest_min_gain": 0.0015,
    },
    "m1.64 min0.001 frac0.7": {
        "dd_multiplier": 1.64,
        "day_target_min": 0.001,
        "harvest_min_gain": 0.001,
        "day_fraction": 0.7,
    },
    "m1.64 min0.001 close360": {
        "dd_multiplier": 1.64,
        "day_target_min": 0.001,
        "harvest_min_gain": 0.001,
        "day_close_minute": 360,
    },
    "min0.001 frac0.7": {"day_target_min": 0.001, "harvest_min_gain": 0.001, "day_fraction": 0.7},
}


# --------------------------------------------------------------- specs


def base() -> tuple[dict, float, float]:
    """Forecast Harvest's pinned configuration (config/forecast_harvest_tqqq.yaml)."""
    return pfh.pinned()


def spec(
    stage: str,
    name: str,
    params: dict,
    step: float,
    target: float,
    strategy_id: str = STRATEGY,
    **meta,
) -> dict:
    out = pdu._spec(stage, name, FUND, pfh.config(strategy_id, params, step, target), **meta)
    for key in ("start", "end", "stress"):
        if key in meta:
            out[key] = meta[key]
    out.setdefault("end", END)
    return out


def plan_frontier() -> list[dict]:
    params, step, target = base()
    specs = [
        spec(
            "frontier",
            "forecast_harvest",
            params,
            step,
            target,
            strategy_id="forecast_harvest",
            source="proxy",
            design="forecast_harvest",
        )
    ]
    for lot in LOTS:
        for compound in (False, True):
            for exit_ in EXITS:
                for turb, extra in TURBULENT.items():
                    p = {
                        **params,
                        "per_lot_pct": lot,
                        "compound_lots": compound,
                        "regime_exit": exit_,
                        **extra,
                    }
                    name = pdu._name(
                        "frontier", f"lot{lot}", "comp" if compound else "fixed", exit_, turb
                    )
                    specs.append(
                        spec("frontier", name, p, step, target, source="proxy", design=name)
                    )
    return specs


def plan_core() -> list[dict]:
    """The calm core beside Forecast Harvest's pinned book (module docstring)."""
    params, step, target = base()
    specs = []

    def add(name, extra, source):
        p = {**params, **extra}
        specs.append(spec("core", name, p, step, target, source=source, design=name))

    for core in CORES:
        add(pdu._name("core", f"c{core}", "plain"), {"calm_core": core}, "proxy")
    for core in MANAGED_CORES:
        for vt in CORE_VOL_TARGETS:
            for source in ("proxy", "chronos"):
                for trim in (False, True):
                    extra = {
                        "calm_core": core,
                        "core_vol_target": vt,
                        "core_trim": trim,
                        "core_vol_max": 1.0,
                    }
                    name = pdu._name("core", f"c{core}", f"vt{vt}", source, "trim" if trim else "")
                    add(name, extra, source)
    for tag, extra in CORE_EXTRAS.items():
        source = "chronos" if "chronos" in tag else "proxy"
        add(pdu._name("core", "c0.55", tag), {"calm_core": 0.55, **extra}, source)
    return specs


def _rows(out_dir: Path, stage: str | None = None) -> list[dict]:
    rows = [r for r in pdu.load_results(out_dir) if r.get("metrics") and r.get("daily")]
    return [r for r in rows if stage is None or r["stage"] == stage]


def fits(row: dict, budget: float) -> bool:
    """Inside the budget on the real history, banking most invested sessions."""
    return (
        row["metrics"]["max_dd"] <= budget
        and row["daily"]["pct_invested_sessions_profit"] >= DAILY_SHARE
    )


def _design(row: dict) -> str:
    return (row.get("meta") or {}).get("design") or row["name"]


def stress_dd(rows: list[dict]) -> dict[str, float]:
    """{design: its worst max drawdown over the three stress paths}, from the
    budget stage (a design missing a path is not counted as having passed)."""
    seen: dict[str, dict[str, float]] = {}
    for r in rows:
        if r.get("stress") and r.get("metrics"):
            seen.setdefault(_design(r), {})[r["stress"]] = r["metrics"]["max_dd"]
    return {d: max(v.values()) for d, v in seen.items() if set(v) >= set(STRESSES)}


def fresh_dd(rows: list[dict]) -> dict[str, float]:
    """{design: its worst drawdown from the start over the fresh accounts}
    (a design missing one is not counted as having passed)."""
    seen: dict[str, dict[str, float]] = {}
    for r in rows:
        tag = (r.get("meta") or {}).get("fresh")
        if tag and r.get("entry_metrics"):
            seen.setdefault(_design(r), {})[tag] = r["entry_metrics"]["max_dd"]
    return {d: max(v.values()) for d, v in seen.items() if set(v) >= set(FRESH)}


def choose(
    rows: list[dict], budget: float, stressed: dict[str, float], fresh: dict[str, float]
) -> dict | None:
    """THE CHOICE at one budget (module docstring): inside it on the history,
    on every stress path and in every fresh account, banking most invested
    sessions, the most return. With none inside it, the one that comes
    closest."""
    fit = [r for r in rows if r["metrics"]["max_dd"] <= budget and _design(r) in fresh]

    def worst(r):
        return max(stressed.get(_design(r), 0.0), fresh[_design(r)])

    inside = [r for r in fit if worst(r) <= budget]
    if inside:
        # The drawdown is the ask's first target and binds; banking daily is
        # preferred where a design inside the budget still does it. Runs
        # within NOISE of the best return are a tie (the best of hundreds of
        # backtests is flattered -- Bailey & Lopez de Prado), broken by the
        # most sessions banked, then the least worst-case drawdown.
        pool = [r for r in inside if fits(r, budget)] or inside
        best = max(r["metrics"]["geo_daily"] for r in pool)
        near = [r for r in pool if r["metrics"]["geo_daily"] >= best - NOISE]
        return max(
            near,
            key=lambda r: (round(r["daily"]["pct_invested_sessions_profit"]), -worst(r)),
        )
    return min(fit, key=worst, default=None)


def plan_budget(out_dir: Path) -> list[dict]:
    """THE BUDGETS (module docstring): each turbulent book with no floor and
    with each floor at each budget, on the real history (Chronos-2's reports,
    what a deployment reads) and on the three bears deeper than 2022 (with no
    report: the stressed bars are not the days any report was made for)."""
    params, step, target = base()
    specs = []

    def add(design: str, p: dict, budget: int | None = None, stress: bool = True) -> None:
        specs.append(
            spec(
                "budget",
                design,
                p,
                step,
                target,
                source=HISTORY_SOURCE,
                design=design,
                budget=budget,
            )
        )
        for scenario in STRESSES if stress else ():
            specs.append(
                spec(
                    "budget",
                    pdu._name(design, scenario),
                    p,
                    step,
                    target,
                    source="none",
                    design=design,
                    budget=budget,
                    stress=scenario,
                )
            )

    for rev, extra in REVERSALS.items():
        p0 = {**params, **extra}
        add(pdu._name("budget", rev, "nofloor"), p0)
        for budget in BUDGETS:
            for tag, floor in FLOORS.items():
                if rev not in FLOOR_REVERSALS.get(tag, (rev,)):
                    continue
                p = {**p0, "dd_budget": budget / 100.0, **floor}
                add(pdu._name("budget", rev, f"b{budget}", tag), p, budget)
    for rev, budget, tag in MARGINED:
        p = {**params, **REVERSALS[rev], "dd_budget": budget / 100.0, **FLOORS[tag]}
        add(pdu._name("budget", rev, f"b{budget}", tag), p, budget, stress=False)
    p0 = {**params, **REVERSALS["rev10x2"]}
    for guard, budget, tag in GUARDED:
        p = {**p0, **GUARDS[guard]}
        if budget is not None:
            p.update({"dd_budget": budget / 100.0, **FLOORS[tag]})
        name = pdu._name(
            "budget", "rev10x2", guard, f"b{budget}" if budget else "nofloor", tag or ""
        )
        add(name, p, budget, stress=False)
    return specs


def _source(row: dict) -> str:
    return (row.get("meta") or {}).get("source", "proxy")


def neighbour_designs() -> set[str]:
    """The refine stage's neighbours at every budget (REFINE_NEIGHBOURS)."""
    return {pdu._name("refine", f"b{b}", tag) for b in BUDGETS for tag in REFINE_NEIGHBOURS}


def _history(rows: list[dict], stages) -> list[dict]:
    """The history runs of these stages: no stress path, no fresh account."""
    return [
        r
        for r in rows
        if r["stage"] in stages and not r.get("stress") and not (r.get("meta") or {}).get("fresh")
    ]


def chosen(out_dir: Path, stages=("budget",)) -> dict[int, dict]:
    rows = _rows(out_dir)
    stressed = stress_dd([r for r in rows if r["stage"] == "budget"])
    fresh = fresh_dd([r for r in rows if r["stage"] in ("fresh", "refine")])
    near = neighbour_designs()
    pool = [r for r in _history(rows, stages) if _design(r) not in near]
    return {b: c for b in BUDGETS if (c := choose(pool, b, stressed, fresh)) is not None}


def neighbours(out_dir: Path, budget: int, choice: dict) -> list[tuple[dict, float, bool]]:
    """Each measured neighbour of a budget's choice: (its row, its worst
    drawdown over history and fresh accounts, whether it beats the choice --
    inside the budget, banking at least as preferred, more than NOISE
    ahead)."""
    rows = _rows(out_dir)
    fresh = fresh_dd([r for r in rows if r["stage"] == "refine"])
    mine = {pdu._name("refine", f"b{budget}", tag) for tag in REFINE_NEIGHBOURS}
    preferred = fits(choice, budget)
    out = []
    for r in _history(rows, ("refine",)):
        if _design(r) not in mine or _design(r) not in fresh:
            continue
        worst = max(r["metrics"]["max_dd"], fresh[_design(r)])
        beats = (
            worst <= budget
            and (fits(r, budget) or not preferred)
            and r["metrics"]["geo_daily"] > choice["metrics"]["geo_daily"] + NOISE
        )
        out.append((r, worst, beats))
    return sorted(out, key=lambda x: -x[0]["metrics"]["geo_daily"])


def plan_fresh(out_dir: Path) -> list[dict]:
    """FRESH ACCOUNTS (FRESH, above) for each of FRESH_DESIGNS."""
    rows = {r["name"]: r for r in _rows(out_dir, "budget") if not r.get("stress")}
    specs = []
    for design in FRESH_DESIGNS:
        row = rows.get(design)
        if row is None:
            continue
        for tag, (day, scenario) in FRESH.items():
            meta = {
                "source": HISTORY_SOURCE if scenario is None else "none",
                "design": design,
                "budget": (row.get("meta") or {}).get("budget"),
                "test": "fresh",
                "fresh": tag,
                "entry": day,
            }
            if scenario:
                meta["stress"] = scenario
            name = pdu._name("fresh", design.removeprefix("budget "), tag)
            p = {**row["params"], "trade_from": day}
            specs.append(spec("fresh", name, p, row["step"], row["target"], **meta))
    return specs


def plan_refine(out_dir: Path, budget: int) -> list[dict]:
    """THE REFINE STAGE (REFINE, above) at one budget: each change to its
    crash-proof book -- and each neighbour of the choice -- on the history
    and in every fresh account."""
    rows = {r["name"]: r for r in _rows(out_dir, "budget") if not r.get("stress")}
    root = rows.get(pdu._name("budget", "rev10x2", f"b{budget}", "m1.6"))
    if root is None:
        raise SystemExit(f"run the budget stage first: no crash-proof book at {budget}%")
    specs = []
    for tag, extra in {**REFINE, **REFINE_COMBOS, **REFINE_NEIGHBOURS}.items():
        design = pdu._name("refine", f"b{budget}", tag)
        p = {**root["params"], **extra}
        specs.append(
            spec(
                "refine",
                design,
                p,
                root["step"],
                root["target"],
                source=HISTORY_SOURCE,
                design=design,
                budget=budget,
            )
        )
        for fresh_tag, (day, scenario) in FRESH.items():
            meta = {
                "source": HISTORY_SOURCE if scenario is None else "none",
                "design": design,
                "budget": budget,
                "test": "fresh",
                "fresh": fresh_tag,
                "entry": day,
            }
            if scenario:
                meta["stress"] = scenario
            specs.append(
                spec(
                    "refine",
                    pdu._name(design, fresh_tag),
                    {**p, "trade_from": day},
                    root["step"],
                    root["target"],
                    **meta,
                )
            )
    return specs


def plan_forecast(out_dir: Path) -> list[dict]:
    specs, seen, same = [], set(), set()
    for budget, row in chosen(out_dir).items():
        key = json.dumps(row["params"], sort_keys=True, default=str)
        if key in same:
            continue  # a smaller budget chose this configuration: measured once
        same.add(key)
        for source in SOURCES:
            if source == "none" and row["params"].get("core_vol_target") is not None:
                continue  # a managed core's weight is the report's: it needs one
            for lever, extra in LEVERS.items():
                if lever == "tail" and (
                    row["params"].get("dd_budget") is None
                    or row["params"].get("dd_tail_k") is not None
                ):
                    continue
                if lever == "dftilt" and source != "chronos":
                    continue  # the proxy's median is always 0: nothing to tilt by
                if source != "chronos" and lever != "base":
                    continue  # a lever is measured on what a deployment reads
                if source == _source(row) and lever == "base":
                    continue  # the pick itself
                p = {**row["params"], **extra}
                if lever == "tail":
                    p["dd_multiplier_max"] = 2 * row["params"].get("dd_multiplier", 2.0)
                name = pdu._name("forecast", f"b{budget}", source, lever)
                if name in seen:
                    continue
                seen.add(name)
                specs.append(
                    spec(
                        "forecast",
                        name,
                        p,
                        row["step"],
                        row["target"],
                        source=source,
                        lever=lever,
                        budget=budget,
                        design=_design(row),
                    )
                )
    return specs


def plan_robust(out_dir: Path, budget: int | None = None) -> list[dict]:
    """THE ROBUST STAGE (module docstring) for each budget's choice -- or,
    with a budget, for its choice among the designs measured in their own
    fresh accounts (the budget and refine stages). Runs are named after the
    design they test."""
    specs = []
    if budget is None:
        picks = chosen(out_dir, ("budget", "forecast"))
    else:
        picks = {b: r for b, r in chosen(out_dir, ("budget", "refine")).items() if b == budget}
    # The four real closes 43% below the high (the stressed starts are the
    # fresh stage's).
    crossings = [(d, None) for d in pfh.CROSSINGS]
    done: set[str] = set()
    for budget, row in picks.items():
        key = json.dumps(row["params"], sort_keys=True, default=str)
        if key in done:
            continue  # the same configuration as a smaller budget's: measured once
        done.add(key)
        who = row["name"]
        source = (row.get("meta") or {}).get("source", "proxy")
        params, step, target = row["params"], row["step"], row["target"]
        for rho in RHOS:
            for seed in range(SEEDS):
                name = pdu._name("robust", who, f"rho{rho}", f"s{seed}")
                specs.append(
                    spec(
                        "robust",
                        name,
                        params,
                        step,
                        target,
                        source="rho",
                        rho=rho,
                        seed=seed,
                        budget=budget,
                        design=row["name"],
                        test="rho",
                    )
                )
        # As paper-ultimate would trade it: that deployment's own drawdown
        # throttle (config/ultimate_paper.yaml's risk section) stays when a
        # profile is switched in, and holds buys back from a 5% drawdown.
        deployed = spec(
            "robust",
            pdu._name("robust", who, "deployed"),
            params,
            step,
            target,
            source=source,
            budget=budget,
            design=row["name"],
            test="deployed",
        )
        deployed["config"]["risk"] = dict(DEPLOYED_RISK)
        specs.append(deployed)
        for tag, (day, scenario) in FRESH.items() if row["stage"] == "forecast" else ():
            # A forecast lever changes what is held: its fresh accounts again.
            meta = {
                "source": source if scenario is None else "none",
                "budget": budget,
                "design": row["name"],
                "test": "fresh",
                "entry": day,
            }
            if scenario:
                meta["stress"] = scenario
            specs.append(
                spec(
                    "robust",
                    pdu._name("robust", who, "fresh", tag),
                    {**params, "trade_from": day},
                    step,
                    target,
                    **meta,
                )
            )
        for scenario in STRESSES if row["stage"] == "forecast" else ():
            # A budget-stage pick was measured on these paths there.
            name = pdu._name("robust", who, scenario)
            specs.append(
                spec(
                    "robust",
                    name,
                    params,
                    step,
                    target,
                    source="none",
                    budget=budget,
                    design=row["name"],
                    test="stress",
                    stress=scenario,
                )
            )
        for day, scenario in crossings:
            p = {**params, "trade_from": day}
            name = pdu._name("robust", who, "entry", scenario or "real", day)
            meta = {
                "source": source,
                "budget": budget,
                "design": row["name"],
                "test": "entry",
                "entry": day,
            }
            if scenario:
                meta["stress"] = scenario
            specs.append(spec("robust", name, p, step, target, **meta))
    return specs


# --------------------------------------------------------------- the reports


_CHRONOS: dict[date, dict] = {}


def chronos_quantiles(chronos_dir: str) -> dict[date, dict]:
    """The backfilled Chronos-2 reports' tomorrow quantiles, as the proxy's."""
    if not _CHRONOS:
        for path in sorted((Path(chronos_dir) / "reports").glob("*.json")):
            doc = json.loads(path.read_text(encoding="utf-8"))
            if not doc.get("ok"):
                continue
            summary = doc["report"]["horizons"]["tomorrow"]["summary"]
            q = summary["quantiles_pct"]
            _CHRONOS[date.fromisoformat(doc["session"])] = {
                "p05": q["p05"],
                "p25": q["p25"],
                "p50": summary.get("median_pct", 0.0),
                "p75": q["p75"],
                "p95": q["p95"],
            }
    return _CHRONOS


def forecast_map(spec_: dict, proxy_dir: str | None, chronos_dir: str | None):
    source = (spec_.get("meta") or {}).get("source", "proxy")
    if source == "none":
        return None
    if source == "chronos":
        return chronos_quantiles(chronos_dir)
    proxy = pfh.proxy_quantiles(proxy_dir)
    if source == "proxy":
        return proxy
    meta = spec_["meta"]
    return pfh.synthetic(proxy, pdu._regular_closes(FUND), meta["rho"], meta["seed"])


def run_spec(spec_: dict, proxy_dir: str | None, chronos_dir: str | None) -> dict:
    forecasts = forecast_map(spec_, proxy_dir, chronos_dir)

    def prepare(kwargs, frame):
        if forecasts is not None:
            for p in kwargs["strategy_params_grid"]:
                p["forecast_by_date"] = forecasts

    def on_result(sim, row, frame, out):
        import pandas as pd

        curve = sim.equity_curve
        idx = pd.DatetimeIndex(curve.index).tz_convert(TZ).tz_localize(None)
        daily = pd.Series(curve.to_numpy(float), index=idx).groupby(idx.normalize()).last()
        out["equity_full"] = {str(k.date()): round(float(v), 2) for k, v in daily.items()}
        pfh.extra_metrics(sim, row, frame, out)
        if "entry" not in (spec_.get("meta") or {}):
            out.pop("equity_full", None)

    return pdu.run_one(spec_, prepare=prepare, on_result=on_result)


def run_stage(specs, out_dir: Path, jobs: int, proxy_dir, chronos_dir) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "results.jsonl"
    done = {r["name"] for r in pdu.load_results(out_dir)}
    todo = [s for s in specs if s["name"] not in done]
    print(
        f"{len(specs)} runs, {len(specs) - len(todo)} already done, {len(todo)} to run", flush=True
    )
    started = time.time()
    with ProcessPoolExecutor(max_workers=jobs) as pool, path.open("a", encoding="utf-8") as fh:
        futures = {pool.submit(run_spec, s, proxy_dir, chronos_dir): s for s in todo}
        for n, future in enumerate(as_completed(futures), 1):
            s = futures[future]
            try:
                row = future.result()
            except Exception as exc:  # one failed run never ends the stage
                row = {k: s[k] for k in ("stage", "name", "fund", "meta")}
                row["error"] = repr(exc)
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            m = row.get("metrics") or {}
            print(
                f"[{n}/{len(todo)} {time.time() - started:.0f}s] {s['name']}: "
                f"{m.get('geo_daily', float('nan')):.3f}%/session "
                f"DD {m.get('max_dd', float('nan')):.1f}%",
                flush=True,
            )


# --------------------------------------------------------------- report


HEAD = (
    "| run | /session | CAGR | max DD | Calmar | 2017-21 | 2022 on | invested sessions "
    "banking a profit | day parts' share of target profit |\n|---|---|---|---|---|---|---|---|---|"
)


def row_text(r: dict) -> str:
    m, d = r.get("metrics") or {}, r.get("daily") or {}
    early = pdu.window_metrics(r, None, SPLIT)
    late = pdu.window_metrics(r, SPLIT, None)
    return (
        f"| {r['name']} | {m.get('geo_daily', 0):.3f}% | {m.get('cagr', 0):.1f}% | "
        f"{m.get('max_dd', 0):.1f}% | {m.get('calmar', 0):.2f} | "
        f"{early.get('geo_daily', 0):.3f}% | {late.get('geo_daily', 0):.3f}% | "
        f"{d.get('pct_invested_sessions_profit', 0):.0f}% | {d.get('day_part_share', 0):.0f}% |"
    )


def stress_table(rows: list[dict]) -> list[str]:
    """The budget stage's designs on the three bears deeper than 2022."""
    by: dict[str, dict] = {}
    for r in rows:
        by.setdefault(_design(r), {})[r.get("stress") or "history"] = r
    if not by:
        return []
    out = [
        "\n## budget: drawdown on the history and the bears deeper than 2022\n",
        "| design | /session | history DD | banked | " + " | ".join(STRESSES) + " | worst |",
        "|---|---|---|---|" + "---|" * (len(STRESSES) + 1),
    ]
    order = sorted(
        by, key=lambda d: -((by[d].get("history") or {}).get("metrics") or {}).get("geo_daily", -9)
    )
    for d in order:
        runs = by[d]
        h = runs.get("history")
        if h is None:
            continue
        dds = [runs[x]["metrics"]["max_dd"] if x in runs else float("nan") for x in STRESSES]
        out.append(
            f"| {d} | {h['metrics']['geo_daily']:.3f}% | {h['metrics']['max_dd']:.1f}% | "
            f"{h['daily']['pct_invested_sessions_profit']:.0f}% | "
            + " | ".join(f"{x:.1f}%" for x in dds)
            + f" | {max(dds):.1f}% |"
        )
    return out


def fresh_table(rows: list[dict]) -> list[str]:
    """Each fresh account's drawdown from its start, and where it stood a year on."""
    by: dict[str, dict] = {}
    for r in rows:
        tag = (r.get("meta") or {}).get("fresh")
        if tag and r.get("entry_metrics"):
            by.setdefault(_design(r), {})[tag] = r["entry_metrics"]
    if not by:
        return []
    out = [
        "\n## fresh accounts: drawdown from the start (and x the start a year on)\n",
        "| design | " + " | ".join(FRESH) + " | worst |",
        "|---|" + "---|" * (len(FRESH) + 1),
    ]
    for d in sorted(by, key=lambda d: max(e["max_dd"] for e in by[d].values())):
        cells, dds = [], []
        for tag in FRESH:
            e = by[d].get(tag)
            if e is None:
                cells.append("—")
                continue
            dds.append(e["max_dd"])
            cells.append(f"{e['max_dd']:.1f}% ({e['y1']:.2f}x)")
        out.append(f"| {d} | " + " | ".join(cells) + f" | {max(dds):.1f}% |")
    return out


def report(out_dir: Path) -> str:
    rows = _rows(out_dir)
    lines = [f"# Daily Harvest sweep: {len(rows)} runs\n"]
    for stage in ("frontier", "core", "budget", "forecast", "refine"):
        stage_rows = sorted(
            (
                r
                for r in _rows(out_dir, stage)
                if not r.get("stress") and not (r.get("meta") or {}).get("fresh")
            ),
            key=lambda r: -r["metrics"]["geo_daily"],
        )
        if stage_rows:
            lines += [f"\n## {stage} ({len(stage_rows)} runs, best first)\n", HEAD]
            lines += [row_text(r) for r in stage_rows]
    lines += stress_table(_rows(out_dir, "budget"))
    lines += fresh_table(_rows(out_dir, "fresh") + _rows(out_dir, "refine"))
    picks = chosen(out_dir, ("budget", "forecast"))
    lines += ["\n## The choice at each budget\n", HEAD]
    lines += [row_text(r).replace("| ", f"| {b}%: ", 1) for b, r in picks.items()]
    if _rows(out_dir, "refine"):
        # Every design here measured in its own fresh accounts (a forecast
        # stage run only inherits its pick's).
        verified = chosen(out_dir, ("budget", "refine"))
        lines += ["\n## The choice at each budget, fresh accounts measured\n", HEAD]
        lines += [row_text(r).replace("| ", f"| {b}%: ", 1) for b, r in verified.items()]
        for b, choice in verified.items():
            near = neighbours(out_dir, b, choice)
            if not near:
                continue
            lines += [
                f"\n## The {b}% choice's neighbours (each would replace it only by beating it "
                f"by more than {NOISE}% a session inside {b}%)\n",
                "| neighbour | /session | vs the choice | history DD | banked | worst | beats it |",
                "|---|---|---|---|---|---|---|",
            ]
            for r, worst, beats in near:
                m = r["metrics"]
                lines.append(
                    f"| {r['name']} | {m['geo_daily']:.4f}% | "
                    f"{m['geo_daily'] - choice['metrics']['geo_daily']:+.4f}% | "
                    f"{m['max_dd']:.1f}% | {r['daily']['pct_invested_sessions_profit']:.1f}% | "
                    f"{worst:.1f}% | {'yes' if beats else 'no'} |"
                )
    robust = _rows(out_dir, "robust")
    if robust:
        lines += ["\n## robust\n", HEAD] + [
            row_text(r) for r in sorted(robust, key=lambda r: r["name"])
        ]
        entries = [r for r in robust if r.get("entry_metrics")]
        if entries:
            lines += [
                "\n| entry run | low | max DD | after 1y | after 2y | end |",
                "|---|---|---|---|---|---|",
            ]
            for r in sorted(entries, key=lambda r: r["name"]):
                e = r["entry_metrics"]
                lines.append(
                    f"| {r['name']} | {e['low']:.2f}x | {e['max_dd']:.1f}% | "
                    f"{e['y1']:.2f}x | {e['y2']:.2f}x | {e['end']:.2f}x |"
                )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument(
        "--stage",
        choices=("frontier", "core", "budget", "fresh", "forecast", "refine", "robust"),
    )
    ap.add_argument("--out", type=Path)
    ap.add_argument("--proxy")
    ap.add_argument("--chronos")
    ap.add_argument(
        "--budget",
        type=int,
        choices=BUDGETS,
        help="the refine stage's (needed), or the one budget the robust stage tests",
    )
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--report", type=Path)
    args = ap.parse_args(argv)
    if args.report:
        text = report(args.report)
        (args.report / "report.md").write_text(text, encoding="utf-8")
        print(text)
        return 0
    if not args.stage or not args.out or not args.proxy:
        ap.error("--stage, --out and --proxy, or --report")
    if args.stage != "frontier" and not args.chronos:
        ap.error("--chronos is needed from the core stage on")
    if args.stage == "refine" and args.budget is None:
        ap.error("the refine stage refines one budget: --budget")
    plans = {
        "frontier": lambda: plan_frontier(),
        "core": lambda: plan_core(),
        "budget": lambda: plan_budget(args.out),
        "fresh": lambda: plan_fresh(args.out),
        "forecast": lambda: plan_forecast(args.out),
        "refine": lambda: plan_refine(args.out, args.budget),
        "robust": lambda: plan_robust(args.out, args.budget),
    }
    run_stage(plans[args.stage](), args.out, args.jobs, args.proxy, args.chronos)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
