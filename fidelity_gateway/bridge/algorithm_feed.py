"""
The algorithm a phone is shown: what each deployment trades now, relayed.

The app named an Alpaca account only by its registry label ("Ultimate
(paper)", config/deployments.yaml), which says what the deployment was set up
for, not what it trades: paper-ultimate has traded a Live-page switch since
2026-12-15 (the Forecast Window's paper trial). The web server's deployment
view already says which algorithm is in force -- the Live page's switch or the
config file's, with its profile's label, the one-line summary the Live page
and the extension's popup show, and when and why it was switched
(server/live.py deployment_algorithm) -- between sessions too, when the trader
itself reports nothing. The trader notifier relays it in each deployment's
status as its `algorithm` part (the app's PROTOCOL.md):

  name        a short name: the profile label's head ("Forecast Window,
              TQQQ"), else the strategy's id in words ("HF Entry Gated")
  label       the profile's whole label, or null when none matches
  strategyId  the registered strategy (research/strategies/strategy_registry.py)
  summary     what it does, in a line
  profile     the promoted profile's id when the switch named one
  source      "config" (the deployment's file), "web" (the Live page) or
              "extension" (the Fidelity popup)
  reason      why it was switched, as the switch said
  changedAt   when it was switched (ISO 8601), null for the config's own
  reported    true when the trader itself reports trading it (a session
              running), false when it is the files' account of what the
              next session trades
  error       why the web server could not be read, with errorSince

Over HTTP and GETs only, like forecast_feed.py, whose fetch it shares: the
server owns the Live page's switch and the profiles, and fidelity_gateway
imports nothing from research/ or server/. AlgorithmFeed refreshes on a thread
of its own; part() reads only what was last fetched, so a slow web server
never holds up the journals' poll. A refresh that fails keeps what was read
before and says since when; nothing in a part changes with the clock alone.
Who switched it (changed_by) is not relayed: a phone needs what trades, not
who typed it.
"""

from __future__ import annotations

import threading
import time
import urllib.parse
from collections.abc import Callable, Iterable, Mapping
from typing import Any

from fidelity_gateway.bridge.forecast_feed import (
    REFRESH_SECONDS,
    TIMEOUT_SECONDS,
    FeedError,
    Fetch,
    _iso,
    _text,
    http_get_json,
    web_url,
)

# Words a strategy id spells in capitals when it has no profile label to name
# it by ("hf_entry_gated" -> "HF Entry Gated").
_CAPITALS = frozenset({"hf", "ml", "rsp", "ursp", "tqqq", "qqq", "dd", "tft", "rsi", "sma", "ema"})
_SOURCES = frozenset({"config", "web", "extension"})


def strategy_words(strategy_id: str) -> str:
    """A strategy's id in words: "forecast_window" -> "Forecast Window"."""
    words = [w for w in strategy_id.replace("-", "_").split("_") if w]
    return " ".join(w.upper() if w.lower() in _CAPITALS else w.capitalize() for w in words)


def short_name(label: str | None, strategy_id: str | None) -> str | None:
    """The name a phone shows: a profile label up to its first parenthesis
    ("Forecast Window, TQQQ (Dec 14 2026 - ...)" -> "Forecast Window, TQQQ"),
    else the strategy's id in words."""
    if label:
        head = label.split(" (", 1)[0].strip()
        if head:
            return head
    return strategy_words(strategy_id) if strategy_id else None


def algorithm_part(raw: Any) -> dict | None:
    """GET /api/live/deployments/{id}'s `algorithm`, as the status part; None
    when it names no strategy."""
    if not isinstance(raw, Mapping):
        return None
    strategy_id = _text(raw.get("strategy_id"))
    if strategy_id is None:
        return None
    label = _text(raw.get("label"))
    source = _text(raw.get("source"))
    return {
        "name": short_name(label, strategy_id),
        "label": label,
        "strategyId": strategy_id,
        "summary": _text(raw.get("summary")),
        "profile": _text(raw.get("profile")),
        "source": source if source in _SOURCES else None,
        "reason": _text(raw.get("reason")),
        "changedAt": _text(raw.get("changed_at")),
        "reported": raw.get("reported") is True,
    }


def reported_part(status: Mapping | None) -> dict | None:
    """The trader's own report of what it trades (status.json's `algorithm`,
    present while a session runs), as the part: what is shown while the web
    server cannot be read. It carries no profile label."""
    raw = (status or {}).get("algorithm")
    if not isinstance(raw, Mapping):
        return None
    override = raw.get("override") if isinstance(raw.get("override"), Mapping) else {}
    channel = _text(override.get("channel"))
    part = algorithm_part(
        {
            "strategy_id": raw.get("strategy_id"),
            "summary": raw.get("summary"),
            "profile": override.get("profile"),
            "source": channel if override else "config",
            "reason": override.get("reason"),
            "changed_at": override.get("changedAt"),
            "reported": True,
        }
    )
    return part


class AlgorithmFeed:
    """Each deployment's algorithm in force, refreshed from the web server on
    a thread of its own; part() is what a deployment's status says."""

    def __init__(
        self,
        base_url: str | None,
        deployment_ids: Iterable[str],
        *,
        get: Fetch = http_get_json,
        clock: Callable[[], float] = time.time,
        log: Callable[[str], None] | None = None,
        refresh_seconds: float = REFRESH_SECONDS,
    ) -> None:
        self.base_url = web_url(base_url)
        self.deployment_ids = tuple(dict.fromkeys(str(d) for d in deployment_ids if d))
        self._get = get
        self._clock = clock
        self._log = log or (lambda _message: None)
        self._refresh_seconds = float(refresh_seconds)
        self._lock = threading.Lock()
        self._parts: dict[str, dict] = {}
        self._failing = False
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def part(self, deployment_id: str) -> dict | None:
        """The algorithm as last read; None before the first refresh, or for a
        deployment this feed does not follow."""
        with self._lock:
            part = self._parts.get(deployment_id)
            return dict(part) if part is not None else None

    def _read(self, deployment_id: str) -> dict | None:
        path = f"/api/live/deployments/{urllib.parse.quote(deployment_id, safe='')}"
        try:
            answer = self._get(f"{self.base_url}{path}")
        except FeedError:
            raise
        except Exception as exc:  # whatever a fetch raises is the route's failure
            raise FeedError(f"{type(exc).__name__}: {exc}") from exc
        if not isinstance(answer, Mapping):
            raise FeedError("the deployment's route answered with no deployment")
        return algorithm_part(answer.get("algorithm"))

    def refresh(self) -> None:
        """One round, every deployment. What fails keeps what was read before
        and says since when it has failed."""
        now = self._clock()
        errors: list[str] = []
        read: dict[str, dict | None] = {}
        for deployment_id in self.deployment_ids:
            try:
                read[deployment_id] = self._read(deployment_id)
            except FeedError as exc:
                errors.append(f"{deployment_id}: {exc}")
        error = None
        if errors:
            error = f"The web server at {self.base_url} did not give " + "; ".join(errors) + "."
        with self._lock:
            for deployment_id in self.deployment_ids:
                before = self._parts.get(deployment_id) or {}
                if deployment_id in read:
                    part = dict(read[deployment_id] or {})
                    if not part:
                        self._parts.pop(deployment_id, None)
                        continue
                    part.update(error=None, errorSince=None)
                elif not before:
                    # Nothing read yet: no part, so the trader's own report
                    # stands in (TraderWatch.poll) rather than an error alone.
                    continue
                else:
                    part = dict(before)
                    part.update(
                        error=error,
                        # Kept while it fails, so the part does not change
                        # with every failed round.
                        errorSince=before.get("errorSince") or _iso(now),
                    )
                self._parts[deployment_id] = part
        if error and not self._failing:
            self._log(f"[notifier] the algorithm: {error}")
        elif not error and self._failing:
            self._log(f"[notifier] the algorithm: reading {self.base_url} again")
        self._failing = error is not None

    def start(self) -> None:
        """Refresh now and every REFRESH_SECONDS, on a thread of its own."""
        if self._thread is not None:
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="algorithm-feed", daemon=True)
        self._thread.start()

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                self.refresh()
            except Exception as exc:  # never let the thread die: the next round tries again
                self._log(f"[notifier] the algorithm: {type(exc).__name__}: {exc}")
            self._stop.wait(self._refresh_seconds)

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=TIMEOUT_SECONDS * 3)


__all__ = [
    "AlgorithmFeed",
    "algorithm_part",
    "reported_part",
    "short_name",
    "strategy_words",
]
