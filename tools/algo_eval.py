#!/usr/bin/env python
"""Isolated evaluation of one algorithm across a spread of assets: the
standalone layer of the algo-research skill's evaluation protocol
(.claude/skills/algo-research/references/evaluation-protocol.md).

    python tools/algo_eval.py run --signal docs/algorithms/evals/<slug>/signal.py:signal \\
        --assets TQQQ QQQ SPY IWM TLT GLD AAPL --probes BTC-USD --bars data/external \\
        --params lookback=252 --params lookback=126 --out docs/algorithms/evals/<slug>
    python tools/algo_eval.py audit --signal module:function --assets QQQ --bars data/external
    python tools/algo_eval.py score docs/algorithms/evals/<slug>     # rewrite scorecard.json

--------------------------------------------------------------------
THE CONTRACT

The algorithm under test is a function, given as `module:function` or
`path/to/file.py:function`:

    signal(bars, **params) -> pd.Series            (--mode exposure, default)
    allocate(closes, **params) -> pd.DataFrame     (--mode allocator)

`bars` is one asset's daily bars indexed by session date: `close`, plus
whichever of open/high/low/volume the source has. The function returns
the exposure DECIDED AT EACH SESSION'S CLOSE from rows up to and
including that session: 1 long, 0 cash, a fraction or multiplier for a
sizer, negative only with --allow-short; NaN while it warms up. An
allocator gets one close column per asset and returns weights the same
way. A function with an `extras` parameter also gets every --extra series
(VIX, a benchmark, a macro print), aligned to the session dates and
lagged by --extra-lag sessions. Anything the function needs beyond that
-- a catalog function that wants returns, a gate class that wants bars
one at a time -- belongs in a small adapter file beside the artifacts.

--------------------------------------------------------------------
WHAT IT MEASURES, AND AGAINST WHAT

Execution is causal by construction: a decision at D's close trades at
D+1's open (next_open, when every asset has opens) or D+1's close
(next_close). same_close trades at the decision's own close, which
peeks at a price nobody trades at in time; it is allowed only when asked
for and the report says so. Costs are charged on turnover; cash earns
--cash-yield.

Two baselines. Buy-and-hold on the same window says what using the
algorithm did to the result (its total effect). The NULL says whether its
TIMING carried information: the algorithm's own decision series,
circularly shifted against the returns --null times. A shift keeps the
exposure level, the turnover and the persistence exactly and destroys only
the alignment with the market, so a regime filter that is in cash half
the time gets no credit for the drawdown that being in cash half the time
buys anyway. The percentile of the algorithm's Calmar inside that
distribution is its timing skill on the project objective (return AND
drawdown; ledger §1). Corrections of the --windows-from reference (10%
or more, peak to trough) are scored separately, as the project scores
them.

Before any of that, the CAUSALITY AUDIT re-runs the function on history
truncated at several dates and requires the decisions near each cut to
equal the full run's. A centred window, a backfill, a full-sample z-score
or a shift(-1) all fail it; an evaluation that fails is `invalid`, not
merely worse.

--------------------------------------------------------------------
WHAT IT WRITES (--out)

run.json        the exact invocation, data fingerprints, settings, commit
causality.json  the audit, per asset and parameter set (cut count, first and last cut)
metrics.json    per parameter set and asset: strategy, buy-and-hold, null
                distribution, percentiles, halves, correction windows
scorecard.json  the aggregate and the SUGGESTED tier, with its reasons
report.md       the same, for a reader

The judge (references/judge.md) reads these and writes judge.json; the
tier on the algorithm's page is the judge's. Nothing here fetches data:
pass files that exist, or the warehouse (--warehouse), so two runs of one
command compare the same data.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import importlib.util
import inspect
import json
import math
import subprocess
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

ROOT = Path(__file__).resolve().parent.parent
TRADING_DAYS = 252
CALMAR_CAP = 50.0
EXECUTIONS = ("next_open", "next_close", "same_close")

# The suggested tier's thresholds (references/influence-ranking.md quotes
# them; change both together). skill = 2 * median null percentile - 100.
THRESHOLDS = {
    "breadth_pct": 80.0,  # an asset "beats the null" at or above this percentile
    "harm_pct": 20.0,  # and "loses to it" at or below this one
    "min_years": 5.0,  # an in-scope asset counts toward the tier with this much history
    "min_core_assets": 3,
    "decisive": {"skill": 70, "breadth": 0.7, "consistency": 0.7, "robust": 40},
    "strong": {"skill": 50, "breadth": 0.5, "consistency": 0.6, "robust": 20},
    "moderate": {"skill": 25, "breadth": 0.3},
    "marginal": {"skill": 10, "breadth": 0.2},
    "harmful": {"skill": -25, "harm_breadth": 0.5},
}


# ---------------------------------------------------------------- loading


def _parse_value(text: str):
    low = text.lower()
    if low in ("true", "false"):
        return low == "true"
    if low in ("none", "null"):
        return None
    for cast in (int, float):
        try:
            return cast(text)
        except ValueError:
            pass
    return text


def parse_params(spec: str | None) -> dict:
    """'lookback=252,hurdle=0' -> {'lookback': 252, 'hurdle': 0}."""
    out: dict = {}
    for part in (spec or "").split(","):
        part = part.strip()
        if not part:
            continue
        key, sep, value = part.partition("=")
        if not sep:
            raise ValueError(f"parameter {part!r} is not key=value")
        out[key.strip()] = _parse_value(value.strip())
    return out


def resolve_callable(ref: str):
    """'pkg.module:name' or 'path/to/file.py:name' -> the function."""
    target, sep, name = ref.rpartition(":")
    if not sep or not target or not name:
        raise ValueError(f"--signal {ref!r} must be module:function or file.py:function")
    if target.endswith(".py"):
        path = Path(target)
        if not path.is_absolute():
            path = (Path.cwd() / path).resolve()
        spec = importlib.util.spec_from_file_location(f"algo_eval_signal_{path.stem}", path)
        if spec is None or spec.loader is None:
            raise ValueError(f"cannot load {path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    else:
        module = importlib.import_module(target)
    fn = getattr(module, name, None)
    if not callable(fn):
        raise ValueError(f"{ref!r} is not a callable")
    return fn


def file_key(symbol: str) -> str:
    """research.ml.sources' Yahoo file key: ^VIX -> VIX, BTC-USD -> BTCUSD."""
    if symbol == "DX-Y.NYB":
        return "DXY"
    return "".join(ch for ch in symbol if ch.isalnum())


def find_bars_file(directory: Path, symbol: str) -> Path | None:
    for name in (f"{symbol}.csv", f"{symbol.upper()}.csv", f"yahoo_{file_key(symbol)}.csv"):
        path = directory / name
        if path.is_file():
            return path
    return None


def parse_times(values) -> pd.DatetimeIndex:
    """Timestamps as written. A bare date ("2016-01-04") is that session's
    label and stays that date: reading it as midnight UTC and converting to
    New York would move every session back a day. A time with an offset
    ("2016-01-04 21:00:00+00:00", the external lake's close stamp) keeps it,
    and to_daily dates it in New York; mixed offsets (minute bars across a
    DST change) are read through UTC."""
    text = pd.Series(values).astype(str).str.strip()
    try:
        return pd.DatetimeIndex(pd.to_datetime(text, format="mixed"))
    except (ValueError, TypeError):
        return pd.DatetimeIndex(pd.to_datetime(text, utc=True, format="mixed"))


def to_daily(frame: pd.DataFrame) -> pd.DataFrame:
    """Index by session date; intraday rows aggregate to one bar per date
    (open first, high max, low min, close last, volume sum). Aware times are
    dated in New York; naive ones (bare dates) are taken as they are."""
    index = pd.DatetimeIndex(frame.index)
    if index.tz is not None:
        index = index.tz_convert("America/New_York").tz_localize(None)
    frame = frame.copy()
    frame.index = index.normalize()
    frame = frame.sort_index()
    if not frame.index.has_duplicates:
        return frame
    agg = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}
    return frame.groupby(level=0).agg({c: agg[c] for c in frame.columns if c in agg})


def load_bars_csv(path: Path, prices: bool = True) -> pd.DataFrame:
    """One CSV as daily rows. `prices` (bars) keeps only positive closes; an
    extra input (a spread, an index around zero, a 0/1 flag) keeps its sign."""
    raw = pd.read_csv(path)
    lower = {c.lower().strip(): c for c in raw.columns}
    time_col = next(
        (lower[c] for c in ("timestamp", "date", "datetime", "time") if c in lower), raw.columns[0]
    )
    frame = pd.DataFrame(index=parse_times(raw[time_col]))
    for col in ("open", "high", "low", "close", "volume"):
        source = lower.get(col) or (lower.get("adj close") if col == "close" else None)
        if source is not None:
            frame[col] = pd.to_numeric(raw[source], errors="coerce").to_numpy()
    if "close" not in frame:
        value_cols = [c for c in raw.columns if c != time_col]
        if len(value_cols) != 1:
            raise ValueError(f"{path}: no close column")
        frame["close"] = pd.to_numeric(raw[value_cols[0]], errors="coerce").to_numpy()
    frame = to_daily(frame.dropna(subset=["close"]))
    return frame[frame["close"] > 0] if prices else frame


def load_series_csv(path: Path) -> pd.Series:
    """An extra input: timestamp,value (or date,close) -> Series by session date.
    Zero and negative values are kept: a yield spread, a stress index or a flag
    is not a price (dropping them once hid every yield-curve inversion)."""
    frame = load_bars_csv(path, prices=False)
    return frame["close"].rename(path.stem)


def load_warehouse(symbol: str) -> pd.DataFrame:
    from engine.warehouse.bars import load_frame  # duckdb: optional dependency

    frame = load_frame(symbol)
    if frame is None or frame.empty:
        raise FileNotFoundError(f"the warehouse has no bars for {symbol}")
    return to_daily(frame[[c for c in ("open", "high", "low", "close", "volume") if c in frame]])


def fingerprint_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()[:16]


# ---------------------------------------------------------------- core arithmetic


def returns_from_closes(close: pd.Series) -> pd.Series:
    return close.pct_change()


def apply_execution(
    decisions: np.ndarray,
    bars: pd.DataFrame,
    execution: str,
    cost_bps: float,
    cash_yield: float,
) -> tuple[np.ndarray, np.ndarray]:
    """(daily strategy returns, exposure held through each day's close).

    decisions[i] is decided at session i's close. Row i of the result is
    session i's return; rows before the first tradable decision are NaN."""
    close = bars["close"].to_numpy(dtype=float)
    n = len(close)
    r = np.full(n, np.nan)
    r[1:] = close[1:] / close[:-1] - 1.0
    d = np.asarray(decisions, dtype=float)
    lag1 = np.full(n, np.nan)
    lag1[1:] = d[:-1]
    lag2 = np.full(n, np.nan)
    lag2[2:] = d[:-2]
    cash_daily = (1.0 + cash_yield) ** (1.0 / TRADING_DAYS) - 1.0
    cost = cost_bps / 1e4
    if execution == "next_open":
        opens = bars["open"].to_numpy(dtype=float)
        overnight = np.full(n, np.nan)
        overnight[1:] = opens[1:] / close[:-1] - 1.0
        intraday = close / opens - 1.0
        held = lag1  # after the open trade
        before = np.where(np.isnan(lag2), 0.0, lag2)  # overnight: the position before this open
        gross = (1.0 + before * overnight) * (1.0 + held * intraday) - 1.0
        turnover = np.abs(held - np.where(np.isnan(lag2), 0.0, lag2))
    else:
        held = lag2 if execution == "next_close" else lag1
        previous = np.full(n, np.nan)
        previous[1:] = held[:-1]
        gross = held * r
        turnover = np.abs(held - np.where(np.isnan(previous), 0.0, previous))
    net = gross + cash_daily * np.clip(1.0 - held, 0.0, None) - cost * turnover
    net[np.isnan(held)] = np.nan
    return net, held


def max_drawdown(ret: np.ndarray) -> float:
    equity = np.cumprod(1.0 + ret)
    peak = np.maximum.accumulate(np.concatenate([[1.0], equity]))[1:]
    return float((equity / peak - 1.0).min()) if equity.size else 0.0


def metrics(ret: np.ndarray, held: np.ndarray | None = None) -> dict:
    """CAGR, volatility, Sharpe (rf 0), max drawdown (<= 0), Calmar
    (capped at +-50), and exposure / turnover when `held` is given."""
    ret = np.asarray(ret, dtype=float)
    n = ret.size
    if n == 0:
        empty = dict.fromkeys(
            ("total_return", "cagr", "volatility", "sharpe", "max_drawdown", "calmar"), 0.0
        )
        return {"years": 0.0, **empty}
    years = n / TRADING_DAYS
    equity_end = float(np.prod(1.0 + ret)) if n else 1.0
    cagr = equity_end ** (1.0 / years) - 1.0 if years > 0 and equity_end > 0 else -1.0
    sd = float(ret.std(ddof=1)) if n > 1 else 0.0
    mdd = max_drawdown(ret)
    calmar = cagr / abs(mdd) if mdd < -1e-12 else (CALMAR_CAP if cagr > 0 else 0.0)
    out = {
        "years": round(years, 3),
        "total_return": equity_end - 1.0,
        "cagr": cagr,
        "volatility": sd * math.sqrt(TRADING_DAYS),
        "sharpe": float(ret.mean()) / sd * math.sqrt(TRADING_DAYS) if sd > 0 else 0.0,
        "max_drawdown": mdd,
        "calmar": float(np.clip(calmar, -CALMAR_CAP, CALMAR_CAP)),
    }
    if held is not None:
        h = np.asarray(held, dtype=float)
        changes = np.abs(np.diff(h)) > 1e-9
        out["exposure_mean"] = float(h.mean()) if h.size else 0.0
        out["turnover_per_year"] = float(np.abs(np.diff(h)).sum() / years) if years > 0 else 0.0
        out["changes_per_year"] = float(changes.sum() / years) if years > 0 else 0.0
    return out


def percentile_of(value: float, distribution: np.ndarray) -> float:
    """Mid-rank percentile of value in distribution, 0-100."""
    dist = np.asarray(distribution, dtype=float)
    if dist.size == 0:
        return float("nan")
    below = float((dist < value - 1e-12).sum())
    equal = float((np.abs(dist - value) <= 1e-12).sum())
    return 100.0 * (below + 0.5 * equal) / dist.size


def correction_windows(close: pd.Series, depth: float = 0.10) -> list[dict]:
    """Peak-to-trough declines of at least `depth`: one per drawdown
    episode (a peak until the price regains it), trough = its low."""
    windows = []
    values = close.dropna()
    if values.empty:
        return windows
    peak_v = trough_v = float(values.iloc[0])
    peak_d = trough_d = values.index[0]

    def close_out():
        if trough_v / peak_v - 1.0 <= -depth:
            windows.append(
                {
                    "peak": str(peak_d.date()),
                    "trough": str(trough_d.date()),
                    "depth": trough_v / peak_v - 1.0,
                }
            )

    for when, price in values.items():
        price = float(price)
        if price >= peak_v:
            close_out()
            peak_v = trough_v = price
            peak_d = trough_d = when
        elif price < trough_v:
            trough_v, trough_d = price, when
    close_out()
    return windows


def window_return(ret: pd.Series, start: str, end: str) -> float | None:
    """Compounded return from the close of `start` to the close of `end`;
    None unless the series covers the whole window."""
    s, e = pd.Timestamp(start), pd.Timestamp(end)
    valid = ret.dropna()
    if valid.empty or valid.index[0] > s or valid.index[-1] < e:
        return None
    part = valid[(valid.index > s) & (valid.index <= e)]
    return float(np.prod(1.0 + part.to_numpy()) - 1.0)


def null_shifts(n: int, count: int, seed: int, min_shift: int = 21) -> np.ndarray:
    """Distinct circular shifts in [min_shift, n - min_shift]."""
    low, high = min_shift, n - min_shift
    if high <= low:
        return np.array([], dtype=int)
    rng = np.random.default_rng(seed)
    pool = np.arange(low, high + 1)
    return np.sort(rng.choice(pool, size=min(count, pool.size), replace=False))


# ---------------------------------------------------------------- the causality audit


def _call(fn, data, params: dict, extras: dict | None):
    kwargs = dict(params)
    if extras is not None and "extras" in inspect.signature(fn).parameters:
        kwargs["extras"] = extras
    return fn(data, **kwargs)


def _as_decisions(out, index: pd.Index, allow_short: bool, max_exposure: float) -> pd.Series:
    if isinstance(out, pd.DataFrame):
        if out.shape[1] != 1:
            raise ValueError("a signal returns one column; use --mode allocator for weights")
        out = out.iloc[:, 0]
    if not isinstance(out, pd.Series):
        out = pd.Series(np.asarray(out, dtype=float), index=index[-len(out) :])
    out = out.astype(float)
    extra = out.index.difference(index)
    if len(extra):
        raise ValueError(
            f"the signal returned dates the bars do not have, e.g. {extra[:3].tolist()}"
        )
    lo = -max_exposure if allow_short else 0.0
    return out.reindex(index).clip(lo, max_exposure)


def causality_audit(
    fn,
    data,
    params: dict,
    extras: dict | None,
    n_cuts: int = 120,
    tail: int = 5,
    tol: float = 1e-7,
    to_series=None,
) -> dict:
    """Re-run on data truncated at n_cuts dates (0: at every session); the
    last `tail` decisions before each cut must equal the full run's. Works
    for a Series (signal) or a DataFrame (allocator) result.

    Dense by default: a leak through a period end (a month's last close read
    before the month is over) shows only at a cut inside a month whose
    verdict changes before it ends. Eight cuts missed one such leak in a
    test run; cutting at every session caught it."""
    full = to_series(_call(fn, data, params, extras))
    valid = full.dropna(how="all") if isinstance(full, pd.DataFrame) else full.dropna()
    if len(valid) < tail + 2:
        return {
            "ok": False,
            "reason": "fewer decisions than the audit needs",
            "cuts": 0,
            "mismatches": [],
        }
    last = len(valid) - 2
    if n_cuts <= 0 or n_cuts >= last - tail + 1:
        positions = np.arange(tail, last + 1)
    else:
        positions = np.unique(np.linspace(tail, last, num=n_cuts).astype(int))
    cuts = [valid.index[p] for p in positions]
    mismatches = []
    for cut in cuts:
        part_data = data.loc[:cut]
        part_extras = {k: v.loc[:cut] for k, v in extras.items()} if extras else extras
        part = to_series(_call(fn, part_data, params, part_extras))
        dates = full.loc[:cut].index[-tail:]
        a = full.reindex(dates).to_numpy(dtype=float)
        b = part.reindex(dates).to_numpy(dtype=float)
        same = (np.isnan(a) & np.isnan(b)) | (np.abs(a - b) <= tol * (1.0 + np.abs(a)))
        if not np.all(same):
            mismatches.append({"cut": str(cut.date()), "dates": [str(d.date()) for d in dates]})
    return {
        "ok": not mismatches,
        "cuts": len(cuts),
        "first_cut": str(cuts[0].date()),
        "last_cut": str(cuts[-1].date()),
        "mismatches": mismatches,
        "reason": ""
        if not mismatches
        else "decisions change when later data is removed (lookahead)",
    }


def audit_every_set(
    fn, data, param_sets: list[dict], extras: dict | None, to_series, n_cuts: int = 120
) -> dict:
    """The audit for EVERY parameter set: each set's metrics reach the
    scorecard (robustness, deflated Sharpe), so a lookahead in any one of
    them makes the whole run invalid, not only one in the first."""
    sets = [
        {
            "params": params,
            **causality_audit(fn, data, params, extras, n_cuts=n_cuts, to_series=to_series),
        }
        for params in param_sets
    ]
    return {"ok": all(s["ok"] for s in sets), "sets": sets}


# ---------------------------------------------------------------- one evaluation


def _null_metrics(decisions, bars, execution, cost_bps, cash_yield, shifts, start, halves):
    """Metrics of each shifted decision series on the full window and halves."""
    full, first, second = [], [], []
    window = decisions[start:]
    for k in shifts:
        shifted = decisions.copy()
        shifted[start:] = np.roll(window, int(k))
        ret, _ = apply_execution(shifted, bars, execution, cost_bps, cash_yield)
        ok = ~np.isnan(ret)
        ret_ok = ret[ok]
        full.append(metrics(ret_ok)["calmar"])
        first.append(metrics(ret_ok[:halves])["calmar"])
        second.append(metrics(ret_ok[halves:])["calmar"])
    return np.array(full), np.array(first), np.array(second)


def evaluate_asset(
    fn,
    bars: pd.DataFrame,
    params: dict,
    extras: dict | None,
    execution: str,
    cost_bps: float,
    cash_yield: float,
    n_null: int,
    seed: int,
    windows: list[dict],
    allow_short: bool = False,
    max_exposure: float = 1.0,
) -> dict:
    decisions = _as_decisions(
        _call(fn, bars, params, extras), bars.index, allow_short, max_exposure
    )
    first_valid = decisions.first_valid_index()
    if first_valid is None:
        return {"error": "the signal never decided"}
    # Hold the last decision through any later gap; nothing before warm-up.
    decided = decisions.loc[first_valid:].ffill()
    d = np.full(len(bars), np.nan)
    start = bars.index.get_loc(first_valid)
    d[start:] = decided.to_numpy()
    ret, held = apply_execution(d, bars, execution, cost_bps, cash_yield)
    ok = ~np.isnan(ret)
    ret_s = pd.Series(ret, index=bars.index)
    bh = pd.Series(np.where(ok, bars["close"].pct_change().to_numpy(), np.nan), index=bars.index)
    ret_ok, held_ok, bh_ok = ret[ok], held[ok], bh.to_numpy()[ok]
    halves = len(ret_ok) // 2
    strat_m = metrics(ret_ok, held_ok)
    bh_m = metrics(bh_ok, np.ones_like(bh_ok))
    constant = bool(np.nanmax(decided) - np.nanmin(decided) < 1e-12)
    out = {
        "window": [str(bars.index[ok][0].date()), str(bars.index[ok][-1].date())],
        "strategy": strat_m,
        "buy_and_hold": bh_m,
        "timing": "none" if constant else "present",
    }
    halves_out = {}
    for label, sl in (("first_half", slice(None, halves)), ("second_half", slice(halves, None))):
        halves_out[label] = {
            "strategy_calmar": metrics(ret_ok[sl])["calmar"],
            "buy_and_hold_calmar": metrics(bh_ok[sl])["calmar"],
        }
    if not constant:
        shifts = null_shifts(len(d) - start, n_null, seed)
        nfull, nfirst, nsecond = _null_metrics(
            d, bars, execution, cost_bps, cash_yield, shifts, start, halves
        )
        out["null"] = {
            "n": len(shifts),
            "calmar_median": float(np.median(nfull)) if len(nfull) else None,
            "calmar_p10": float(np.percentile(nfull, 10)) if len(nfull) else None,
            "calmar_p90": float(np.percentile(nfull, 90)) if len(nfull) else None,
        }
        out["null_pct_calmar"] = percentile_of(strat_m["calmar"], nfull)
        halves_out["first_half"]["null_pct_calmar"] = percentile_of(
            halves_out["first_half"]["strategy_calmar"], nfirst
        )
        halves_out["second_half"]["null_pct_calmar"] = percentile_of(
            halves_out["second_half"]["strategy_calmar"], nsecond
        )
        halves_out["first_half"]["null_calmar_median"] = (
            float(np.median(nfirst)) if len(nfirst) else None
        )
        halves_out["second_half"]["null_calmar_median"] = (
            float(np.median(nsecond)) if len(nsecond) else None
        )
    out["halves"] = halves_out
    rows = []
    for w in windows:
        s = window_return(ret_s, w["peak"], w["trough"])
        b = window_return(bh, w["peak"], w["trough"])
        if s is not None and b is not None:
            rows.append({**w, "strategy": s, "buy_and_hold": b, "excess": s - b})
    out["corrections"] = {
        "n": len(rows),
        "mean_excess": float(np.mean([r["excess"] for r in rows])) if rows else None,
        "improved": int(sum(r["excess"] > 0 for r in rows)),
        "worst_strategy": float(min(r["strategy"] for r in rows)) if rows else None,
        "worst_buy_and_hold": float(min(r["buy_and_hold"] for r in rows)) if rows else None,
        "windows": rows,
    }
    out["sharpe_daily"] = {
        "values": len(ret_ok),
        "mean": float(ret_ok.mean()) if len(ret_ok) else 0.0,
        "std": float(ret_ok.std(ddof=1)) if len(ret_ok) > 1 else 0.0,
        "skew": float(pd.Series(ret_ok).skew()) if len(ret_ok) > 2 else 0.0,
        "kurt": float(pd.Series(ret_ok).kurt() + 3.0) if len(ret_ok) > 3 else 3.0,
    }
    return out


def evaluate_allocator(
    fn,
    closes: pd.DataFrame,
    params: dict,
    extras: dict | None,
    execution: str,
    cost_bps: float,
    cash_yield: float,
    n_null: int,
    seed: int,
    windows: list[dict],
) -> dict:
    """One portfolio over the spread: weights decided at each close, held
    from the next close (next_close) or the same close (same_close)."""
    weights = _call(fn, closes, params, extras)
    if not isinstance(weights, pd.DataFrame):
        raise ValueError("an allocator returns a DataFrame of weights, one column per asset")
    weights = weights.reindex(index=closes.index, columns=closes.columns).astype(float)
    first_valid = weights.dropna(how="all").index.min()
    if pd.isna(first_valid):
        return {"error": "the allocator never decided"}
    start = closes.index.get_loc(first_valid)
    w = weights.to_numpy(copy=True)
    w[start:] = pd.DataFrame(w[start:]).ffill().fillna(0.0).to_numpy()
    rets = closes.pct_change().to_numpy()
    lag = 2 if execution == "next_close" else 1
    cash_daily = (1.0 + cash_yield) ** (1.0 / TRADING_DAYS) - 1.0

    def run(weights_matrix):
        held = np.full_like(weights_matrix, np.nan)
        held[lag:] = weights_matrix[:-lag]
        prev = np.full_like(held, np.nan)
        prev[1:] = held[:-1]
        turnover = np.nansum(np.abs(held - np.nan_to_num(prev)), axis=1)
        gross = np.nansum(held * np.nan_to_num(rets), axis=1)
        invested = np.nansum(held, axis=1)
        net = gross + cash_daily * np.clip(1.0 - invested, 0.0, None) - cost_bps / 1e4 * turnover
        valid = ~np.all(np.isnan(held), axis=1)
        return np.where(valid, net, np.nan), invested

    ret, invested = run(w)
    ok = ~np.isnan(ret)
    ok[: start + lag] = False
    ew = np.nanmean(np.nan_to_num(rets, nan=0.0), axis=1)
    ret_ok, ew_ok = ret[ok], ew[ok]
    halves = len(ret_ok) // 2
    strat_m = metrics(ret_ok, invested[ok])
    out = {
        "window": [str(closes.index[ok][0].date()), str(closes.index[ok][-1].date())],
        "strategy": strat_m,
        "buy_and_hold": metrics(ew_ok),
        "baseline": "equal weight across the spread, rebalanced daily, no costs",
        "timing": "present",
    }
    shifts = null_shifts(len(w) - start, n_null, seed)
    nfull, nfirst, nsecond = [], [], []
    for k in shifts:
        shifted = w.copy()
        shifted[start:] = np.roll(w[start:], int(k), axis=0)
        r, _ = run(shifted)
        r = r[ok]
        nfull.append(metrics(r)["calmar"])
        nfirst.append(metrics(r[:halves])["calmar"])
        nsecond.append(metrics(r[halves:])["calmar"])
    nfull, nfirst, nsecond = map(np.array, (nfull, nfirst, nsecond))
    out["null"] = {
        "n": len(shifts),
        "calmar_median": float(np.median(nfull)) if len(nfull) else None,
        "calmar_p10": float(np.percentile(nfull, 10)) if len(nfull) else None,
        "calmar_p90": float(np.percentile(nfull, 90)) if len(nfull) else None,
    }
    out["null_pct_calmar"] = percentile_of(strat_m["calmar"], nfull)
    out["halves"] = {
        "first_half": {
            "strategy_calmar": metrics(ret_ok[:halves])["calmar"],
            "buy_and_hold_calmar": metrics(ew_ok[:halves])["calmar"],
            "null_pct_calmar": percentile_of(metrics(ret_ok[:halves])["calmar"], nfirst),
            "null_calmar_median": float(np.median(nfirst)) if len(nfirst) else None,
        },
        "second_half": {
            "strategy_calmar": metrics(ret_ok[halves:])["calmar"],
            "buy_and_hold_calmar": metrics(ew_ok[halves:])["calmar"],
            "null_pct_calmar": percentile_of(metrics(ret_ok[halves:])["calmar"], nsecond),
            "null_calmar_median": float(np.median(nsecond)) if len(nsecond) else None,
        },
    }
    ret_s = pd.Series(np.where(ok, ret, np.nan), index=closes.index)
    ew_s = pd.Series(np.where(ok, ew, np.nan), index=closes.index)
    rows = []
    for win in windows:
        s = window_return(ret_s, win["peak"], win["trough"])
        b = window_return(ew_s, win["peak"], win["trough"])
        if s is not None and b is not None:
            rows.append({**win, "strategy": s, "buy_and_hold": b, "excess": s - b})
    out["corrections"] = {
        "n": len(rows),
        "mean_excess": float(np.mean([r["excess"] for r in rows])) if rows else None,
        "improved": int(sum(r["excess"] > 0 for r in rows)),
        "worst_strategy": float(min(r["strategy"] for r in rows)) if rows else None,
        "worst_buy_and_hold": float(min(r["buy_and_hold"] for r in rows)) if rows else None,
        "windows": rows,
    }
    out["sharpe_daily"] = {
        "values": len(ret_ok),
        "mean": float(ret_ok.mean()),
        "std": float(ret_ok.std(ddof=1)),
        "skew": float(pd.Series(ret_ok).skew()),
        "kurt": float(pd.Series(ret_ok).kurt() + 3.0),
    }
    return out


# ---------------------------------------------------------------- the scorecard


def _median(values) -> float | None:
    vals = [v for v in values if v is not None and not (isinstance(v, float) and math.isnan(v))]
    return float(np.median(vals)) if vals else None


def _skill(pcts) -> float | None:
    m = _median(pcts)
    return None if m is None else round(2.0 * m - 100.0, 1)


def _deflated(sets: list[dict], symbols: list[str]) -> float | None:
    """Median over assets of the primary parameter set's deflated Sharpe
    probability: N = parameter sets tried, V[SR] = the variance of that
    asset's Sharpe ratio across them (research/optimization/overfitting.py).
    One parameter set: PSR against zero."""
    try:
        from research.optimization.overfitting import deflated_sharpe, probabilistic_sharpe
    except Exception:
        return None
    out = []
    for sym in symbols:
        cells = [ps["assets"].get(sym) for ps in sets]
        if not cells[0] or "error" in cells[0]:
            continue
        stats = [c["sharpe_daily"] for c in cells if c and "error" not in c]
        stats = [s for s in stats if s["std"] > 0 and s["values"] > 2]
        if not stats or stats[0] is not cells[0]["sharpe_daily"]:
            continue
        srs = [s["mean"] / s["std"] for s in stats]
        s = stats[0]
        try:
            if len(srs) >= 2:
                variance = float(np.var(srs, ddof=1))
                out.append(
                    deflated_sharpe(srs[0], variance, len(srs), s["values"], s["skew"], s["kurt"])
                )
            else:
                out.append(probabilistic_sharpe(srs[0], 0.0, s["values"], s["skew"], s["kurt"]))
        except Exception:
            continue
    return _median(out)


def scorecard(metrics_doc: dict) -> dict:
    """The aggregate the tier is suggested from. Only in-scope assets with
    at least THRESHOLDS['min_years'] of history count; probes are reported."""
    t = THRESHOLDS
    mode = metrics_doc["mode"]
    causality_ok = all(a.get("ok", False) for a in metrics_doc.get("causality", {}).values())
    sets = metrics_doc["param_sets"]
    per_set = []
    for ps in sets:
        cells = {
            sym: cell
            for sym, cell in ps["assets"].items()
            if "error" not in cell
            and (mode == "allocator" or sym not in metrics_doc.get("probes", []))
        }
        core = {s: c for s, c in cells.items() if c["strategy"]["years"] >= t["min_years"]}
        pcts = [c.get("null_pct_calmar") for c in core.values()]
        timing = (
            "none" if core and all(c.get("timing") == "none" for c in core.values()) else "present"
        )
        if mode == "allocator":
            half_pcts = [
                c["halves"][h].get("null_pct_calmar")
                for c in core.values()
                for h in ("first_half", "second_half")
            ]
            breadth_base = half_pcts
        else:
            breadth_base = pcts
        valid = [p for p in breadth_base if p is not None and not math.isnan(p)]
        breadth = sum(p >= t["breadth_pct"] for p in valid) / len(valid) if valid else 0.0
        harm = sum(p <= t["harm_pct"] for p in valid) / len(valid) if valid else 0.0
        halves = [
            c["halves"][h]["strategy_calmar"]
            > (c["halves"][h].get("null_calmar_median") or float("inf"))
            for c in core.values()
            for h in ("first_half", "second_half")
            if c["halves"][h].get("null_calmar_median") is not None
        ]
        uplift = _median(
            c["strategy"]["calmar"] - c["null"]["calmar_median"]
            for c in core.values()
            if c.get("null") and c["null"].get("calmar_median") is not None
        )
        per_set.append(
            {
                "params": ps["params"],
                "n_core": len(core),
                "core_assets": sorted(core),
                "timing": timing,
                "skill_score": _skill(pcts),
                "median_null_pct_calmar": _median(pcts),
                "breadth": round(breadth, 3),
                "harm_breadth": round(harm, 3),
                "consistency": round(sum(halves) / len(halves), 3) if halves else None,
                "uplift_vs_null": uplift,
                "vs_buy_and_hold": {
                    "d_calmar": _median(
                        c["strategy"]["calmar"] - c["buy_and_hold"]["calmar"] for c in core.values()
                    ),
                    "d_cagr": _median(
                        c["strategy"]["cagr"] - c["buy_and_hold"]["cagr"] for c in core.values()
                    ),
                    "d_max_drawdown": _median(
                        c["strategy"]["max_drawdown"] - c["buy_and_hold"]["max_drawdown"]
                        for c in core.values()
                    ),
                },
                "corrections": {
                    "median_mean_excess": _median(
                        c["corrections"]["mean_excess"] for c in core.values()
                    ),
                    "improved": sum(c["corrections"]["improved"] for c in core.values()),
                    "windows": sum(c["corrections"]["n"] for c in core.values()),
                },
            }
        )
    per_set[0]["deflated_sharpe"] = _deflated(sets, per_set[0]["core_assets"])
    primary = dict(per_set[0])
    skills = [p["skill_score"] for p in per_set if p["skill_score"] is not None]
    primary["robust_min_skill"] = min(skills) if skills else None
    primary["param_sets"] = [
        {
            "params": p["params"],
            "skill_score": p["skill_score"],
            "breadth": p["breadth"],
            "causality_ok": all(
                audit["sets"][i]["ok"]
                for audit in metrics_doc.get("causality", {}).values()
                if i < len(audit.get("sets", []))
            ),
        }
        for i, p in enumerate(per_set)
    ]
    primary["causality_ok"] = causality_ok
    primary["mode"] = mode
    probes = {}
    if mode != "allocator":
        for sym in metrics_doc.get("probes", []):
            cell = sets[0]["assets"].get(sym)
            if cell and "error" not in cell:
                probes[sym] = {
                    "null_pct_calmar": cell.get("null_pct_calmar"),
                    "d_calmar_vs_buy_and_hold": cell["strategy"]["calmar"]
                    - cell["buy_and_hold"]["calmar"],
                    "years": cell["strategy"]["years"],
                }
    primary["probes"] = probes
    tier, reasons = suggest_tier(primary)
    primary["suggested_tier"] = tier
    primary["reasons"] = reasons
    primary["thresholds"] = THRESHOLDS
    return primary


def suggest_tier(card: dict) -> tuple[str, list[str]]:
    """The deterministic tier; the judge may move it one step, in writing."""
    t = THRESHOLDS
    if not card.get("causality_ok"):
        return "invalid", [
            "failed the causality audit: the decisions use data from after the decision"
        ]
    if card.get("n_core", 0) < t["min_core_assets"]:
        return "invalid", [
            f"only {card.get('n_core', 0)} in-scope asset(s) with {t['min_years']:g}+ years; "
            f"need {t['min_core_assets']}"
        ]
    if card.get("timing") == "none":
        return "negligible", [
            "constant exposure: no timing to evaluate; its effect is the exposure level alone"
        ]
    s = card.get("skill_score")
    if s is None:
        return "invalid", ["no null distribution could be built"]
    b, hb = card["breadth"], card["harm_breadth"]
    cons = card.get("consistency") or 0.0
    up = card.get("uplift_vs_null") or 0.0
    rob = card.get("robust_min_skill")
    rob = s if rob is None else rob
    corr = card["corrections"]["median_mean_excess"]
    corr_ok = corr is None or corr >= 0
    facts = [
        f"skill {s:+.0f} (median null percentile {card['median_null_pct_calmar']:.0f})",
        f"breadth {b:.0%}, harm breadth {hb:.0%}",
        f"consistency across halves {cons:.0%}",
        f"robust min skill across parameter sets {rob:+.0f}",
        "corrections: "
        + ("no window covered" if corr is None else f"median excess vs buy-and-hold {corr:+.2%}"),
    ]
    h = t["harmful"]
    if s <= h["skill"] or hb >= h["harm_breadth"]:
        return "harmful", facts
    for tier in ("decisive", "strong"):
        g = t[tier]
        if (
            s >= g["skill"]
            and b >= g["breadth"]
            and cons >= g["consistency"]
            and rob >= g["robust"]
            and up > 0
            and corr_ok
        ):
            return tier, facts
    if s >= t["moderate"]["skill"] and b >= t["moderate"]["breadth"]:
        return "moderate", facts
    if s >= t["marginal"]["skill"] or b >= t["marginal"]["breadth"]:
        return "marginal", facts
    return "negligible", facts


# ---------------------------------------------------------------- report


def _pct(x) -> str:
    return "—" if x is None else f"{x:+.1%}" if abs(x) < 10 else f"{x:+.0%}"


def _num(x, fmt="{:.2f}") -> str:
    return "—" if x is None or (isinstance(x, float) and math.isnan(x)) else fmt.format(x)


def render_report(run: dict, metrics_doc: dict, card: dict) -> str:
    lines = [
        f"# Isolated evaluation: {run['signal']}",
        "",
        f"*{run['date']} · mode {run['mode']} · execution {run['execution']} · costs {run['cost_bps']:g} bps "
        f"per unit turnover · cash yield {run['cash_yield']:.2%} · null: {run['n_null']} circular shifts "
        f"(seed {run['seed']}) · corrections from {run.get('windows_from') or '—'}*",
        "",
    ]
    if run["execution"] == "same_close":
        lines += ["> **same_close execution trades at the decision's own close: optimistic.**", ""]
    lines += [
        f"**Suggested tier: {card['suggested_tier']}** (the judge's verdict is final; see judge.md).",
        "",
        *[f"- {r}" for r in card["reasons"]],
        "",
        "| | |",
        "|---|---|",
        f"| Causality audit | {'pass' if card['causality_ok'] else 'FAIL'} |",
        f"| Core assets | {', '.join(card['core_assets']) or '—'} |",
        f"| Skill score | {_num(card['skill_score'], '{:+.0f}')} |",
        f"| Uplift vs null (median Calmar) | {_num(card['uplift_vs_null'], '{:+.3f}')} |",
        f"| vs buy-and-hold: ΔCalmar / ΔCAGR / ΔMaxDD | {_num(card['vs_buy_and_hold']['d_calmar'], '{:+.3f}')} / "
        f"{_pct(card['vs_buy_and_hold']['d_cagr'])} / {_pct(card['vs_buy_and_hold']['d_max_drawdown'])} |",
        f"| Corrections improved | {card['corrections']['improved']} of {card['corrections']['windows']} "
        f"(median mean excess {_pct(card['corrections']['median_mean_excess'])}) |",
        f"| Deflated Sharpe (median) | {_num(card['deflated_sharpe'])} |",
        "",
    ]
    for ps in metrics_doc["param_sets"]:
        lines += [
            f"## Parameters: {json.dumps(ps['params']) if ps['params'] else 'defaults'}",
            "",
            "| Asset | Window | Exposure | Changes/yr | CAGR | B&H CAGR | MaxDD | B&H MaxDD | Calmar | B&H | "
            "Null median | Null pct | Corrections (improved/n) |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
        ]
        for sym, c in ps["assets"].items():
            if "error" in c:
                lines.append(f"| {sym} | {c['error']} |" + " |" * 11)
                continue
            s, b = c["strategy"], c["buy_and_hold"]
            probe = " (probe)" if sym in metrics_doc.get("probes", []) else ""
            lines.append(
                f"| {sym}{probe} | {c['window'][0]}…{c['window'][1]} | {_num(s.get('exposure_mean'))} | "
                f"{_num(s.get('changes_per_year'), '{:.1f}')} | {_pct(s['cagr'])} | {_pct(b['cagr'])} | "
                f"{_pct(s['max_drawdown'])} | {_pct(b['max_drawdown'])} | {_num(s['calmar'])} | "
                f"{_num(b['calmar'])} | {_num((c.get('null') or {}).get('calmar_median'))} | "
                f"{_num(c.get('null_pct_calmar'), '{:.0f}')} | "
                f"{c['corrections']['improved']}/{c['corrections']['n']} |"
            )
        lines.append("")
    lines += [
        "## Data",
        "",
        *[f"- {sym}: {fp}" for sym, fp in run["data"].items()],
        "",
        "Hypothetical, isolated simulation of one rule; not the engine's grid, not a trading record.",
    ]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- CLI


def _git_commit() -> str | None:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=10,
        )
        return out.stdout.strip() or None
    except Exception:
        return None


def _load_assets(args) -> tuple[dict[str, pd.DataFrame], dict[str, str]]:
    frames, prints = {}, {}
    for sym in [*args.assets, *args.probes]:
        if args.warehouse:
            frames[sym] = load_warehouse(sym)
            prints[sym] = "warehouse"
            continue
        path = find_bars_file(Path(args.bars), sym)
        if path is None:
            raise FileNotFoundError(
                f"no bars for {sym} in {args.bars} (looked for {sym}.csv and yahoo_{file_key(sym)}.csv); "
                "fetch them first or ask the user where they are"
            )
        frames[sym] = load_bars_csv(path)
        f = frames[sym]
        prints[sym] = (
            f"{path.as_posix()} sha256:{fingerprint_file(path)} rows={len(f)} "
            f"{f.index[0].date()}..{f.index[-1].date()} cols={','.join(f.columns)}"
        )
    return frames, prints


def _load_extras(args) -> tuple[dict | None, dict]:
    if not args.extra:
        return None, {}
    lags = {}
    for item in args.extra_lag or []:
        k, _, v = item.partition("=")
        lags[k] = int(v)
    raw, prints = {}, {}
    for item in args.extra:
        name, _, path = item.partition("=")
        series = load_series_csv(Path(path))
        raw[name] = (series, lags.get(name, 0))
        prints[f"extra:{name}"] = (
            f"{path} sha256:{fingerprint_file(Path(path))} lag={lags.get(name, 0)} sessions"
        )
    return raw, prints


def _align_extras(raw: dict | None, index: pd.Index) -> dict | None:
    if raw is None:
        return None
    return {name: s.reindex(index, method="ffill").shift(lag) for name, (s, lag) in raw.items()}


def cmd_run(args) -> int:
    fn = resolve_callable(args.signal)
    frames, prints = _load_assets(args)
    raw_extras, extra_prints = _load_extras(args)
    prints.update(extra_prints)
    param_sets = [parse_params(p) for p in (args.params or [""])]
    windows = []
    if args.windows_from:
        ref = frames.get(args.windows_from)
        if ref is None:
            path = find_bars_file(Path(args.bars), args.windows_from) if args.bars else None
            ref = (
                load_bars_csv(path)
                if path
                else (load_warehouse(args.windows_from) if args.warehouse else None)
            )
        if ref is not None:
            windows = correction_windows(ref["close"], args.correction_depth)
    execution = args.execution
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = {
        "mode": args.mode,
        "probes": list(args.probes),
        "windows": windows,
        "param_sets": [],
        "causality": {},
    }

    if args.mode == "allocator":
        closes = pd.concat({s: f["close"] for s, f in frames.items()}, axis=1).dropna()
        extras = _align_extras(raw_extras, closes.index)
        if execution == "next_open":
            execution = "next_close"
        doc["causality"]["portfolio"] = audit_every_set(
            fn,
            closes,
            param_sets,
            extras,
            to_series=lambda o: o.reindex(closes.index).astype(float),
            n_cuts=args.audit_cuts,
        )
        for params in param_sets:
            cell = evaluate_allocator(
                fn,
                closes,
                params,
                extras,
                execution,
                args.cost_bps,
                args.cash_yield,
                args.null,
                args.seed,
                windows,
            )
            doc["param_sets"].append({"params": params, "assets": {"portfolio": cell}})
    else:
        for bars in frames.values():
            if execution == "next_open" and "open" not in bars:
                execution = "next_close"
        for sym, bars in frames.items():
            extras = _align_extras(raw_extras, bars.index)
            doc["causality"][sym] = audit_every_set(
                fn,
                bars,
                param_sets,
                extras,
                to_series=lambda o, b=bars: _as_decisions(
                    o, b.index, args.allow_short, args.max_exposure
                ),
                n_cuts=args.audit_cuts,
            )
        for params in param_sets:
            assets = {}
            for sym, bars in frames.items():
                extras = _align_extras(raw_extras, bars.index)
                try:
                    assets[sym] = evaluate_asset(
                        fn,
                        bars,
                        params,
                        extras,
                        execution,
                        args.cost_bps,
                        args.cash_yield,
                        args.null,
                        args.seed,
                        windows,
                        args.allow_short,
                        args.max_exposure,
                    )
                except Exception as exc:
                    assets[sym] = {"error": f"{type(exc).__name__}: {exc}"}
            doc["param_sets"].append({"params": params, "assets": assets})

    run = {
        "command": "python tools/algo_eval.py " + " ".join(args.argv),
        "signal": args.signal,
        "mode": args.mode,
        "assets": list(args.assets),
        "probes": list(args.probes),
        "param_sets": param_sets,
        "execution": execution,
        "cost_bps": args.cost_bps,
        "cash_yield": args.cash_yield,
        "n_null": args.null,
        "seed": args.seed,
        "windows_from": args.windows_from,
        "correction_depth": args.correction_depth,
        "data": prints,
        "commit": _git_commit(),
        "date": date.today().isoformat(),
    }
    card = scorecard(doc)
    (out_dir / "run.json").write_text(json.dumps(run, indent=1) + "\n", encoding="utf-8")
    (out_dir / "causality.json").write_text(
        json.dumps(doc["causality"], indent=1) + "\n", encoding="utf-8"
    )
    (out_dir / "metrics.json").write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
    (out_dir / "scorecard.json").write_text(json.dumps(card, indent=1) + "\n", encoding="utf-8")
    (out_dir / "report.md").write_text(render_report(run, doc, card), encoding="utf-8")
    print(f"suggested tier: {card['suggested_tier']}")
    for reason in card["reasons"]:
        print(f"  - {reason}")
    print(f"wrote {out_dir}/run.json, causality.json, metrics.json, scorecard.json, report.md")
    return 0


def cmd_audit(args) -> int:
    fn = resolve_callable(args.signal)
    frames, _ = _load_assets(args)
    raw_extras, _ = _load_extras(args)
    param_sets = [parse_params(p) for p in (args.params or [""])]
    ok = True
    for sym, bars in frames.items():
        extras = _align_extras(raw_extras, bars.index)
        result = audit_every_set(
            fn,
            bars,
            param_sets,
            extras,
            to_series=lambda o, b=bars: _as_decisions(o, b.index, True, 1e9),
            n_cuts=args.audit_cuts,
        )
        ok &= result["ok"]
        for audit in result["sets"]:
            label = json.dumps(audit["params"]) if audit["params"] else "defaults"
            print(
                f"{sym} {label}: {'pass' if audit['ok'] else 'FAIL'} "
                f"({audit['cuts']} cuts) {audit['reason']}"
            )
            for m in audit["mismatches"][:3]:
                print(f"    cut {m['cut']}: decisions differ on {m['dates'][0]}..{m['dates'][-1]}")
    return 0 if ok else 1


def cmd_score(args) -> int:
    folder = Path(args.folder)
    doc = json.loads((folder / "metrics.json").read_text(encoding="utf-8"))
    run = json.loads((folder / "run.json").read_text(encoding="utf-8"))
    card = scorecard(doc)
    (folder / "scorecard.json").write_text(json.dumps(card, indent=1) + "\n", encoding="utf-8")
    (folder / "report.md").write_text(render_report(run, doc, card), encoding="utf-8")
    print(f"suggested tier: {card['suggested_tier']}")
    return 0


def _add_common(p) -> None:
    p.add_argument("--signal", required=True, help="module:function or file.py:function")
    p.add_argument(
        "--assets", nargs="+", required=True, help="in-scope assets; they decide the tier"
    )
    p.add_argument(
        "--probes", nargs="*", default=[], help="out-of-scope compatibility probes (BTC-USD)"
    )
    p.add_argument(
        "--bars", default="data/external", help="directory of SYMBOL.csv or yahoo_<KEY>.csv"
    )
    p.add_argument("--warehouse", action="store_true", help="read bars from the warehouse instead")
    p.add_argument("--params", action="append", help="k=v,k=v; repeat for each parameter set")
    p.add_argument(
        "--audit-cuts",
        type=int,
        default=120,
        help="truncation points in the causality audit per asset and parameter set (0: every session)",
    )
    p.add_argument("--extra", action="append", help="NAME=path.csv, passed as extras[NAME]")
    p.add_argument(
        "--extra-lag", action="append", help="NAME=sessions to shift an extra (publication lag)"
    )


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p_run = sub.add_parser("run", help="evaluate and write the artifacts")
    _add_common(p_run)
    p_run.add_argument("--mode", choices=("exposure", "allocator"), default="exposure")
    p_run.add_argument("--out", required=True, help="docs/algorithms/evals/<slug>")
    p_run.add_argument("--execution", choices=EXECUTIONS, default="next_open")
    p_run.add_argument("--cost-bps", type=float, default=5.0, help="per unit of turnover")
    p_run.add_argument(
        "--cash-yield", type=float, default=0.0, help="annual yield on uninvested cash"
    )
    p_run.add_argument("--null", type=int, default=200, help="circular shifts in the null")
    p_run.add_argument("--seed", type=int, default=7)
    p_run.add_argument("--windows-from", default="QQQ", help="reference for correction windows")
    p_run.add_argument("--correction-depth", type=float, default=0.10)
    p_run.add_argument("--allow-short", action="store_true")
    p_run.add_argument(
        "--max-exposure", type=float, default=1.0, help="cap; >1 for a sizer's multiplier"
    )
    p_audit = sub.add_parser("audit", help="the causality audit alone")
    _add_common(p_audit)
    p_score = sub.add_parser(
        "score", help="recompute scorecard.json and report.md from metrics.json"
    )
    p_score.add_argument("folder")
    argv = list(sys.argv[1:] if argv is None else argv)
    args = parser.parse_args(argv)
    args.argv = argv
    if args.command == "run":
        return cmd_run(args)
    if args.command == "audit":
        return cmd_audit(args)
    return cmd_score(args)


if __name__ == "__main__":
    raise SystemExit(main())
