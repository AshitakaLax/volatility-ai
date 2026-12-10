#!/usr/bin/env python
"""
Outside series the market-state study's blocked candidates need
(docs/research/market-state-signals.md, ledger 8D), fetched once for
research into data/external/ as `timestamp,close` files stamped the way
research/ml/sources.py stamps its own: the moment each value could first
be read. Not part of the live registry: the market-inputs service does not
fetch these, and nothing live reads them.

    python tools/fetch_research_inputs.py                 # everything below
    python tools/fetch_research_inputs.py --only fred alfred
    python tools/fetch_research_inputs.py --list

  fred     DCPF3M, DTB3: 3-month AA financial commercial paper and the
           3-month bill (D40's published spread). Next-day, as FRED's.
  yahoo    PPLT, PL=F, GC=F: platinum and gold (D36). At the close.
  alfred   NFCI and ANFCI as known at each weekly release (ALFRED
           vintages): the level, its 4-week change and its rank among the
           previous 52 readings, each computed inside the vintage it was
           published in (D46). Stamped at the Wednesday release.
  gpr      Caldara & Iacoviello's daily geopolitical risk index and its
           threats and acts sub-indices (D29). The file is refreshed about
           weekly, so a day's value is stamped seven days later.
  bex      Bekaert, Engstrom & Xu's daily risk aversion and uncertainty
           (D30), stamped the next day: the indices are fixed-weight
           functions of same-day market data (the paper's loadings), but the
           authors post the file monthly, so live use needs the loadings.
  finra    FINRA Reg SHO daily short-sale volume for QQQ, TQQQ, SPY and RSP
           (D44): short volume over total FINRA-reported volume. From
           2018-08-01 the consolidated file; before, the sum of the TRF
           files (Nasdaq Carteret and Chicago, NYSE). Posted the evening of
           the session.

The GPR file is a legacy .xls: reading it needs `xlrd`, imported only for
that source (`pip install --target <dir> xlrd` and PYTHONPATH=<dir> avoids
adding it to the environment).
"""

from __future__ import annotations

import argparse
import io
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

OUT = _REPO_ROOT / "data" / "external"
GPR_URL = "https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls"
BEX_PAGE = "https://www.nancyxu.net/risk-aversion-index"
FINRA_URL = "https://cdn.finra.org/equity/regsho/daily/{facility}shvol{day}.txt"
FINRA_SYMBOLS = ("QQQ", "TQQQ", "SPY", "RSP")
FINRA_START = date(2016, 1, 4)
CONSOLIDATED_FROM = date(2018, 8, 1)
ALFRED_URL = "https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={ids}&vintage_date={dates}"
ALFRED_START = date(2014, 12, 31)


def _write(frame, name: str, out: Path) -> str:
    frame = frame.dropna().sort_values("timestamp").drop_duplicates("timestamp", keep="last")
    frame.to_csv(out / f"{name}.csv", index=False)
    return f"{name}: {len(frame)} rows, {frame['timestamp'].iloc[0].date()} .. {frame['timestamp'].iloc[-1].date()}"


def _stamped(days, values, lag: timedelta):
    import pandas as pd

    from research.ml import sources as s

    return pd.DataFrame(
        {"timestamp": s._stamp(pd.Series(pd.to_datetime(days)), lag), "close": list(values)}
    )


def fetch_fred(out: Path) -> list[str]:
    from research.ml import sources as s

    lines = []
    for sid, about in (("DCPF3M", "3-month AA financial CP"), ("DTB3", "3-month T-bill")):
        src = s.Source(sid, "fred", sid, "rates", about, timedelta(days=1))
        lines.append(_write(s.fetch_fred(src), f"fred_{sid}", out))
    return lines


def fetch_yahoo(out: Path) -> list[str]:
    from research.ml import sources as s

    lines = []
    for symbol in ("PPLT", "PL=F", "GC=F"):
        src = s.Source(s._yahoo_key(symbol), "yahoo", symbol, "commodity", symbol, timedelta(0))
        frame = s.fetch_yahoo(src)[["timestamp", "close"]]
        lines.append(_write(frame, f"yahoo_{src.key}", out))
    return lines


def fetch_alfred(out: Path) -> list[str]:
    """Point-in-time NFCI and ANFCI from ALFRED's weekly vintages."""
    import numpy as np
    import pandas as pd

    from research.ml import sources as s

    vintages = []
    d = ALFRED_START
    while d <= date.today():
        vintages.append(d)
        d += timedelta(days=7)
    lines = []
    for sid in ("NFCI", "ANFCI"):
        rows = []
        for i in range(0, len(vintages), 12):  # ALFRED returns at most 12 per graph
            batch = vintages[i : i + 12]
            url = ALFRED_URL.format(
                ids=",".join([sid] * len(batch)), dates=",".join(v.isoformat() for v in batch)
            )
            table = pd.read_csv(io.BytesIO(s._http_get(url)))
            # One column per distinct release (NFCI_YYYYMMDD), whatever dates were asked.
            for col in table.columns[1:]:
                found = re.search(r"_(\d{8})", col)
                if not found:
                    continue
                v = pd_day(found.group(1))
                series = pd.to_numeric(table[col], errors="coerce").dropna()
                if len(series) < 53:
                    continue
                last, prior = float(series.iloc[-1]), series.iloc[-53:-1].to_numpy()
                rows.append(
                    (
                        v,
                        last,
                        last - float(series.iloc[-5]),
                        float(np.mean(prior < last)),
                    )
                )
        frame = pd.DataFrame(rows, columns=["vintage", "level", "chg4", "rank52"])
        for col in ("level", "chg4", "rank52"):
            stamped = _stamped(frame["vintage"], frame[col], timedelta(0))
            lines.append(_write(stamped, f"alfred_{sid}_{col.upper()}", out))
    return lines


def fetch_gpr(out: Path) -> list[str]:
    try:
        import xlrd
    except ImportError as exc:
        raise SystemExit("the GPR file is .xls: install xlrd (see the module docstring)") from exc
    from research.ml import sources as s

    book = xlrd.open_workbook(file_contents=s._http_get(GPR_URL))
    sheet = book.sheet_by_index(0)
    header = sheet.row_values(0)
    col = {name: header.index(name) for name in ("DAY", "GPRD", "GPRD_ACT", "GPRD_THREAT")}
    days, data = [], {k: [] for k in ("GPRD", "GPRD_ACT", "GPRD_THREAT")}
    for r in range(1, sheet.nrows):
        row = sheet.row_values(r)
        try:
            day = pd_day(row[col["DAY"]])
        except ValueError:
            continue
        days.append(day)
        for k in data:
            data[k].append(row[col[k]] if row[col[k]] != "" else None)
    return [
        _write(_stamped(days, values, timedelta(days=7)), f"gpr_{key}", out)
        for key, values in data.items()
    ]


def pd_day(value) -> date:
    text = str(int(float(value))) if not isinstance(value, str) else value.strip()
    if not re.fullmatch(r"\d{8}", text):
        raise ValueError(text)
    return date(int(text[:4]), int(text[4:6]), int(text[6:]))


def fetch_bex(out: Path) -> list[str]:
    from research.ml import sources as s

    page = s._http_get(BEX_PAGE).decode("utf-8", "replace")
    found = re.search(r'href="(https://www\.nancyxu\.net/_files/ugd/[^"]+\.xlsx[^"]*)"', page)
    if not found:
        raise s.SourceUnavailable("no BEX workbook link on the page")
    rows = s._xlsx_rows(s._http_get(found.group(1).replace("&amp;", "&")), "DATA_PLOT_daily")
    days, ra, unc = [], [], []
    for row in rows[1:]:
        try:
            day = pd_day(row.get("A") or "")
        except ValueError:
            continue
        days.append(day)
        ra.append(float(row["B"]) if row.get("B") else None)
        unc.append(float(row["C"]) if row.get("C") else None)
    return [
        _write(_stamped(days, ra, timedelta(days=1)), "bex_RA", out),
        _write(_stamped(days, unc, timedelta(days=1)), "bex_UNC", out),
    ]


def _finra_day(day: date) -> dict[str, tuple[float, float]] | None:
    """{symbol: (short volume, total volume)} for one session, or None."""
    import urllib.error

    from research.ml import sources as s

    facilities = ("CNMS",) if day >= CONSOLIDATED_FROM else ("FNSQ", "FNQC", "FNYX")
    totals: dict[str, list[float]] = {}
    seen = False
    for facility in facilities:
        url = FINRA_URL.format(facility=facility, day=day.strftime("%Y%m%d"))
        try:
            text = s._http_get(url, retries=2).decode("utf-8", "replace")
        except (s.SourceUnavailable, urllib.error.HTTPError):
            continue
        seen = True
        for line in text.splitlines():
            parts = line.split("|")
            if len(parts) >= 5 and parts[1] in FINRA_SYMBOLS:
                acc = totals.setdefault(parts[1], [0.0, 0.0])
                acc[0] += float(parts[2])
                acc[1] += float(parts[4])
    return {k: (v[0], v[1]) for k, v in totals.items()} if seen else None


def fetch_finra(out: Path, jobs: int = 4) -> list[str]:
    import pandas as pd

    from engine.core.trading_calendar import sessions_between

    days = list(sessions_between(FINRA_START, date.today() - timedelta(days=1)))
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        results = list(pool.map(_finra_day, days))
    lines = []
    for symbol in FINRA_SYMBOLS:
        rows = [
            (d, r[symbol][0] / r[symbol][1])
            for d, r in zip(days, results, strict=True)
            if r and symbol in r and r[symbol][1] > 0
        ]
        frame = pd.DataFrame(rows, columns=["day", "ratio"])
        stamped = _stamped(frame["day"], frame["ratio"], timedelta(hours=6))
        lines.append(_write(stamped, f"finra_{symbol}_SHORT_RATIO", out))
    missing = sum(1 for r in results if r is None)
    lines.append(f"finra: {len(days)} sessions asked, {missing} with no file")
    return lines


FETCHERS = {
    "fred": fetch_fred,
    "yahoo": fetch_yahoo,
    "alfred": fetch_alfred,
    "gpr": fetch_gpr,
    "bex": fetch_bex,
    "finra": fetch_finra,
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--only", nargs="+", choices=list(FETCHERS))
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args(argv)
    if args.list:
        print("\n".join(FETCHERS))
        return 0
    args.out.mkdir(parents=True, exist_ok=True)
    failed = 0
    for name in args.only or list(FETCHERS):
        try:
            for line in FETCHERS[name](args.out):
                print(line, flush=True)
        except Exception as exc:  # one source failing is one line, not a failed run
            failed += 1
            print(f"{name}: FAILED {type(exc).__name__}: {exc}", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
