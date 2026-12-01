"""
The forecast a phone is shown: the web server's, relayed.

The web UI's Forecast tab already says what is scheduled for the coming
session and which risk report is in force for it (server/forecast_generator.py,
server/risk_forecasts.py). A phone hears only its listeners, so the trader
notifier relays the same two things in each deployment's status, as its
`forecast` part (the app's PROTOCOL.md):

  calendar   GET /api/forecast/status's calendar: the coming session's FOMC
             decision, megacap earnings reaction and CPI / jobs / PPI / PCE
             releases, what no calendar can rule out yet, and the four
             sessions after it
  report     the report in force for that session: the newest GET
             /api/live/risk-forecasts/reports lists for it, then GET
             .../report?sha256= for it whole -- the 1-day signals, each
             horizon's range, and what its generator read (the market's
             readings, the FOMC / earnings factor)

Over HTTP and GETs only: fidelity_gateway imports nothing from research/ or
server/ (its CLAUDE.md), and the server is the forecast database's one owner.
The web server is on this host (VAI_WEB_URL, http://127.0.0.1:8000 by default:
the trader-notifier service shares the host's network, where `web` publishes
its port), and the request never goes through a proxy.

ForecastFeed refreshes on a thread of its own every REFRESH_SECONDS, so a
slow or absent web server never holds up the journals' poll, which reads only
what was last fetched (part()). A refresh that fails keeps what was read
before and says since when it has failed; with nothing read yet, it says why.
Nothing in a part changes with the clock alone, so a phone is sent the status
again only when the forecast itself changes.
"""

from __future__ import annotations

import json
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterable, Mapping
from datetime import UTC, datetime
from typing import Any

from engine.core.exceptions import ConfigurationError

WEB_URL_ENV = "VAI_WEB_URL"
DEFAULT_WEB_URL = "http://127.0.0.1:8000"
REFRESH_SECONDS = 60.0
TIMEOUT_SECONDS = 5.0
# The reports listed to find the coming session's newest: a session has an
# evening and a morning one, and a few kept by hand at most.
LISTED = 20
# The horizons a report carries, in order (engine/core/risk_report.py).
HORIZONS = ("tomorrow", "next_week", "next_month", "next_quarter", "next_year")
# The snapshot's readings a phone is shown first -- the web page's digest
# (web/src/lib/forecast.ts inputDigest): field, label, and how it reads.
READINGS: tuple[tuple[str, str, str], ...] = (
    ("overnight_futures_change_pct", "Index futures since the close", "change"),
    ("pre_market_change_pct", "Pre-market vs. prior close", "change"),
    ("vxn_level", "VXN", "level"),
    ("vix_level", "VIX", "level"),
    ("us_10y_yield_pct", "10-year yield", "percent"),
)
_SYMBOL = re.compile(r"^[A-Za-z0-9._-]{1,12}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")

Fetch = Callable[[str], Any]


class FeedError(RuntimeError):
    """A route that did not answer with what it serves."""


def web_url(text: str | None) -> str:
    """The web server's base URL, checked: http(s) and a host, no path."""
    value = (text or DEFAULT_WEB_URL).strip().rstrip("/")
    parts = urllib.parse.urlsplit(value)
    if parts.scheme not in ("http", "https") or not parts.netloc or parts.path:
        raise ConfigurationError(
            f"The web server's address must be like {DEFAULT_WEB_URL}, not {text!r}."
        )
    return value


def http_get_json(url: str, timeout: float = TIMEOUT_SECONDS) -> Any:
    """One GET to the web server on this host, read as JSON."""
    # The web server is local: never through a proxy the environment names.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    request = urllib.request.Request(
        url, headers={"Accept": "application/json", "User-Agent": "vai-trader-notifier"}
    )
    try:
        with opener.open(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise FeedError(f"HTTP {exc.code} from {urllib.parse.urlsplit(url).path}") from exc
    except (urllib.error.URLError, OSError) as exc:
        reason = getattr(exc, "reason", exc)
        raise FeedError(f"no answer ({reason})") from exc
    except ValueError as exc:
        raise FeedError("an answer that is not JSON") from exc


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        return None
    return float(value)


def _text(value: Any) -> str | None:
    return value if isinstance(value, str) and value else None


def _iso(seconds: float) -> str:
    return datetime.fromtimestamp(seconds, UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


# -- the calendar ------------------------------------------------------------------


def event_part(raw: Any) -> dict | None:
    """One scheduled event (research/forecast_generator/events.py
    ScheduledEvent.to_dict) as a phone reads it."""
    if not isinstance(raw, Mapping) or not _text(raw.get("event")):
        return None
    return {
        "kind": _text(raw.get("kind")) or "other",
        "event": raw["event"],
        "impact": _text(raw.get("impact")) or "medium",
        "timeEt": _text(raw.get("time_et")),
        "timeUtc": _text(raw.get("time_utc")),
        "detail": _text(raw.get("detail")),
        "source": _text(raw.get("source")),
    }


def _events(raw: Any) -> list[dict]:
    return [part for part in map(event_part, raw if isinstance(raw, list) else []) if part]


def _words(raw: Any) -> list[str]:
    return [str(item) for item in raw if isinstance(item, str)] if isinstance(raw, list) else []


def calendar_part(raw: Any) -> dict | None:
    """GET /api/forecast/status's calendar (server/forecast_generator.py
    calendar()): the coming session's events, what is not known yet, the
    notes, and the sessions after it."""
    if not isinstance(raw, Mapping):
        return None
    ahead = []
    for day in raw.get("ahead") if isinstance(raw.get("ahead"), list) else []:
        if isinstance(day, Mapping) and _text(day.get("session")):
            ahead.append(
                {
                    "session": day["session"],
                    "events": _events(day.get("events")),
                    "unknown": _words(day.get("unknown")),
                }
            )
    return {
        "session": _text(raw.get("session")),
        "events": _events(raw.get("events")),
        "unknown": _words(raw.get("unknown")),
        "notes": _words(raw.get("notes")),
        "ahead": ahead,
    }


# -- the report in force ----------------------------------------------------------


def model_label(model: Any) -> str:
    """The model in a word or two: the web page's modelLabel
    (web/src/lib/forecastReview.ts)."""
    text = model.strip() if isinstance(model, str) else ""
    if not text:
        return "unnamed model"
    if re.match(r"historical-bootstrap baseline", text, re.IGNORECASE):
        return "Historical baseline"
    if re.search(r"chronos-2 zero-shot", text, re.IGNORECASE):
        return "Chronos-2"
    head = text.split(" (")[0].strip() or text
    return f"{head[:39]}…" if len(head) > 40 else head


def kept_by(receipts: Any) -> str | None:
    """Who first kept it, in the web page's words (forecastReview.ts keptText)."""
    if not isinstance(receipts, list):
        return None
    rows = [row for row in receipts if isinstance(row, Mapping)]
    first = next(
        (row for row in rows if not str(row.get("via", "")).startswith("archive:")),
        rows[0] if rows else None,
    )
    if first is None:
        return None
    via, operator = str(first.get("via") or ""), _text(first.get("operator"))
    if via.startswith("archive:"):
        return f"copied from {via[len('archive:') :]}'s archive"
    if via == "import":
        return "imported from a file"
    if operator == "forecast service":
        return "kept by the forecast service"
    return f"kept by {operator}" if operator else "kept from the page"


def horizon_part(key: str, raw: Any) -> dict | None:
    """One horizon's summary: its median, middle half and 90% ranges, the
    chance it ends up, and its expected shortfall."""
    if not isinstance(raw, Mapping) or not isinstance(raw.get("summary"), Mapping):
        return None
    summary = raw["summary"]
    quantiles = (
        summary.get("quantiles_pct") if isinstance(summary.get("quantiles_pct"), Mapping) else {}
    )
    median = _number(summary.get("median_pct"))
    if median is None:
        return None
    return {
        "key": key,
        "label": _text(raw.get("label")),
        "days": int(raw["trading_days"]) if _number(raw.get("trading_days")) else None,
        "median": median,
        "mean": _number(summary.get("mean_pct")),
        "p05": _number(quantiles.get("p05")),
        "p25": _number(quantiles.get("p25")),
        "p75": _number(quantiles.get("p75")),
        "p95": _number(quantiles.get("p95")),
        "probUp": _number(summary.get("prob_positive")),
        "es5": _number(summary.get("expected_shortfall_5pct")),
    }


def factor_part(raw: Any) -> dict | None:
    """The FOMC / earnings factor its run measured (diagnostics.event_factor)."""
    if not isinstance(raw, Mapping):
        return None
    classes = {}
    listed = raw.get("classes") if isinstance(raw.get("classes"), Mapping) else {}
    for name, scale in listed.items():
        if isinstance(scale, Mapping) and _number(scale.get("ratio")) is not None:
            classes[str(name)] = {
                "sessions": int(scale["sessions"]) if _number(scale.get("sessions")) else 0,
                "rawRatio": _number(scale.get("raw_ratio")),
                "ratio": _number(scale.get("ratio")),
            }
    return {
        "label": _text(raw.get("target_label")),
        "multiplier": _number(raw.get("target_multiplier")) or 1.0,
        "windowSessions": int(raw["window_sessions"])
        if _number(raw.get("window_sessions"))
        else None,
        "classes": classes,
    }


def readings_part(snapshot: Any) -> list[dict]:
    """The market's readings the report was made from, the overnight move first."""
    if not isinstance(snapshot, Mapping):
        return []
    readings = []
    for field, label, kind in READINGS:
        value = _number(snapshot.get(field))
        if value is None:
            continue
        if field == "overnight_futures_change_pct" and _text(
            snapshot.get("overnight_futures_symbol")
        ):
            label = f"{snapshot['overnight_futures_symbol']} since the close"
        readings.append({"field": field, "label": label, "value": value, "kind": kind})
    return readings


def report_part(whole: Any) -> dict | None:
    """GET .../risk-forecasts/report's answer (research/risk_overlay/forecasts.py
    ForecastStore.report) as a phone reads it: what the report says, and
    what it was made from."""
    if not isinstance(whole, Mapping) or not isinstance(whole.get("report"), Mapping):
        return None
    report = whole["report"]
    signals = (
        report.get("execution_signals")
        if isinstance(report.get("execution_signals"), Mapping)
        else {}
    )
    quality = (
        signals.get("data_quality") if isinstance(signals.get("data_quality"), Mapping) else {}
    )
    horizons = report.get("horizons") if isinstance(report.get("horizons"), Mapping) else {}
    inputs = whole.get("inputs") if isinstance(whole.get("inputs"), Mapping) else {}
    diagnostics = (
        inputs.get("diagnostics") if isinstance(inputs.get("diagnostics"), Mapping) else {}
    )
    catalysts = []
    for raw in signals.get("next_day_catalysts") or []:
        if isinstance(raw, Mapping) and _text(raw.get("event")):
            catalysts.append(
                {
                    "event": raw["event"],
                    "impact": _text(raw.get("impact")) or "medium",
                    "timeUtc": _text(raw.get("time_utc")) or _text(raw.get("time")),
                }
            )
    return {
        "sha256": _text(whole.get("sha256")),
        "session": _text(whole.get("session")) or _text(report.get("target_session")),
        "madeAt": _text(report.get("as_of")),
        "model": model_label(report.get("model")),
        "modelDetail": _text(report.get("model")),
        "keptBy": kept_by(whole.get("receipts")),
        "basePrice": _number(report.get("base_price")),
        "expectedMove": _number(signals.get("expected_1d_move_pct")),
        "regime": _text(signals.get("regime")),
        "volatility": _text(signals.get("volatility_state")),
        "gapRisk": _text(signals.get("overnight_gap_risk")),
        "skew": _text(signals.get("skew_bias")),
        "confidence": _number(quality.get("confidence_score")),
        "coverage": _text(quality.get("source_coverage")),
        "horizons": [
            part for part in (horizon_part(key, horizons.get(key)) for key in HORIZONS) if part
        ],
        "catalysts": catalysts,
        "factor": factor_part(diagnostics.get("event_factor")),
        "readings": readings_part(inputs.get("snapshot")),
    }


def in_force(rows: Any, session: str | None) -> dict | None:
    """The coming session's report in force: its newest (the list is newest
    first, so the first row for the session)."""
    if not session or not isinstance(rows, list):
        return None
    for row in rows:
        if (
            isinstance(row, Mapping)
            and row.get("session") == session
            and _SHA256.match(str(row.get("sha256", "")))
        ):
            return dict(row)
    return None


# -- the feed -----------------------------------------------------------------------


class ForecastFeed:
    """The calendar and each symbol's report in force, refreshed from the web
    server on a thread of its own; part() is what a deployment's status says."""

    def __init__(
        self,
        base_url: str | None,
        symbols: Iterable[str | None],
        *,
        get: Fetch = http_get_json,
        clock: Callable[[], float] = time.time,
        log: Callable[[str], None] | None = None,
        refresh_seconds: float = REFRESH_SECONDS,
    ) -> None:
        self.base_url = web_url(base_url)
        self.symbols = tuple(dict.fromkeys(s.upper() for s in symbols if s and _SYMBOL.match(s)))
        self._get = get
        self._clock = clock
        self._log = log or (lambda _message: None)
        self._refresh_seconds = float(refresh_seconds)
        self._lock = threading.Lock()
        self._parts: dict[str, dict] = {}
        # Each symbol's report last read whole, with its id: read again only
        # once another is in force.
        self._whole: dict[str, tuple[str, dict]] = {}
        self._failing = False
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def part(self, symbol: str | None) -> dict | None:
        """The forecast for `symbol` as last read; None before the first refresh
        or for a symbol this feed does not follow."""
        if not symbol:
            return None
        with self._lock:
            part = self._parts.get(symbol.upper())
            return dict(part) if part is not None else None

    def _fetch(self, path: str) -> Any:
        try:
            return self._get(f"{self.base_url}{path}")
        except FeedError:
            raise
        except Exception as exc:  # whatever a fetch raises is the route's failure
            raise FeedError(f"{type(exc).__name__}: {exc}") from exc

    def _report(self, symbol: str) -> tuple[str | None, dict | None]:
        """(the coming session, its report in force or None) for `symbol`."""
        listed = self._fetch(
            f"/api/live/risk-forecasts/reports?symbol={urllib.parse.quote(symbol)}&limit={LISTED}"
        )
        if not isinstance(listed, Mapping):
            raise FeedError("the reports' route answered with no list")
        session = _text(listed.get("upcoming_session"))
        row = in_force(listed.get("reports"), session)
        if row is None:
            return session, None
        sha = row["sha256"]
        kept = self._whole.get(symbol)
        if kept is None or kept[0] != sha:
            part = report_part(self._fetch(f"/api/live/risk-forecasts/report?sha256={sha}"))
            if part is None:
                raise FeedError(f"report {sha[:12]} could not be read")
            kept = self._whole[symbol] = (sha, part)
        return session, kept[1]

    def refresh(self) -> None:
        """One round: the calendar once, then each symbol's report in force.
        What fails keeps what was read before, and says so."""
        now = self._clock()
        errors: list[str] = []
        calendar: dict | None = None
        calendar_ok = False
        try:
            status = self._fetch("/api/forecast/status")
            calendar = calendar_part(
                status.get("calendar") if isinstance(status, Mapping) else None
            )
            calendar_ok = True
        except FeedError as exc:
            errors.append(f"the calendar: {exc}")
        reports: dict[str, tuple[str | None, dict | None]] = {}
        for symbol in self.symbols:
            try:
                reports[symbol] = self._report(symbol)
            except FeedError as exc:
                errors.append(f"the {symbol} report: {exc}")
        error = None
        if errors:
            error = f"The web server at {self.base_url} did not give " + "; ".join(errors) + "."
        with self._lock:
            for symbol in self.symbols:
                before = self._parts.get(symbol) or {}
                session, report = reports.get(symbol, (before.get("session"), before.get("report")))
                part = {
                    "symbol": symbol,
                    "session": session or (calendar or {}).get("session"),
                    "calendar": calendar if calendar_ok else before.get("calendar"),
                    "report": report,
                    "error": error,
                    # When it began failing: kept while it fails, so the part
                    # does not change with every failed round.
                    "errorSince": (before.get("errorSince") or _iso(now)) if error else None,
                }
                self._parts[symbol] = part
        if error and not self._failing:
            self._log(f"[notifier] the forecast: {error}")
        elif not error and self._failing:
            self._log(f"[notifier] the forecast: reading {self.base_url} again")
        self._failing = error is not None

    def start(self) -> None:
        """Refresh now and every REFRESH_SECONDS, on a thread of its own."""
        if self._thread is not None:
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="forecast-feed", daemon=True)
        self._thread.start()

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                self.refresh()
            except Exception as exc:  # never let the thread die: the next round tries again
                self._log(f"[notifier] the forecast: {type(exc).__name__}: {exc}")
            self._stop.wait(self._refresh_seconds)

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=TIMEOUT_SECONDS * 3)
            self._thread = None


__all__ = [
    "DEFAULT_WEB_URL",
    "REFRESH_SECONDS",
    "WEB_URL_ENV",
    "FeedError",
    "ForecastFeed",
    "calendar_part",
    "event_part",
    "http_get_json",
    "in_force",
    "kept_by",
    "model_label",
    "readings_part",
    "report_part",
    "web_url",
]
