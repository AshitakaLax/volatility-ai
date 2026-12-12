#!/usr/bin/env python
"""
FTQQQ_<BRANCH>_2027: TQQQ's real history to 2026-12-11, then one SYNTHETIC
path through 2027-04-30 for each branch of the Dec 12, 2026 forecast
("Tech correction odds through April 2027", with the four paths its
companion "Trading profiles for Dec 2026 to Apr 2027" maps it to). Four
funds in the warehouse, flagged simulated, so a strategy can be backtested
on each branch from the backtest page and read in the browser.

    python tools/build_forecast_paths.py                 # build, report, write data/FTQQQ_*.csv
    python tools/build_forecast_paths.py --ingest        # ... and ingest the four funds
    python tools/build_forecast_paths.py --report        # the paths' statistics only

They are NOT forecasts of prices: each is one draw of a branch whose shape
the report states (where the Nasdaq-100 ends, how deep it falls, how high
the volatility runs), filled in with realistic noise. A result on one is a
result on that draw; docs/research/forecast-window-2027.md runs many seeds
of each branch beside these four (tools/probe_forecast_window.py) before
reading anything into them.

--------------------------------------------------------------------
THE BRANCHES (report weights; the anchors are the middle of each branch's
stated ranges, as % of the Nasdaq-100's Dec 11 close, 26,313)

  BULL   20%  V-recovery: a shallow retest, then a rally to a new record
              (+18.7% needed) by late April; VXN falls from 31 to ~20.
  RANGE  35%  swings between 24,500 and 29,000 and ends -4% to +8%;
              VXN 24-32. Kept just above the 24,980 bear line, which the
              report gives to the two bear branches.
  BEAR   30%  a closing bear market: trough -5% to -12% (here -10%, late
              Feb, around Nvidia), ending -8% to +3%; VXN 30-40.
  CRASH  15%  deep bear: trough -15% to -25% (here -21%, mid-March, the
              stopgap-funding expiry), ending -12% to -25%; VXN 40-50.

Between anchors each session's QQQ log return is a Brownian bridge with
Student-t (4 df) innovations at that session's volatility: VXN x 0.9 (a
typical implied-over-realized premium) / sqrt(252), linear between the
anchors' VXN, x 1.5 on the report's dated catalysts (CPI, jobs, PCE, GDP,
FOMC decisions, quarterly expiries, and the megacap earnings it names).
A path hits every anchor exactly at its session and may overshoot between
them, as markets do; each path's actual low, high and end are reported.

THE MINUTES are real: each synthetic session borrows a real QQQ regular
session (warehouse, 2016-2026) whose close-to-close move, in units of its
own trailing 20-session volatility, is nearest the synthetic one's (one of
the 25 nearest, drawn by the seed), scaled to the synthetic volatility and
tilted so it closes exactly at the synthetic close. Dec 24 borrows a real
half day. So the opening gaps, the U-shaped intraday volatility, the
intraday trends and reversals are QQQ's own.

THE FUND is a daily-reset 3x of that QQQ, priced bar by bar exactly as
STQQQ is (tools/build_stqqq.leverage: TQQQ's 0.84% expense ratio, 2x the
3-month bill rate at its last reading, and STQQQ's calibrated spread), and
scaled so it continues from TQQQ's real 2026-12-11 close. Regular session
only, like the warehouse's TQQQ.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass
from functools import cache
from itertools import pairwise
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
import pandas as pd

NY = "America/New_York"
DATA = _REPO_ROOT / "data"
LAST_REAL = pd.Timestamp("2026-12-11")
WINDOW_END = pd.Timestamp("2027-04-30")
NDX_DEC11 = 26_312.85
NDX_RECORD = 31_224.47
REALIZED_OVER_IMPLIED = 0.9
EVENT_VOL = 1.5
T_DF = 4
NEAREST = 25

# NYSE holidays and the one early close in the window (the report's calendar).
HOLIDAYS = ("2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26")
EARLY_CLOSE = ("2026-12-24",)

# The report's dated catalysts ("Scheduled calendar"); the megacap earnings
# it gives no date for are put on plausible reaction days and named so.
CATALYSTS = {
    "2026-12-15": "Oracle / Micron results (reaction)",
    "2026-12-18": "quarterly options expiry; Micron reaction",
    "2026-12-23": "PCE (Nov)",
    "2027-01-08": "jobs (Dec)",
    "2027-01-13": "CPI (Dec)",
    "2027-01-27": "FOMC decision",
    "2027-01-28": "Q4 GDP + PCE; megacap results (dates TBA, assumed)",
    "2027-02-04": "Meta / Alphabet capex (date TBA, assumed)",
    "2027-02-05": "jobs (Jan)",
    "2027-02-11": "CPI (Jan)",
    "2027-02-25": "PCE + GDP revision; Nvidia Q4 reaction (date TBA, assumed)",
    "2027-03-05": "jobs (Feb)",
    "2027-03-10": "CPI (Feb)",
    "2027-03-17": "FOMC decision with projections",
    "2027-03-19": "quarterly expiry; stopgap funding expires",
    "2027-03-31": "PCE (Feb)",
    "2027-04-02": "jobs (Mar)",
    "2027-04-13": "CPI (Mar)",
    "2027-04-28": "FOMC decision",
    "2027-04-29": "Q1 GDP + PCE",
}


@dataclass(frozen=True)
class Branch:
    name: str
    weight: float
    # (session index from 0 = Dec 11's close, Nasdaq-100 % vs Dec 11, VXN)
    anchors: tuple[tuple[int, float, float], ...]
    seed: int
    story: str
    # The report's stated ranges for the branch (Nasdaq-100 % vs Dec 11): a
    # draw outside them is a different branch and is redrawn.
    end: tuple[float, float]
    low: tuple[float, float]
    high_max: float
    bear_close: bool | None  # must (True) / must not (False) close below 24,980
    record: bool | None  # must (True) / must not (False) close at a new record
    low_in: tuple[int, int]  # the sessions the branch's low falls in (its story's timing)


BRANCHES: dict[str, Branch] = {
    "BULL": Branch(
        "BULL",
        0.20,
        ((0, 0.0, 31.0), (16, -3.5, 30.0), (50, 8.0, 24.0), (95, 19.5, 20.0)),
        2027_0001,
        "V-recovery: retest to -3.5% by early January, then a rally to a new record (+19.5%)",
        end=(15.0, 20.0),
        low=(-5.07, 0.0),
        high_max=25.0,
        bear_close=False,
        record=True,
        low_in=(1, 30),
    ),
    "RANGE": Branch(
        "RANGE",
        0.35,
        ((0, 0.0, 31.0), (30, -4.8, 33.0), (59, 8.0, 25.0), (80, -3.0, 29.0), (95, 2.0, 27.0)),
        2027_0002,
        "range: down to -4.8% late January, up to +8% early March, back to -3%, ends +2%",
        end=(-4.0, 8.0),
        low=(-5.07, 0.0),
        high_max=10.2,
        bear_close=False,
        record=False,
        low_in=(15, 45),
    ),
    "BEAR": Branch(
        "BEAR",
        0.30,
        ((0, 0.0, 31.0), (11, 3.5, 28.0), (52, -10.0, 40.0), (95, -3.0, 32.0)),
        2027_0003,
        "shallow bear: a December bounce, a slide to -10% by late February, ends -3%",
        end=(-8.0, 3.0),
        low=(-12.0, -5.07),
        high_max=10.2,
        bear_close=True,
        record=False,
        low_in=(40, 65),
    ),
    "CRASH": Branch(
        "CRASH",
        0.15,
        ((0, 0.0, 31.0), (24, -6.0, 38.0), (38, -1.0, 33.0), (68, -21.0, 50.0), (95, -16.0, 42.0)),
        2027_0004,
        "deep bear: -6% by mid-January, a failed rally, a slide to -21% by mid-March, ends -16%",
        end=(-25.0, -12.0),
        low=(-25.0, -15.0),
        high_max=10.2,
        bear_close=True,
        record=False,
        low_in=(55, 82),
    ),
}


def ticker(branch: str) -> str:
    return f"FTQQQ_{branch}_2027"


def sessions() -> list[pd.Timestamp]:
    """The window's 95 sessions, Dec 14 2026 to Apr 30 2027."""
    days = pd.bdate_range(LAST_REAL + pd.Timedelta(days=1), WINDOW_END)
    out = [d for d in days if str(d.date()) not in HOLIDAYS]
    assert len(out) == 95, len(out)
    return out


# --------------------------------------------------------------- daily path


def daily_path(branch: Branch, seed: int | None = None) -> pd.DataFrame:
    """95 sessions of QQQ log returns for `branch`: a Brownian bridge with
    Student-t innovations between its anchors, at its VXN path's volatility.
    Columns: ret (log), sigma (that session's daily sigma), cum (log vs Dec 11)."""
    rng = np.random.default_rng(branch.seed if seed is None else seed)
    days = sessions()
    n = len(days)
    idx = np.arange(1, n + 1)
    a_i = np.array([a[0] for a in branch.anchors], float)
    a_v = np.array([math.log1p(a[1] / 100.0) for a in branch.anchors])
    a_x = np.array([a[2] for a in branch.anchors], float)
    vxn = np.interp(idx, a_i, a_x)
    sigma = vxn / 100.0 * REALIZED_OVER_IMPLIED / math.sqrt(252.0)
    events = np.array([str(d.date()) in CATALYSTS for d in days])
    sigma = np.where(events, sigma * EVENT_VOL, sigma)
    t = rng.standard_t(T_DF, size=n) / math.sqrt(T_DF / (T_DF - 2.0))
    raw = sigma * t
    ret = raw.copy()
    # Bridge each segment: spread the gap between the noise's sum and the
    # anchor's move over the segment in proportion to each session's variance.
    knots = list(zip(a_i.astype(int), a_v, strict=True))
    for (i0, v0), (i1, v1) in pairwise(knots):
        seg = slice(i0, i1)  # sessions i0+1 .. i1 are indices i0 .. i1-1
        gap = (v1 - v0) - raw[seg].sum()
        w = sigma[seg] ** 2
        ret[seg] = raw[seg] + gap * w / w.sum()
    return pd.DataFrame(
        {"ret": ret, "sigma": sigma, "cum": np.cumsum(ret), "event": events},
        index=pd.DatetimeIndex(days),
    )


def fits(branch: Branch, path: pd.DataFrame) -> bool:
    """Whether a draw stays inside the branch the report describes."""
    pct = np.expm1(path["cum"].to_numpy()) * 100.0
    ndx = NDX_DEC11 * (1 + pct / 100.0)
    bear = bool((ndx <= NDX_RECORD * 0.8).any())
    record = bool((ndx >= NDX_RECORD).any())
    return (
        branch.end[0] <= pct[-1] <= branch.end[1]
        and branch.low[0] <= min(pct.min(), 0.0) <= branch.low[1]
        and pct.max() <= branch.high_max
        and (branch.bear_close is None or bear == branch.bear_close)
        and (branch.record is None or record == branch.record)
        and branch.low_in[0] <= int(np.argmin(pct)) + 1 <= branch.low_in[1]
    )


def seed_for(branch: Branch, start: int | None = None, tries: int = 5000) -> int:
    """The first seed from `start` (default the branch's own) whose draw fits
    the branch: the branch's paths are draws CONDITIONED on its ranges."""
    first = branch.seed if start is None else start
    for seed in range(first, first + tries):
        if fits(branch, daily_path(branch, seed)):
            return seed
    raise RuntimeError(f"no draw of {branch.name} fits its ranges in {tries} seeds")


# --------------------------------------------------------------- minutes

_LIBRARY: dict | None = None


def _library() -> dict:
    """Every real QQQ regular session as a template: its minutes in log
    terms against the previous close, its close move, and that move in
    units of its trailing 20-session volatility."""
    global _LIBRARY
    if _LIBRARY is not None:
        return _LIBRARY
    q = _real("QQQ")
    ny = q.index.tz_convert(NY)
    day = ny.tz_localize(None).normalize()
    closes = q["close"].groupby(day).last()
    prev = closes.shift(1)
    vol20 = np.log(closes).diff().rolling(20).std().shift(1)
    days, logs, c_moves, z, vols, minutes, volumes = [], [], [], [], [], [], []
    grouped = dict(list(q.groupby(day)))
    for d in closes.index[21:]:
        g = grouped[d]
        p0, s = prev.loc[d], vol20.loc[d]
        if not (p0 > 0 and s > 0):
            continue
        x = np.log(g[["open", "high", "low", "close"]].to_numpy() / p0)
        c = float(x[-1, 3])
        days.append(d)
        logs.append(x)
        c_moves.append(c)
        z.append(c / s)
        vols.append(float(s))
        minutes.append(len(g))
        volumes.append(g["volume"].to_numpy())
    _LIBRARY = {
        "days": days,
        "logs": logs,
        "c": np.array(c_moves),
        "z": np.array(z),
        "vol": np.array(vols),
        "minutes": np.array(minutes),
        "volume": volumes,
    }
    return _LIBRARY


def synthetic_qqq(path: pd.DataFrame, prev_close: float, seed: int) -> tuple[pd.DataFrame, list]:
    """QQQ minutes for each session of `path`, borrowed from real sessions."""
    lib = _library()
    rng = np.random.default_rng(seed + 7)
    full = lib["minutes"] >= 385
    half = (lib["minutes"] >= 200) & (lib["minutes"] < 300)
    parts, used = [], []
    close = prev_close
    for d, row in path.iterrows():
        target_z = row["ret"] / row["sigma"]
        pool = np.flatnonzero(half if str(d.date()) in EARLY_CLOSE else full)
        nearest = pool[np.argsort(np.abs(lib["z"][pool] - target_z))[:NEAREST]]
        j = int(rng.choice(nearest))
        x = lib["logs"][j]
        k = row["sigma"] / lib["vol"][j]
        n = len(x)
        drift = (row["ret"] - k * lib["c"][j]) * (np.arange(1, n + 1) / n)
        y = k * x + drift[:, None]
        px = close * np.exp(y)
        start = pd.Timestamp(f"{d.date()} 09:30", tz=NY)
        idx = pd.date_range(start, periods=n, freq="1min").tz_convert("UTC")
        frame = pd.DataFrame(px, columns=["open", "high", "low", "close"], index=idx)
        frame["high"] = frame[["open", "high", "low", "close"]].max(axis=1)
        frame["low"] = frame[["open", "high", "low", "close"]].min(axis=1)
        frame["volume"] = lib["volume"][j]
        parts.append(frame)
        used.append(str(lib["days"][j].date()))
        close = float(frame["close"].iloc[-1])
    return pd.concat(parts), used


# --------------------------------------------------------------- the fund


@cache
def _costs() -> tuple[float, float]:
    """(the 3-month bill rate in percent at its last reading, STQQQ's
    calibrated annual spread)."""
    from tools.probe_market_state_signals import _read

    rate = float(_read("fred_DTB3").dropna().iloc[-1])
    meta = DATA / "STQQQ_build.json"
    spread = json.loads(meta.read_text())["calibrated_spread_annual"] if meta.exists() else 0.0148
    return rate, float(spread)


@cache
def _real(fund: str) -> pd.DataFrame:
    from engine.warehouse.bars import load_frame

    f = load_frame(fund)
    if f.empty:
        # load_frame answers "no data" when another process holds the
        # warehouse's lock for over 10 s (a busy web queue). Cached, that
        # would hand every later run an empty warm-up: no regime, no trades.
        raise RuntimeError(f"{fund}: the warehouse returned no bars (locked or absent); retry")
    f = f[["open", "high", "low", "close", "volume"]].astype(float)
    return f[f.index < pd.Timestamp(LAST_REAL + pd.Timedelta(days=1), tz=NY)]


def window_bars(branch: Branch, seed: int | None = None) -> tuple[pd.DataFrame, dict]:
    """The synthetic window's 3x minutes (Dec 14 on), continuing from TQQQ's
    real Dec 11 close, and the path's statistics."""
    from tools.build_stqqq import leverage, regular_closes

    seed = seed_for(branch) if seed is None else seed
    path = daily_path(branch, seed)
    qqq = _real("QQQ")
    last_day = qqq[qqq.index >= pd.Timestamp(LAST_REAL, tz=NY)]
    q_close = float(last_day["close"].iloc[-1])
    synth, used = synthetic_qqq(path, q_close, seed)
    rate, spread = _costs()
    rates = pd.Series(rate, index=pd.DatetimeIndex([LAST_REAL, *path.index]))
    levered = leverage(pd.concat([last_day, synth]), rates, spread)
    tq = _real("TQQQ")
    tq_close = float(tq["close"].iloc[-1])
    seam = float(regular_closes(levered).iloc[0])
    levered[["open", "high", "low", "close"]] *= tq_close / seam
    bars = levered[levered.index >= pd.Timestamp(path.index[0], tz=NY)]
    ndx = NDX_DEC11 * np.exp(path["cum"])
    t_closes = regular_closes(bars)
    stats = {
        "branch": branch.name,
        "seed": seed,
        "ndx_end_pct": round(float(math.expm1(path["cum"].iloc[-1]) * 100), 2),
        "ndx_low_pct": round(float(math.expm1(path["cum"].min()) * 100), 2),
        "ndx_high_pct": round(float(math.expm1(path["cum"].max()) * 100), 2),
        "ndx_low_date": str(path["cum"].idxmin().date()),
        "closes_below_bear_line": bool((ndx <= NDX_RECORD * 0.8).any()),
        "new_record": bool((ndx >= NDX_RECORD).any()),
        "realized_vol_ann_pct": round(float(path["ret"].std() * math.sqrt(252) * 100), 1),
        "fund_start": round(tq_close, 4),
        "fund_end": round(float(t_closes.iloc[-1]), 4),
        "fund_end_pct": round((float(t_closes.iloc[-1]) / tq_close - 1) * 100, 2),
        "fund_low_pct": round((float(t_closes.min()) / tq_close - 1) * 100, 2),
        "fund_high_pct": round((float(t_closes.max()) / tq_close - 1) * 100, 2),
        "template_sessions": used,
    }
    return bars, stats


def build(branch_name: str) -> tuple[pd.DataFrame, dict]:
    branch = BRANCHES[branch_name]
    bars, stats = window_bars(branch)
    real = _real("TQQQ")
    full = pd.concat([real, bars]).sort_index()
    full = full[~full.index.duplicated(keep="last")]
    rate, spread = _costs()
    meta = {
        "ticker": ticker(branch_name),
        "weight": branch.weight,
        "story": branch.story,
        "anchors": [
            {
                "session": i,
                "ndx_pct": v,
                "vxn": x,
                "date": str(sessions()[i - 1].date()) if i else str(LAST_REAL.date()),
            }
            for i, v, x in branch.anchors
        ],
        "real_until": str(LAST_REAL.date()),
        "synthetic": [str(sessions()[0].date()), str(sessions()[-1].date())],
        "bill_rate_pct": rate,
        "spread_annual": spread,
        "realized_over_implied": REALIZED_OVER_IMPLIED,
        "event_vol": EVENT_VOL,
        "catalysts": CATALYSTS,
        "rows": len(full),
        **stats,
    }
    return full, meta


def write_csv(frame: pd.DataFrame, path: Path) -> None:
    out = frame.copy()
    out.index.name = "timestamp"
    out["volume"] = out["volume"].round().astype("int64")
    out.to_csv(path, float_format="%.6f")


def ingest(name: str, csv: Path, meta: dict) -> dict:
    import datetime as dt
    import shutil

    from engine.warehouse.connection import open_warehouse
    from engine.warehouse.ingest import ingest_ohlcv_csv, upsert_assets
    from engine.warehouse.lake import fund_dir

    root = _REPO_ROOT / "warehouse"
    old = fund_dir(root, name)
    if Path(old).exists():
        shutil.rmtree(old)
    con = open_warehouse(root)
    try:
        report = ingest_ohlcv_csv(con, root, csv, name, overwrite=True)
        upsert_assets(
            con,
            [
                {
                    "ticker": name,
                    "sector": "Leveraged Equity Index (simulated forecast path)",
                    "active_from": dt.date(2016, 1, 4),
                    "is_leveraged": True,
                    "leverage_ratio": 3.0,
                    "notes": (
                        f"SYNTHETIC FORECAST PATH ({meta['story']}): real TQQQ to "
                        f"{meta['real_until']}, then one seeded draw of the "
                        f"{meta['ticker'].split('_')[1]} branch of the Dec 12 2026 forecast "
                        f"to {meta['synthetic'][1]} (tools/build_forecast_paths.py). Not a "
                        "price forecast."
                    ),
                }
            ],
        )
    finally:
        con.close()
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--ingest", action="store_true")
    parser.add_argument("--report", action="store_true")
    parser.add_argument("--branch", nargs="+", choices=sorted(BRANCHES), default=list(BRANCHES))
    args = parser.parse_args(argv)
    summary = {}
    for name in args.branch:
        frame, meta = build(name)
        show = {k: v for k, v in meta.items() if k not in ("catalysts", "template_sessions")}
        summary[name] = show
        if args.report:
            continue
        csv = DATA / f"{ticker(name)}_1min.csv"
        write_csv(frame, csv)
        if args.ingest:
            meta["warehouse"] = ingest(ticker(name), csv, meta)
        (DATA / f"{ticker(name)}_build.json").write_text(json.dumps(meta, indent=1, default=str))
    print(json.dumps(summary, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
