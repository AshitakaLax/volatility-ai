#!/usr/bin/env python
"""
Daily inputs the market-state screens read as --extra series
(docs/research/market-state-signals.md), derived from the warehouse's
minute bars: QQQ's regular-session open/high/low/close/volume, QQQ's and
SPY's 5-minute measures (realized variance, quarticity, bipower
variation, jump variation, the sum of cubed returns, the return count,
the closing five minutes' return and volume), and the QQQ-on-SPY
realized-semibeta sums.

    python tools/build_market_state_inputs.py [--out data/derived/market_state]

Each series is one `date,close` file, the shape tools/algo_eval.py reads
as an extra. Every value dated D is computed from D's own bars only (one
session's 5-minute returns), so the files carry no rolling state: the
screens' rolling windows and thresholds are computed in their adapters,
where the causality audit truncates them. Nothing is fetched; the
directory is under data/, which git ignores.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

DEFAULT_OUT = _REPO_ROOT / "data" / "derived" / "market_state"


def write(series, path: Path) -> None:
    frame = series.dropna().rename("close").to_frame()
    frame.index = frame.index.strftime("%Y-%m-%d")
    frame.index.name = "date"
    frame.to_csv(path, float_format="%.10g")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)

    from engine.warehouse.bars import load_frame
    from research.strategies import market_state_signals as ms

    args.out.mkdir(parents=True, exist_ok=True)
    minutes = {s: load_frame(s) for s in ("QQQ", "SPY")}
    for symbol, bars in minutes.items():
        if bars.empty:
            raise SystemExit(f"no warehouse bars for {symbol}")
    session = ms.session_ohlcv(minutes["QQQ"])
    for col in ("open", "high", "low", "close", "volume"):
        write(session[col], args.out / f"qqq_{col}.csv")
    for symbol in ("QQQ", "SPY"):
        measures = ms.intraday_measures(minutes[symbol])
        for col in ("n", "rv", "rq", "bv", "jv", "s3", "moc_ret", "moc_vol"):
            write(measures[col], args.out / f"{symbol.lower()}_{col}.csv")
    sums = ms.semibeta_sums(minutes["QQQ"], minutes["SPY"])
    for col in ("nn", "mn", "m2"):
        write(sums[col], args.out / f"qqq_spy_{col}.csv")

    # QQQ's daily volume from the Yahoo file (its close is passed directly),
    # and the public-news sessions D28 reads: FOMC decisions and mega-cap
    # earnings reactions, from the engine's calendars, from their start.
    import pandas as pd

    from engine.data.earnings_calendar import EARNINGS_REACTION_DATES
    from engine.data.fomc_calendar import FOMC_DECISION_DATES

    yahoo = pd.read_csv(_REPO_ROOT / "data" / "external" / "yahoo_QQQ.csv")
    days = pd.to_datetime(yahoo["timestamp"], utc=True).dt.tz_convert("America/New_York")
    days = pd.DatetimeIndex(days.dt.tz_localize(None).dt.normalize())
    write(pd.Series(yahoo["volume"].to_numpy(float), index=days), args.out / "qqq_yvolume.csv")
    news = {pd.Timestamp(d) for d in FOMC_DECISION_DATES} | {
        pd.Timestamp(d) for d in EARNINGS_REACTION_DATES
    }
    since = days[days >= pd.Timestamp("2016-01-04")]
    write(
        pd.Series([1.0 if d in news else 0.0 for d in since], index=since),
        args.out / "news.csv",
    )
    print(f"wrote {len(list(args.out.glob('*.csv')))} series to {args.out}")
    print(f"QQQ sessions {session.index[0].date()} .. {session.index[-1].date()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
