"""Backfill the morning forecast service's reports for past sessions.

Runs research/forecast_generator.generate() -- the production path, Chronos-2
zero-shot -- for each session in [--from, --to] at 08:00 ET, from daily
histories fetched ONCE (a cached MarketSource), so each report sees only the
bars strictly before its session (generate() cuts them). The pre-market
snapshot is display-only and has no past data: it is marked unavailable.
tools/probe_daily_harvest.py reads the result (--chronos OUT) as the reports a
deployment would have read from the forecast database; docs/research/
daily-harvest.md ("The forecaster's record") scores them.

    python tools/backfill_chronos_reports.py fetch OUT
    python tools/backfill_chronos_reports.py run   OUT --from 2017-01-03 --to 2026-11-27 --part i/n

Writes OUT/daily.pkl (fetch: Yahoo daily histories of the profile's inputs)
and OUT/reports/<session>.json (run: {session, ok, tomorrow, report}, or
{session, ok: false, error}), one file a session, skipping existing ones.

Chronos-2 and torch live in the forecast image (requirements-dl.txt), so run
it there, the model read from the forecast service's cache, read-only, and
OUT a host directory (2,490 sessions took about 3.5 hours as six parts of
four threads each):

    docker run --rm --user 1000:1000 -e HOME=/tmp -v OUT:/out \
        -v $PWD/tools/backfill_chronos_reports.py:/backfill.py:ro \
        -v volatility-ai_hf_cache:/app/hf-cache:ro --entrypoint python \
        volatility-ai:forecast /backfill.py fetch /out
    for i in 0 1 2 3 4 5; do docker run -d --rm --name vai-backfill-$i --user 1000:1000 \
        -e HOME=/tmp -e BACKFILL_THREADS=4 --cpus 4 --cpu-shares 256 --memory 5g -v OUT:/out \
        -v $PWD/tools/backfill_chronos_reports.py:/backfill.py:ro \
        -v volatility-ai_hf_cache:/app/hf-cache:ro --entrypoint python \
        volatility-ai:forecast /backfill.py run /out --part $i/6; done

Reports from generator v2 on (prompt_version "forecast-generator-v2") carry
the FOMC / megacap-earnings factor (research/forecast_generator/events.py);
the 2,490 scored in docs/research/daily-harvest.md are v1. A run skips the
sessions OUT already holds, so give a v2 backfill an OUT of its own rather
than mixing the two.

A backfill is not quite the live service: Chronos-2 may have seen these years
in pre-training (its record here is in-sample to the model, not to this
repo), the Yahoo histories are today's (adjusted), and no report has the
morning's pre-market snapshot.
"""

from __future__ import annotations

import argparse
import json
import pickle
import sys
import time
from datetime import UTC, date, datetime
from datetime import time as dtime
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
TICKERS = ["TQQQ", "QQQ", "SPY", "^VIX", "^VXN", "NQ=F", "^TNX", "DX-Y.NYB", "CL=F"]


class Cached:
    """A MarketSource serving histories fetched once; no minutes, no Cboe."""

    def __init__(self, daily: dict):
        self._daily = daily

    def daily(self, ticker):
        from research.forecast_generator.market_data import MarketDataUnavailable

        if ticker not in self._daily:
            raise MarketDataUnavailable(f"{ticker} not cached")
        return self._daily[ticker]

    def minutes(self, ticker):
        from research.forecast_generator.market_data import MarketDataUnavailable

        raise MarketDataUnavailable("no past pre-market data in a backfill")

    def cboe(self, symbol):
        from research.forecast_generator.market_data import MarketDataUnavailable

        raise MarketDataUnavailable("no Cboe closes in a backfill")


def fetch(out: Path) -> None:
    from research.forecast_generator.generator import profile_for
    from research.forecast_generator.market_data import MarketData

    data = MarketData()
    prof = profile_for("TQQQ")
    tickers = list(
        dict.fromkeys(
            [*TICKERS, str(prof["underlying"]), str(prof["futures"]), str(prof["volatility"])]
        )
    )
    daily = {}
    for t in tickers:
        try:
            daily[t] = data.daily(t)
            print(t, len(daily[t]), daily[t].index[0], daily[t].index[-1], flush=True)
        except Exception as exc:
            print(t, "FAILED", exc, flush=True)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "daily.pkl", "wb") as f:
        pickle.dump(daily, f)


def run(out: Path, start: date, end: date, part: str) -> None:
    import torch

    from engine.core.trading_calendar import is_session, next_session
    from research.forecast_generator import generator, model

    i, n = (int(x) for x in part.split("/"))
    torch.set_num_threads(int(__import__("os").environ.get("BACKFILL_THREADS", "4")))
    with open(out / "daily.pkl", "rb") as f:
        daily = pickle.load(f)
    source = Cached(daily)
    pipeline = model._pipeline()
    sessions = []
    d = start if is_session(start) else next_session(start)
    while d <= end:
        sessions.append(d)
        d = next_session(d)
    mine = sessions[i::n]
    (out / "reports").mkdir(parents=True, exist_ok=True)
    done = 0
    t0 = time.time()
    for s in mine:
        path = out / "reports" / f"{s.isoformat()}.json"
        if path.exists():
            continue
        now = datetime.combine(s, dtime(8, 0), tzinfo=ET).astimezone(UTC)
        try:
            made = generator.generate(
                "TQQQ", "chronos", now=now, data=source, pipeline=pipeline, simulations=2000
            )
            report = made.report if hasattr(made, "report") else made.to_dict().get("report")
            horizons = report.get("horizons") or report.get("forecast_horizons") or {}
            tomorrow = horizons.get("tomorrow") if isinstance(horizons, dict) else None
            rec = {"session": s.isoformat(), "ok": True, "tomorrow": tomorrow, "report": report}
        except Exception as exc:
            rec = {"session": s.isoformat(), "ok": False, "error": f"{type(exc).__name__}: {exc}"}
        path.write_text(json.dumps(rec, default=str))
        done += 1
        if done % 10 == 0:
            print(f"part {part}: {done}/{len(mine)} in {time.time() - t0:.0f}s", flush=True)
    print(f"part {part}: finished {done} in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    sys.path.insert(0, "/app")  # the forecast image's code
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # or this checkout's
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["fetch", "run"])
    p.add_argument("out", type=Path)
    p.add_argument("--from", dest="start", type=date.fromisoformat, default=date(2017, 1, 3))
    p.add_argument("--to", dest="end", type=date.fromisoformat, default=date(2026, 11, 27))
    p.add_argument("--part", default="0/1")
    a = p.parse_args()
    if a.cmd == "fetch":
        fetch(a.out)
    else:
        run(a.out, a.start, a.end, a.part)
