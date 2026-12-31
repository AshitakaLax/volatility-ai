"""Where the deployments are listed, read one way by everything that lists them:
the Live page (server/live_registry.py), the phone notifier
(fidelity_gateway/bridge/trader_notifier.py) and tools/paper_account.py.

Two files of one shape, `deployments:` a mapping of id -> entry
(config/deployments.yaml says what an entry holds):

  config/deployments.yaml        the deployments this repository runs, committed.
                                 $VAI_DEPLOYMENTS names another (tests).
  config/deployments.local.yaml  this machine's own, beside it and git-ignored:
                                 the paper accounts tools/paper_account.py adds.

No server is restarted to add one: a reader asks `stamp` whether either file
changed since it last read them.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

import yaml

from engine.core.exceptions import ConfigurationError

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REGISTRY = REPO_ROOT / "config" / "deployments.yaml"
DEPLOYMENT_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,40}$")


def registry_path() -> Path:
    configured = os.environ.get("VAI_DEPLOYMENTS")
    return Path(configured) if configured else DEFAULT_REGISTRY


def local_path(path: Path | None = None) -> Path:
    """This machine's own registry, beside the committed one."""
    path = path or registry_path()
    return path.with_name(f"{path.stem}.local{path.suffix}")


def resolve(value: Any) -> Path | None:
    """An entry's path: absolute, or from the repository root."""
    if not value:
        return None
    path = Path(str(value))
    return path if path.is_absolute() else REPO_ROOT / path


def stamp(path: Path | None = None) -> tuple[int | None, ...]:
    """Changes whenever either file does (or comes or goes)."""
    path = path or registry_path()

    def modified(file: Path) -> int | None:
        try:
            return file.stat().st_mtime_ns
        except FileNotFoundError:
            return None

    return modified(path), modified(local_path(path))


def read_file(path: Path) -> dict[str, dict]:
    """One registry file's entries, in its order."""
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    entries = (data.get("deployments") or {}) if isinstance(data, dict) else None
    if not isinstance(entries, dict):
        raise ConfigurationError(f"{path}: `deployments` must be a mapping of id -> entry")
    for deployment_id in entries:
        if not DEPLOYMENT_ID.match(str(deployment_id)):
            raise ConfigurationError(
                f"{path}: deployment id {deployment_id!r} is not a-z, 0-9 and -"
            )
    return {name: entry if isinstance(entry, dict) else {} for name, entry in entries.items()}


def read_entries(path: Path | None = None) -> dict[str, dict]:
    """Every deployment: the committed file's, then this machine's. An id in
    both is refused, since either could be the one a reader means.
    FileNotFoundError when there is no committed file."""
    path = path or registry_path()
    entries = read_file(path)
    local = local_path(path)
    if local.exists():
        mine = read_file(local)
        if twice := sorted(set(entries) & set(mine)):
            raise ConfigurationError(f"{local}: {', '.join(twice)} is already in {path.name}")
        entries |= mine
    return entries


__all__ = [
    "DEFAULT_REGISTRY",
    "DEPLOYMENT_ID",
    "REPO_ROOT",
    "local_path",
    "read_entries",
    "read_file",
    "registry_path",
    "resolve",
    "stamp",
]
