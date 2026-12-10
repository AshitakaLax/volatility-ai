#!/usr/bin/env python
"""
STQQQ, a simulated TQQQ back to QQQ's first session (1999-03-10), as
1-minute bars in the warehouse beside the real funds.

    python tools/build_stqqq.py                # build, validate, write data/STQQQ_1min.csv
    python tools/build_stqqq.py --ingest       # ... and ingest STQQQ into the warehouse
    python tools/build_stqqq.py --report       # the validation against real TQQQ only

--------------------------------------------------------------------
WHAT IT IS

A daily-reset 3x QQQ, priced bar by bar the way TQQQ is: every bar of
session d is the last reset value times (1 + 3 x QQQ's move since the
reference close). The reference is the previous regular close for the
pre-market and the regular session, and the same session's close for
the post-market (TQQQ's leverage resets at the 4 p.m. close). Highs map
to highs and lows to lows (3x is monotone). Volume is QQQ's.

Each reset is charged a day of costs: TQQQ's expense ratio (0.84% a
year), financing on the 2x borrowed notional at the 3-month bill rate
(FRED DTB3, read point in time), and one constant spread, CALIBRATED so
that STQQQ's regular-session closes compound to the same 2016-2026
return as the warehouse's real TQQQ. The level is then scaled so STQQQ's
first 2016 bar (2016-01-04 09:30) equals TQQQ's: from there the two
start at the same price, and before it STQQQ is TQQQ's history as it
would have been.

--------------------------------------------------------------------
THE QQQ BARS IT IS BUILT FROM

  2016-01-04 on   real 1-minute bars. With the extended-hours file
                  (data/alpaca_ext/QQQ_1min_ext.csv, Alpaca SIP, fetched
                  by the owner) the pre- and post-market are included;
                  otherwise the warehouse's regular-session QQQ.
  1999-03-10 to   SYNTHETIC: Yahoo's daily QQQ open, high, low and close,
  2015-12-31      put on the warehouse's adjusted basis (x adjclose /
                  close), each session filled with 390 regular-session
                  minutes by a seeded Brownian bridge from the open to the
                  close, stretched to touch the day's high and low (the
                  owner's choice: no minute history exists here before
                  2016). No pre- or post-market bars before 2016, no
                  early closes (half days get 390 minutes), and volume is
                  the day's spread over a U-shaped intraday profile.

Everything is on the warehouse's split- and dividend-adjusted basis, as
its QQQ and TQQQ are. Writes data/STQQQ_1min.csv (git-ignored) and
data/STQQQ_build.json (the construction, the calibration and the
validation); --ingest puts STQQQ in the Parquet lake and its row in the
assets table, flagged as simulated.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
import pandas as pd

NY = "America/New_York"
LEVERAGE = 3.0
EXPENSE_RATIO = 0.0084
SYNTHETIC_END = pd.Timestamp("2016-01-01")
ANCHOR_DAY = pd.Timestamp("2016-01-04")
DATA = _REPO_ROOT / "data"
EXT_FILE = DATA / "alpaca_ext" / "QQQ_1min_ext.csv"
YAHOO_FILE = DATA / "alpaca_ext" / "yahoo_QQQ_daily_ohlc.csv"
OUT_CSV = DATA / "STQQQ_1min.csv"
OUT_META = DATA / "STQQQ_build.json"
SEED = 19990310


# --------------------------------------------------------------- QQQ bars


def _minutes(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame[["open", "high", "low", "close", "volume"]].astype(float).copy()
    out.index = pd.DatetimeIndex(out.index).tz_convert("UTC")
    return out[~out.index.duplicated(keep="last")].sort_index()


def real_qqq() -> tuple[pd.DataFrame, str]:
    """2016 on: the extended-hours file if the owner fetched it, else the warehouse."""
    if EXT_FILE.exists():
        raw = pd.read_csv(EXT_FILE)
        tcol = next(c for c in raw.columns if c.lower() in ("timestamp", "time", "date"))
        raw.index = pd.to_datetime(raw[tcol], utc=True)
        return _minutes(raw), f"{EXT_FILE.relative_to(_REPO_ROOT)} (Alpaca SIP, extended hours)"
    from engine.warehouse.bars import load_frame

    return _minutes(load_frame("QQQ")), "warehouse QQQ (regular session only)"


def yahoo_daily() -> pd.DataFrame:
    y = pd.read_csv(YAHOO_FILE, parse_dates=["ts"])
    y.index = y["ts"].dt.tz_convert(NY).dt.tz_localize(None).dt.normalize()
    factor = y["adjclose"] / y["close"]
    out = pd.DataFrame({c: y[c] * factor for c in ("open", "high", "low", "close")})
    out["volume"] = y["volume"].astype(float)
    return out.dropna()


_PROFILE = None


def _volume_profile() -> np.ndarray:
    global _PROFILE
    if _PROFILE is None:
        x = np.linspace(0, 1, 390)
        p = 1.0 + 2.5 * (x - 0.5) ** 2 * 4  # U-shaped: heavy open and close
        _PROFILE = p / p.sum()
    return _PROFILE


def synthetic_day(day: pd.Timestamp, o, h, low, c, volume, rng) -> pd.DataFrame:
    """390 minutes from o to c touching h and low, sub-sampled 5 points a minute."""
    n = 390 * 5
    steps = rng.standard_normal(n)
    walk = np.concatenate([[0.0], np.cumsum(steps)])
    t = np.linspace(0, 1, n + 1)
    bridge = walk - t * walk[-1]  # 0 at both ends
    line = o + (c - o) * t
    path = line.copy()
    pos, neg = bridge > 0, bridge < 0
    # Scale the bridge's upper and lower halves so the path just touches the
    # day's high and low: the largest factor that keeps every point inside.
    if pos.any():
        s_up = np.min((h - line[pos]) / bridge[pos])
        path[pos] = line[pos] + bridge[pos] * max(s_up, 0.0)
    if neg.any():
        s_dn = np.min((line[neg] - low) / -bridge[neg])
        path[neg] = line[neg] + bridge[neg] * max(s_dn, 0.0)
    path = np.clip(path, low, h)
    path[0], path[-1] = o, c
    seg = path[:-1].reshape(390, 5)
    nxt = path[5::5]
    opens = seg[:, 0]
    closes = nxt
    highs = np.maximum(seg.max(axis=1), closes)
    lows = np.minimum(seg.min(axis=1), closes)
    start = pd.Timestamp(f"{day.date()} 09:30", tz=NY)
    idx = pd.date_range(start, periods=390, freq="1min").tz_convert("UTC")
    vol = np.round(volume * _volume_profile())
    return pd.DataFrame(
        {"open": opens, "high": highs, "low": lows, "close": closes, "volume": vol}, index=idx
    )


def synthetic_qqq(daily: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    days = daily[daily.index < SYNTHETIC_END]
    parts = [
        synthetic_day(
            d,
            r.open,
            max(r.high, r.open, r.close),
            min(r.low, r.open, r.close),
            r.close,
            r.volume,
            rng,
        )
        for d, r in days.iterrows()
    ]
    return pd.concat(parts)


# --------------------------------------------------------------- STQQQ


def _session(index: pd.DatetimeIndex) -> tuple[np.ndarray, np.ndarray]:
    ny = index.tz_convert(NY)
    minute = ny.hour * 60 + ny.minute
    part = np.where(minute < 570, 0, np.where(minute < 960, 1, 2))  # pre, regular, post
    return ny.tz_localize(None).normalize().to_numpy(), part


def leverage(qqq: pd.DataFrame, rate: pd.Series, spread: float) -> pd.DataFrame:
    """STQQQ bars (unscaled, starting at 1.0) from QQQ bars and an annual cost spread."""
    days, part = _session(qqq.index)
    reg = part == 1
    df = qqq.copy()
    df["day"], df["part"] = days, part
    closes = df[reg].groupby("day")["close"].last()
    session_days = closes.index
    rate_on = rate.reindex(rate.index.union(session_days)).ffill().reindex(session_days).fillna(0.0)
    cost = (EXPENSE_RATIO + (LEVERAGE - 1.0) * rate_on / 100.0 + spread) / 252.0
    q_close = closes.to_numpy()
    q_prev = np.concatenate([[np.nan], q_close[:-1]])
    r = q_close / q_prev - 1.0
    r[0] = 0.0
    s_close = np.cumprod((1.0 + LEVERAGE * r) * (1.0 - cost.to_numpy()))
    s_prev = np.concatenate([[1.0], s_close[:-1]])
    ref = pd.DataFrame(
        {
            "q_prev": q_prev,
            "q_close": q_close,
            "s_prev": s_prev * (1.0 - cost.to_numpy()),
            "s_close": s_close,
        },
        index=session_days,
    )
    ref.loc[ref.index[0], "q_prev"] = q_close[0] / (1.0 + 0.0)
    m = ref.reindex(df["day"].to_numpy())
    post = df["part"].to_numpy() == 2
    q_ref = np.where(post, m["q_close"].to_numpy(), m["q_prev"].to_numpy())
    s_ref = np.where(post, m["s_close"].to_numpy(), m["s_prev"].to_numpy())
    out = pd.DataFrame(index=df.index)
    for col in ("open", "high", "low", "close"):
        out[col] = s_ref * (1.0 + LEVERAGE * (df[col].to_numpy() / q_ref - 1.0))
    out["volume"] = df["volume"].to_numpy()
    out = out.dropna()
    return out[(out[["open", "high", "low", "close"]] > 0).all(axis=1)]


def regular_closes(bars: pd.DataFrame) -> pd.Series:
    days, part = _session(bars.index)
    reg = bars[part == 1]
    return reg["close"].groupby(days[part == 1]).last()


def calibrate(qqq: pd.DataFrame, rate: pd.Series, tqqq_closes: pd.Series) -> tuple[float, dict]:
    """The cost spread that makes STQQQ's 2016-on growth equal TQQQ's."""
    window = qqq[qqq.index >= pd.Timestamp(ANCHOR_DAY, tz=NY)]
    target = tqqq_closes.iloc[-1] / tqqq_closes.iloc[0]
    lo, hi = -0.10, 0.20
    for _ in range(40):
        mid = (lo + hi) / 2
        s = regular_closes(leverage(window, rate, mid)).reindex(tqqq_closes.index).dropna()
        growth = s.iloc[-1] / s.iloc[0]
        if growth > target:
            lo = mid
        else:
            hi = mid
    spread = (lo + hi) / 2
    return spread, {
        "tqqq_growth": float(target),
        "window": [str(tqqq_closes.index[0].date()), str(tqqq_closes.index[-1].date())],
    }


def validate(stqqq: pd.DataFrame, tqqq_closes: pd.Series) -> dict:
    s = regular_closes(stqqq).reindex(tqqq_closes.index).dropna()
    t = tqqq_closes.reindex(s.index)
    rs, rt = np.log(s).diff().dropna(), np.log(t).diff().dropna()
    te = (rs - rt).std() * math.sqrt(252)
    yearly = {
        str(y): [
            round(float(g.iloc[-1] / g.iloc[0] - 1) * 100, 1),
            round(float(t.loc[g.index].iloc[-1] / t.loc[g.index].iloc[0] - 1) * 100, 1),
        ]
        for y, g in s.groupby(s.index.year)
    }
    return {
        "daily_return_correlation": round(float(rs.corr(rt)), 5),
        "tracking_error_annual_pct": round(float(te) * 100, 2),
        "max_level_gap_pct": round(float((s / t - 1).abs().max()) * 100, 2),
        "year_return_pct_stqqq_vs_tqqq": yearly,
    }


def build() -> tuple[pd.DataFrame, dict]:
    from engine.warehouse.bars import load_frame
    from tools.probe_market_state_signals import _read

    real, source = real_qqq()
    real = real[real.index >= pd.Timestamp(ANCHOR_DAY, tz=NY) - pd.Timedelta(hours=6)]
    daily = yahoo_daily()
    synth = synthetic_qqq(daily)
    # the synthetic years sit on the real bars' level: rescale at the seam
    seam_real = regular_closes(real).iloc[0]
    seam_synth_prev = daily[daily.index < SYNTHETIC_END]["close"].iloc[-1]
    q_first = daily.loc[ANCHOR_DAY, "close"] if ANCHOR_DAY in daily.index else seam_real
    scale = (seam_real / q_first) if q_first else 1.0
    synth[["open", "high", "low", "close"]] *= scale
    qqq = pd.concat([synth, real]).sort_index()
    qqq = qqq[~qqq.index.duplicated(keep="last")]
    rate = _read("fred_DTB3")
    tq = load_frame("TQQQ")
    tq_closes = regular_closes(_minutes(tq))
    spread, cal = calibrate(qqq, rate, tq_closes)
    st = leverage(qqq, rate, spread)
    # anchor: STQQQ's first 2016 regular bar opens at TQQQ's first 2016 bar's open
    first_reg = st[(st.index >= pd.Timestamp(f"{ANCHOR_DAY.date()} 09:30", tz=NY))].iloc[0]
    tq_first = tq.iloc[0]
    k = float(tq_first["open"]) / float(first_reg["open"])
    st[["open", "high", "low", "close"]] *= k
    meta = {
        "ticker": "STQQQ",
        "leverage": LEVERAGE,
        "expense_ratio": EXPENSE_RATIO,
        "financing": "(leverage - 1) x FRED DTB3, point in time",
        "calibrated_spread_annual": round(spread, 6),
        "calibration": cal,
        "anchor": {
            "day": str(ANCHOR_DAY.date()),
            "tqqq_first_open": float(tq_first["open"]),
            "scale": k,
        },
        "qqq_2016_on": source,
        "qqq_before_2016": f"synthetic: Yahoo daily OHLC (adjusted), seeded Brownian bridge, seed {SEED}",
        "synthetic_seam_scale": float(scale),
        "seam_check_prev_close": float(seam_synth_prev),
        "rows": len(st),
        "first_bar": str(st.index[0]),
        "last_bar": str(st.index[-1]),
        "validation_vs_tqqq": validate(st, tq_closes),
    }
    return st, meta


def write_csv(st: pd.DataFrame) -> None:
    out = st.copy()
    out.index.name = "timestamp"
    out["volume"] = out["volume"].round().astype("int64")
    out.to_csv(OUT_CSV, float_format="%.6f")


def ingest(meta: dict) -> dict:
    import datetime as dt
    import shutil

    from engine.warehouse.connection import open_warehouse
    from engine.warehouse.ingest import ingest_ohlcv_csv, upsert_assets
    from engine.warehouse.lake import fund_dir

    root = _REPO_ROOT / "warehouse"
    # a rebuild replaces the whole fund: no stale year file may survive it
    old = fund_dir(root, "STQQQ")
    if Path(old).exists():
        shutil.rmtree(old)
    con = open_warehouse(root)
    try:
        report = ingest_ohlcv_csv(con, root, OUT_CSV, "STQQQ", overwrite=True)
        upsert_assets(
            con,
            [
                {
                    "ticker": "STQQQ",
                    "sector": "Leveraged Equity Index (simulated)",
                    "active_from": dt.date(1999, 3, 10),
                    "is_leveraged": True,
                    "leverage_ratio": LEVERAGE,
                    "notes": (
                        "SIMULATED TQQQ: daily-reset 3x QQQ (tools/build_stqqq.py). Synthetic minute "
                        "paths before 2016 from daily OHLC; real QQQ minutes after. Costs calibrated "
                        f"to TQQQ 2016 on (spread {meta['calibrated_spread_annual']:.4f}/yr); level "
                        "anchored to TQQQ's 2016-01-04 open."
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
    args = parser.parse_args(argv)
    st, meta = build()
    if args.report:
        print(json.dumps(meta, indent=1))
        return 0
    write_csv(st)
    if args.ingest:
        meta["warehouse"] = ingest(meta)
    OUT_META.write_text(json.dumps(meta, indent=1, default=str))
    print(
        json.dumps(
            {k: v for k, v in meta.items() if k != "validation_vs_tqqq"}, indent=1, default=str
        )
    )
    print(json.dumps(meta["validation_vs_tqqq"], indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
