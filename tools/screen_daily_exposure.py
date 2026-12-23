"""
The fast daily screen behind Ultimate-Blend (docs/research/ultimate-blend.md):
hundreds of daily exposure targets over 1999-2026 in seconds, then whether
the one chosen is skill, luck or selection. A SCREEN, never a result: what it
likes goes to the real engine (tools/probe_ultimate_blend.py).

A target decided at a session's close is reached at the next session's
sixtieth minute and marked at closes, 3 bps a side. On ultimate_ursp's
settings it lands within a point of the engine's own run.

  --stage screen     every component and combination, by era
  --stage selection  the blend against all of them: deflated Sharpe, PBO by
                     combinatorial splits, and a block bootstrap of ten years
  --stage skill      each timing signal against shifted copies of itself, the
                     gate kept real, on simulated 3x funds of eight indices
  --stage third      whether any of 17 outside or price signals earns a place
                     beside the two: accepted only if it beats 95% of its own
                     shifted copies in both eras and improves the whole

skill has only closes and volume before the ETFs' minutes, so it uses a
close-only form of the rule: up-moves for PLUS_DM, on-balance volume for the
accumulation line, close-to-close volatility for NATR. Its settings are the
strategy's; nothing was fitted to those indices.

    .venv/bin/python tools/screen_daily_exposure.py --stage screen selection skill
"""

from __future__ import annotations

import argparse
import itertools
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO_ROOT))

YEAR = 252
FROM = "2000-04-01"  # a year of warm-up after the fund's first session
ERAS = {
    "2000-15": ("2000-04-01", "2015-12-31"),
    "2016-26": ("2016-01-04", None),
    "all": (FROM, None),
}
GATES = ((0.25, 0.5), (0.3, 0.6), (0.35, 0.55))
# (series, windows): simulated at 3x; no study here used them.
INDICES = {
    "yahoo_NDX": (("1987-01-01", "1999-02-28"), ("1999-03-10", "2015-12-31"), ("2016-01-04", None)),
    "yahoo_GSPC": (
        ("1985-01-01", "1998-12-31"),
        ("1999-03-10", "2015-12-31"),
        ("2016-01-04", None),
    ),
    "yahoo_RUT": (("1988-12-01", "1998-12-31"), ("1999-03-10", "2015-12-31"), ("2016-01-04", None)),
    "yahoo_DJI": (("1993-03-01", "1998-12-31"), ("1999-03-10", "2015-12-31"), ("2016-01-04", None)),
    "yahoo_XLK": (("2000-04-01", "2015-12-31"), ("2016-01-04", None)),
    "yahoo_XLF": (("2000-04-01", "2015-12-31"), ("2016-01-04", None)),
    "yahoo_SMH": (("2001-09-01", "2015-12-31"), ("2016-01-04", None)),
    "yahoo_EFA": (("2002-12-01", "2015-12-31"), ("2016-01-04", None)),
}


def mean(parts):
    parts = list(parts)
    return sum(p.astype(float) for p in parts) / len(parts)


# ------------------------------------------------------------- the signals


def panel() -> pd.DataFrame:
    """TQQQ27's sessions, with the price at the sixtieth minute."""
    from tools import probe_ultimate_blend as study

    bars = study.frame(study.FUND)
    local = bars.index.tz_convert(study.runner.TZ)
    late = bars[local.hour * 60 + local.minute >= 630]
    days = late.index.tz_convert(study.runner.TZ).tz_localize(None).normalize()
    out = study.daily(bars)
    return out.assign(entry=late["open"].groupby(days).first()).fillna({"entry": out["close"]})


def natr(p: pd.DataFrame, period: int) -> pd.Series:
    prev = p["close"].shift(1)
    spans = [p["high"] - p["low"], (p["high"] - prev).abs(), (p["low"] - prev).abs()]
    true_range = pd.concat(spans, axis=1).max(axis=1)
    return true_range.ewm(alpha=1 / period, adjust=False, min_periods=period).mean() / p["close"]


def calmness(volatility, lookbacks=(120, 250)) -> pd.Series:
    """1 minus each volatility series' percentile rank, averaged."""
    return mean(1 - v.rolling(n).rank(pct=True) for v in volatility for n in lookbacks)


def gate(close: pd.Series, slopes=GATES, window: int = 250) -> pd.Series:
    under = 1 - close / close.rolling(window, min_periods=20).max()
    return mean(((full - under) / (full - start)).clip(0, 1) for start, full in slopes)


def votes(p: pd.DataFrame) -> pd.Series:
    from research.strategies.ultimate_rsp_sizing import RspTimingSignal

    signal, seen = RspTimingSignal(), []
    for ts, row in p.iterrows():
        signal.observe(ts, row["high"], row["low"], row["close"], row["volume"])
        seen.append(signal.target)
    return pd.Series(seen, index=p.index, dtype=float).shift(-1)


def configurations(p: pd.DataFrame) -> dict[str, pd.Series]:
    """Everything screened: six components, their equal-weight combinations
    and multiples, a calm switch at every lookback, and the blend's forms."""
    close = p["close"]
    returns = close.pct_change()
    vol = mean(returns.rolling(n).std() * math.sqrt(YEAR) for n in (10, 20, 60))
    trend = mean(close > close.rolling(n).mean() for n in (50, 100, 150, 200, 250))
    momentum = mean(close > close.shift(n) for n in (21, 63, 126, 189, 252))
    ranges = {n: natr(p, n) for n in (10, 14, 20)}
    switch = mean(
        ranges[n] < ranges[n].rolling(lb).median() for n in (10, 14, 20) for lb in (100, 250)
    )
    vote, g = votes(p), gate(close)
    calm = calmness([ranges[10], ranges[20]])

    def capped(level):
        return (level / vol).clip(0, 1)

    out = {"votes": vote, "calm": calm, "trend": trend, "momentum": momentum, "switch": switch}
    out |= {f"volatility target {t}": capped(t) for t in (0.3, 0.4, 0.5, 0.6)}
    pieces = {
        "V": vote * g,
        "N": switch * g,
        "G": g * capped(0.4),
        "M": momentum * capped(0.4),
        "T": (close > close.rolling(200).mean()) * capped(0.5),
        "S": trend * capped(0.6),
    }
    for size in range(1, len(pieces) + 1):
        for names in itertools.combinations(pieces, size):
            combined = mean(pieces[n] for n in names)
            for multiple in (1.0, 1.5, 2.0):
                out[f"{'+'.join(names)} x{multiple:g}"] = (multiple * combined).clip(0, 1)
    for period, series in ranges.items():
        for lookback in (40, 60, 80, 100, 120, 150, 200, 250, 350):
            out[f"calm switch {period}/{lookback}"] = (
                series < series.rolling(lookback).median()
            ).astype(float) * g
    for scale in (0.5, 0.75, 1.0, 1.5):
        out[f"blend x{scale:g}"] = (scale * (vote + calm)).clip(0, 1) * g
    return out


# ------------------------------------------------------------ the simulator


def equity_curves(targets: pd.DataFrame, p: pd.DataFrame, band=0.10, cost=3e-4) -> pd.DataFrame:
    """Every column at once: each reaches the target of the close before."""
    want = targets.shift(1).loc[FROM:].fillna(0.0)
    entry, close = (p[k].loc[FROM:].to_numpy(float) for k in ("entry", "close"))
    plan = want.to_numpy()
    shares, cash = np.zeros(plan.shape[1]), np.ones(plan.shape[1])
    out = np.empty(plan.shape)
    for t in range(len(plan)):
        equity = cash + shares * entry[t]
        gap = plan[t] - shares * entry[t] / equity
        moves = (np.abs(gap) > band) | ((plan[t] <= 1e-9) & (shares > 0))
        dollars = np.minimum(np.where(moves, gap * equity, 0.0), cash * (1 - cost))
        shares = shares + dollars / entry[t]
        cash = cash - dollars - np.abs(dollars) * cost
        out[t] = cash + shares * close[t]
    return pd.DataFrame(out, index=want.index, columns=targets.columns)


def scores(curves: pd.DataFrame) -> pd.DataFrame:
    years = (curves.index[-1] - curves.index[0]).days / 365.25
    cagr = (curves.iloc[-1] / curves.iloc[0]) ** (1 / years) - 1
    drawdown = (1 - curves / curves.cummax()).max()
    r = curves.pct_change().iloc[1:]
    return pd.DataFrame(
        {
            "cagr": 100 * cagr,
            "max_dd": 100 * drawdown,
            "calmar": cagr / drawdown,
            "sharpe": r.mean() / r.std() * math.sqrt(YEAR),
        }
    )


# --------------------------------------------------------------- the stages


def screen(curves: pd.DataFrame) -> str:
    tables = {era: scores(curves.loc[a:b]) for era, (a, b) in ERAS.items()}
    table = pd.concat(tables, axis=1).sort_values(("all", "calmar"), ascending=False)
    return table.round(2).to_string()


def selection(curves: pd.DataFrame, chosen: str = "blend x1") -> str:
    from scipy.stats import kurtosis, norm, skew

    r = curves.pct_change().iloc[1:]
    sharpe, n, trials = r.mean() / r.std(), len(r), r.shape[1]
    euler = 0.5772156649
    luck = sharpe.std() * (
        (1 - euler) * norm.ppf(1 - 1 / trials) + euler * norm.ppf(1 - 1 / (trials * math.e))
    )
    s, tail = sharpe[chosen], kurtosis(r[chosen], fisher=False)
    spread = math.sqrt(1 - skew(r[chosen]) * s + (tail - 1) / 4 * s * s)
    deflated = norm.cdf((s - luck) * math.sqrt(n - 1) / spread)

    # PBO: sixteen blocks, every way to split them in half.
    blocks = np.array_split(r.to_numpy(), 16)
    sums = np.array([b.sum(0) for b in blocks])
    squares = np.array([(b**2).sum(0) for b in blocks])
    sizes = np.array([len(b) for b in blocks])

    def of(which):
        mu = sums[which].sum(0) / sizes[which].sum()
        return mu / np.sqrt(squares[which].sum(0) / sizes[which].sum() - mu**2)

    mine, best_rank, chosen_rank = list(r.columns).index(chosen), [], []
    for inside in itertools.combinations(range(16), 8):
        outside = [b for b in range(16) if b not in inside]
        later = of(outside)
        best_rank.append((later < later[of(list(inside)).argmax()]).mean())
        chosen_rank.append((later < later[mine]).mean())

    # Ten years redrawn from its own sixty-session blocks.
    rng, daily, ten = np.random.default_rng(1), r[chosen].to_numpy(), []
    for _ in range(4000):
        starts = rng.integers(0, n - 60, 43)
        path = np.cumprod(1 + np.concatenate([daily[a : a + 60] for a in starts])[: 10 * YEAR])
        ten.append((path[-1] ** 0.1 - 1, (1 - path / np.maximum.accumulate(path)).max()))
    cagr, drawdown = 100 * np.array(ten).T
    return "\n".join(
        [
            f"{chosen}: Sharpe {s * math.sqrt(YEAR):.2f}, {trials} configurations screened",
            f"deflated Sharpe {deflated:.3f} (luck alone: {luck * math.sqrt(YEAR):.2f})",
            f"PBO of picking the best {np.mean(np.array(best_rank) < 0.5):.2f}; {chosen}'s rank "
            f"out of sample: median {np.median(chosen_rank):.2f}, tenth percentile "
            f"{np.quantile(chosen_rank, 0.1):.2f}, over {len(chosen_rank)} splits",
            "ten years, bootstrapped: CAGR {:.0f}% / {:.0f}% / {:.0f}% (5th, median, 95th), "
            "median worst drawdown {:.0f}%".format(
                *np.quantile(cagr, [0.05, 0.5, 0.95]), np.median(drawdown)
            ),
        ]
    )


def _external(series: str) -> pd.DataFrame:
    import duckdb

    from engine.warehouse.bars import warehouse_root

    path = warehouse_root() / "external" / "*" / f"series_key={series}" / "*.parquet"
    rows = duckdb.sql(f"SELECT timestamp, close, volume FROM '{path}' ORDER BY 1").df()
    days = pd.to_datetime(rows["timestamp"], utc=True).dt.tz_convert("America/New_York")
    rows.index = pd.DatetimeIndex(days.dt.tz_localize(None).dt.normalize())
    return rows[~rows.index.duplicated(keep="last")][["close", "volume"]].dropna(subset="close")


def _close_only(series: str):
    """(3x fund's returns, votes, calm, gate) of an index, from closes."""
    bars = _external(series)
    bills = _external("fred_DGS3MO")["close"].reindex(bars.index, method="ffill").shift(1).bfill()
    # build_stqqq's costs: the expense ratio, two times the bill rate, a spread.
    carry = (2 * bills / 100 + 0.0084 + 0.0148) / YEAR
    fund = (1 + (3 * bars["close"].pct_change().fillna(0) - carry).clip(lower=-0.95)).cumprod()
    move = fund.diff().fillna(0)

    def below(values, lookback):
        return values < values.rolling(lookback, min_periods=lookback).median()

    rises = move.clip(lower=0)
    advance = [rises.ewm(alpha=1 / n, adjust=False).mean() for n in (14, 21, 42)]
    balance = (np.sign(move) * bars["volume"].fillna(0)).cumsum()
    flow = [
        balance.ewm(span=fast, adjust=False).mean() - balance.ewm(span=slow, adjust=False).mean()
        for fast, slow in ((3, 10), (5, 20), (10, 40))
    ]
    vote = mean(mean(below(v, n) for v in part for n in (100, 250)) for part in (advance, flow))
    returns = fund.pct_change().fillna(0)
    calm = calmness([returns.rolling(n).std() for n in (10, 20)])
    return returns, vote, calm.fillna(0), gate(fund)


def _run(returns: np.ndarray, plans: np.ndarray, band=0.10, cost=5e-4) -> np.ndarray:
    equity, held = np.ones(plans.shape[1]), np.zeros(plans.shape[1])
    out = np.empty(plans.shape)
    for t, r in enumerate(returns):
        growth = 1 + held * r
        equity, held = equity * growth, held * (1 + r) / growth
        gap = np.abs(plans[t] - held)
        moves = (gap > band) | ((plans[t] <= 1e-9) & (held > 1e-9))
        equity = equity * np.where(moves, 1 - gap * cost, 1.0)
        held = np.where(moves, plans[t], held)
        out[t] = equity
    return out


def skill(copies: int = 400) -> str:
    rows, absolute = [], []
    for series, windows in INDICES.items():
        returns, vote, calm, g = _close_only(series)
        for start, end in windows:
            inside = returns.loc[start:end].index
            r = returns.loc[inside].to_numpy()
            v, c, slope = (x.shift(1).fillna(0).loc[inside].to_numpy() for x in (vote, calm, g))
            offsets = np.random.default_rng(7).integers(60, len(r) - 60, copies)

            def shifted(x, offsets=offsets):
                return np.column_stack([x, *(np.roll(x, k) for k in offsets)])

            held = np.clip(v + c, 0, 1).mean()
            both = np.clip(v + c, 0, 1) * slope
            pair = pd.DataFrame(_run(r, np.column_stack([both, np.ones(len(r))])), index=inside)
            for name, own in zip(
                ("the rule", "holding"), scores(pair).to_dict("records"), strict=True
            ):
                absolute.append({"fund": series, "from": start[:4], "book": name, **own})
            for signal, plans in {
                "votes": shifted(v) * slope[:, None],
                "calm": shifted(c) * slope[:, None],
                "both": np.clip(shifted(v) + shifted(c), 0, 1) * slope[:, None],
                "gate alone": shifted(slope) * held,
            }.items():
                table = scores(pd.DataFrame(_run(r, plans), index=inside))
                rank = {k: (table[k][1:] < table[k][0]).mean() for k in ("sharpe", "calmar")}
                rows.append({"fund": series, "from": start[:4], "signal": signal, **rank})
    table = pd.DataFrame(rows)
    summary = table.groupby("signal")[["sharpe", "calmar"]].mean()
    summary["above the median copy"] = table.groupby("signal")["sharpe"].agg(
        lambda x: f"{(x > 0.5).sum()} of {len(x)}"
    )
    detail = table.pivot(index=["fund", "from"], columns="signal", values="sharpe")
    books = pd.DataFrame(absolute).pivot(
        index=["fund", "from"], columns="book", values=["cagr", "max_dd", "sharpe"]
    )
    return "\n\n".join(
        [
            summary.round(2).to_string(),
            "rank on Sharpe",
            detail.round(2).to_string(),
            "the rule against holding the simulated 3x fund",
            books.round(2).to_string(),
        ]
    )


def _candidates(p: pd.DataFrame) -> dict:
    """The third-signal test's 17, each in [0, 1] and turned the way its
    reasoning says before any was measured. Series published after the close
    are lagged by the sessions their publisher takes."""
    close, days = p["close"], p.index

    def series(key: str, lag: int = 0) -> pd.Series:
        raw = _external(key)["close"]
        return raw.reindex(days.union(raw.index)).ffill().reindex(days).shift(lag)

    def rank(values: pd.Series) -> pd.Series:
        return values.rolling(250, min_periods=120).rank(pct=True)

    def relative(one: str, other: str) -> pd.Series:
        return rank((series(one) / series(other)).pct_change(20))

    move = close.diff()
    up, down = (m.clip(lower=0).ewm(alpha=0.5, adjust=False).mean() for m in (move, -move))
    month = pd.Series(days.to_period("M"), index=days)
    place = month.groupby(month.to_numpy())
    turn = (place.cumcount() < 3) | (place.cumcount(ascending=False) == 0)
    vix = series("cboe_VIX")
    return {
        "VIX term structure": rank(series("cboe_VIX3M") / vix),
        "VIX high": rank(vix),
        "VIX receding": vix < vix.rolling(10).mean(),
        "low skew": 1 - rank(series("cboe_SKEW")),
        "credit tightening": 1 - rank(series("fred_BAA10Y", 1).diff(20)),
        "high yield tightening": 1 - rank(series("fred_BAMLH0A0HYM2", 1).diff(20)),
        "conditions easing": 1 - rank(series("fred_NFCI", 5).diff(65)),
        "low policy uncertainty": 1 - rank(series("fred_USEPUINDXD", 2).rolling(5).mean()),
        "news sentiment": rank(series("frbsf_NEWS_SENTIMENT", 5)),
        "yields falling": 1 - rank(series("fred_DGS10", 1).diff(20)),
        "dollar falling": 1 - rank(series("yahoo_DXY").pct_change(20)),
        "gold falling": 1 - rank(series("yahoo_GLD").pct_change(20)),
        "semis leading": relative("yahoo_SOX", "yahoo_NDX"),
        "small caps leading": relative("yahoo_RUT", "yahoo_GSPC"),
        # Tomorrow's place in the month is known tonight.
        "turn of the month": turn.astype(float).shift(-1),
        "dip (RSI 2)": ((80 - 100 * up / (up + down)) / 60).clip(0, 1),
        "momentum": mean(close > close.shift(n) for n in (21, 63, 126, 189, 252)),
    }


def third(copies: int = 400) -> str:
    p = panel()
    two = votes(p).fillna(0) + calmness([natr(p, 10), natr(p, 20)]).fillna(0)
    slope = gate(p["close"]).fillna(0)
    base = equity_curves(pd.DataFrame({"blend": two.clip(0, 1) * slope}), p)
    eras = ("2000-15", "2016-26")
    rows = []
    for name, raw in _candidates(p).items():
        signal = raw.astype(float).fillna(0.5).to_numpy()  # neutral until it exists
        offsets = np.random.default_rng(3).integers(60, len(signal) - 60, copies)
        plans = np.column_stack([signal, *(np.roll(signal, k) for k in offsets)])
        held = (2 / 3 * (two.to_numpy()[:, None] + plans)).clip(0, 1) * slope.to_numpy()[:, None]
        curves = equity_curves(pd.DataFrame(held, index=p.index), p)
        row = {"signal": name, "from": str(raw.astype(float).first_valid_index())[:7]}
        for era in eras:
            start, end = ERAS[era]
            sharpe = scores(curves.loc[start:end])["sharpe"]
            row[f"rank {era}"] = (sharpe.iloc[1:] < sharpe.iloc[0]).mean()
        rows.append(row | scores(curves[[0]]).iloc[0].to_dict())
    table, blend = pd.DataFrame(rows), scores(base).iloc[0]
    table["accepted"] = (table[[f"rank {e}" for e in eras]] >= 0.95).all(axis=1) & (
        table["sharpe"] > blend["sharpe"]
    )
    note = ", ".join(f"{k} {v:.2f}" for k, v in blend.items())
    return f"the blend: {note}\n\n{table.round(2).to_string(index=False)}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--stage", nargs="+", choices=("screen", "selection", "skill", "third"), required=True
    )
    args = parser.parse_args(argv)
    curves = None
    if {"screen", "selection"} & set(args.stage):
        p = panel()
        curves = equity_curves(pd.DataFrame(configurations(p)), p)
    tables = {
        "screen": lambda: screen(curves),
        "selection": lambda: selection(curves),
        "skill": skill,
        "third": third,
    }
    for stage in args.stage:
        print(f"## {stage}\n\n{tables[stage]()}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
