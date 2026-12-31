#!/usr/bin/env python
"""
Add another Alpaca paper account, with a trader of its own, in one command.

    .venv/bin/python tools/paper_account.py add blend
    .venv/bin/python tools/paper_account.py add blend --algorithm ultimate-tqqq --label "Blend trial"
    .venv/bin/python tools/paper_account.py list
    .venv/bin/python tools/paper_account.py check blend     # preflight, in its container
    .venv/bin/python tools/paper_account.py remove blend

`add` asks which algorithm to start with (a published profile, or a candidate
from the Algorithms page) and for the account's key and secret (typed, never
on a command line), asks Alpaca what the account is, and starts its trader. The
account then shows on the Live page by itself, and the Algorithms page offers
it for paper trials of candidates on its fund. No other service is restarted
except the phone notifier, when it runs.

What it writes, all on this machine only (git and the image ignore them):

    .env.paper-blend                         its keys, readable by you alone
    config/paper_accounts/paper-blend.yaml   its config: the algorithm chosen, over
                                             config/paper_account.yaml.example
    config/deployments.local.yaml            its line in this machine's registry
                                             (engine/core/deployments.py)
    docker-compose.override.yml              its trader: paper-ultimate's service
                                             with its own keys, ledger and controls

What it refuses: keys the PAPER endpoint does not take (live keys never do), an
account another key file here already uses (two loops on one account diverge
both ledgers from the venue), and an account that holds positions or open
orders, since its new ledger starts empty.

`remove` stops the trader and forgets the deployment. It deletes no keys, no
ledger and nothing at Alpaca, and says where they are.
"""

from __future__ import annotations

import argparse
import getpass
import http.client
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.core import deployments
from engine.core.exceptions import ConfigurationError
from fidelity_gateway.bridge.keys import read_env_value

RUN = ".venv/bin/python tools/paper_account.py"
PAPER_API = "https://paper-api.alpaca.markets/v2"
WEB = os.environ.get("VAI_WEB_URL", "http://127.0.0.1:8000")
KEY, SECRET = "APCA_API_KEY_ID", "APCA_API_SECRET_KEY"
NAME = re.compile(r"^[a-z0-9][a-z0-9-]{0,30}$")
TEMPLATE = "config/paper_account.yaml.example"
OVERRIDE = "docker-compose.override.yml"

Asker = Callable[[str], Any]


class Refused(Exception):
    """Why an account was not added, for the person at the terminal."""


# -- Alpaca ----------------------------------------------------------------------------


def alpaca(keys: dict[str, str], path: str) -> Any:
    """GET from the paper endpoint. It only ever reads."""
    request = urllib.request.Request(
        f"{PAPER_API}/{path}",
        headers={"APCA-API-KEY-ID": keys[KEY], "APCA-API-SECRET-KEY": keys[SECRET]},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read())


def answer(keys: dict[str, str], path: str, get: Callable) -> Any:
    """What Alpaca says, or a refusal when it says nothing. An HTTP error is
    left to the caller, who knows what it means there."""
    try:
        return get(keys, path)
    except urllib.error.HTTPError:
        raise
    except (OSError, http.client.HTTPException, ValueError) as exc:
        raise Refused(
            f"Alpaca could not be reached: {getattr(exc, 'reason', None) or type(exc).__name__}. "
            "Nothing was written; try again."
        ) from None


def read_account(keys: dict[str, str], get: Callable = alpaca) -> dict[str, Any]:
    """The account behind `keys`, once it is one a new ledger can start on."""
    try:
        account = answer(keys, "account", get)
        held = answer(keys, "positions", get)
        orders = answer(keys, "orders?status=open&limit=1", get)
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            raise Refused(
                "Alpaca's paper endpoint refused these keys. Check both were copied whole, and "
                "that they are a PAPER account's: live keys never work here."
            ) from None
        raise Refused(f"Alpaca answered {exc.code}: {exc.reason}") from None
    if account.get("status") != "ACTIVE" or account.get("trading_blocked"):
        raise Refused(f"The account cannot trade: its status is {account.get('status')}.")
    if held or orders:
        what = ", ".join(str(p.get("symbol")) for p in held) or "open orders"
        raise Refused(
            f"The account already holds {what}. Its new ledger starts empty, so the trader would "
            "stop at the difference. Close them (or reset the paper account) at Alpaca, then "
            "run this again."
        )
    if float(account.get("cash") or 0) <= 0:
        raise Refused("The account has no cash.")
    return account


def check_fund(keys: dict[str, str], symbol: str, get: Callable = alpaca) -> None:
    """A simulated fund (STQQQ) has candidates and no market."""
    try:
        tradable = answer(keys, f"assets/{symbol}", get).get("tradable")
    except urllib.error.HTTPError as exc:
        if exc.code != 404:
            raise Refused(f"Alpaca answered {exc.code} about {symbol}: {exc.reason}") from None
        tradable = False
    if not tradable:
        raise Refused(f"Alpaca does not trade {symbol}, so no paper account can.")


# -- files -----------------------------------------------------------------------------


def read_keys(path: Path) -> dict[str, str]:
    """An account's two keys from a key file. Nothing else in it is read."""
    return {name: read_env_value(path, name) or "" for name in (KEY, SECRET)}


def usable(keys: dict[str, str]) -> bool:
    """Both are there, and are text a request can carry."""
    return all(value and value.isascii() and value.isprintable() for value in keys.values())


def used_elsewhere(
    root: Path, own: Path, keys: dict[str, str], number: str | None, get: Callable = alpaca
) -> str | None:
    """The other key file here that trades the same account, or None. Keys the
    paper endpoint refuses are not a paper account's; any other failure to
    answer stops the add, since the two could be the same."""
    for path in sorted(root.glob(".env*")):
        if path == own or not path.is_file():
            continue
        other = read_keys(path)
        if not usable(other):
            continue
        if other[KEY] == keys[KEY]:
            return path.name
        try:  # the same account under another key
            if number and answer(other, "account", get).get("account_number") == number:
                return path.name
        except urllib.error.HTTPError as exc:
            if exc.code not in (401, 403):
                raise Refused(
                    f"Alpaca answered {exc.code} about the account in {path.name}, so whether it "
                    "is this one is not known. Nothing was written; try again."
                ) from None
    return None


def write_private(path: Path, text: str) -> None:
    """A file only its owner can read, from the moment it exists."""
    handle = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(handle, "w", encoding="utf-8") as file:
        file.write(text)


def replace(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    os.replace(temporary, path)


def account_config(root: Path, algorithm, symbol: str, cash: float) -> dict[str, Any]:
    """The template with one algorithm on it, checked by the rules
    the trader itself starts under."""
    from engine.core.config import BacktestConfig
    from research.strategies.live_algorithm import build_strategy
    from research.strategies.strategy_registry import STRATEGIES

    base = yaml.safe_load((root / TEMPLATE).read_text(encoding="utf-8"))
    document = {
        "strategy": {
            "strategy_id": algorithm.strategy_id,
            "strategy_params": dict(algorithm.strategy_params),
        },
        "grid": {"steps": [algorithm.step], "profit_targets": [algorithm.profit_target]},
        "backtest": {"symbol": symbol, "initial_cash": cash},
        **base,
        "live": {**base["live"], "step": algorithm.step, "profit_target": algorithm.profit_target},
    }
    config = BacktestConfig.from_dict(document)
    config.validate()
    build_strategy(config, STRATEGIES)
    if not config.live.paper_trading:
        raise Refused(f"{TEMPLATE} says live.paper_trading: false; this tool adds paper accounts.")
    return document


def entry(deployment_id: str, label: str) -> dict[str, str]:
    """Its registry line, in the paths `web` mounts (docker-compose.yml)."""
    return {
        "label": label,
        "service": deployment_id,
        "config": f"config/paper_accounts/{deployment_id}.yaml",
        "state_db": f"/app/state-accounts/{deployment_id}/{deployment_id}.db",
        "control_dir": f"/app/controls/accounts/{deployment_id}",
    }


def compose_override(ids: list[str]) -> str:
    """Each added account's trader. It extends paper-ultimate, so it follows
    whatever that service becomes; the key file replaces, never joins, that
    service's own, and it mounts its own folder of each shared volume. A key
    file gone missing stops that trader alone (`required` would stop every
    `docker compose` command here)."""
    services = "".join(
        f"""  {name}:
    extends: {{file: docker-compose.yml, service: paper-ultimate}}
    env_file: !override [{{path: .env.{name}, required: false}}]
    environment:
      VAI_CONFIG: /app/config/paper_accounts/{name}.yaml
      VAI_STATE_DB: /app/state/{name}.db
    volumes:
      - {{type: volume, source: state_accounts, target: /app/state, volume: {{subpath: {name}}}}}
      - {{type: volume, source: control_accounts, target: /app/control, volume: {{subpath: {name}}}}}
"""
        for name in ids
    )
    return (
        "# Written by tools/paper_account.py, which rewrites it on every add and remove.\n"
        "# `docker compose` reads it beside docker-compose.yml by itself.\n"
        + (f"services:\n{services}" if ids else "services: {}\n")
    )


def local_entries(root: Path) -> dict[str, dict]:
    path = deployments.local_path(root / "config" / "deployments.yaml")
    return deployments.read_file(path) if path.exists() else {}


def check_override(root: Path) -> None:
    override = root / OVERRIDE
    if override.exists() and "tools/paper_account.py" not in override.read_text(encoding="utf-8"):
        raise Refused(
            f"{OVERRIDE} is your own, not this tool's. Move what is in it to another file (and "
            "name that in COMPOSE_FILE), then run this again."
        )


def write_registry(root: Path, entries: dict[str, dict]) -> None:
    check_override(root)
    replace(
        deployments.local_path(root / "config" / "deployments.yaml"),
        "# Written by tools/paper_account.py: this machine's own paper accounts, read\n"
        "# beside deployments.yaml (engine/core/deployments.py).\n"
        + yaml.safe_dump({"deployments": entries}, sort_keys=False),
    )
    replace(root / OVERRIDE, compose_override(list(entries)))


# -- docker ----------------------------------------------------------------------------


def compose(root: Path, *args: str, quiet: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["docker", "compose", *args], cwd=root, text=True, capture_output=quiet, check=False
    )


def start(root: Path, deployment_id: str, run: Callable = compose) -> None:
    folders = [f"/app/state-accounts/{deployment_id}", f"/app/controls/accounts/{deployment_id}"]
    steps = (
        ("run", "--rm", "--no-deps", "account-folders", *folders),
        ("up", "-d", "--no-deps", "--no-build", deployment_id),
    )
    for step in steps:
        if run(root, *step).returncode:
            raise Refused(
                f"docker compose {step[0]} failed (above). The account's files are written; once "
                f"that is fixed, start it with: {RUN} start {deployment_id}"
            )
    # The notifier opens one address per deployment when it starts.
    running = run(root, "--profile", "notifier", "ps", "-q", "trader-notifier", quiet=True)
    if (running.stdout or "").strip():
        run(root, "--profile", "notifier", "restart", "trader-notifier")


# -- commands --------------------------------------------------------------------------


def full_id(name: str) -> str:
    if not NAME.match(name):
        raise Refused(f"{name!r}: a name is up to 31 of a-z, 0-9 and -.")
    return name if name.startswith("paper-") else f"paper-{name}"


def web_candidates() -> list[dict[str, Any]]:
    """The Algorithms page's library, or none when the web server is down."""
    try:
        with urllib.request.urlopen(f"{WEB}/api/algorithms", timeout=10) as response:
            return json.loads(response.read())["candidates"]
    except (OSError, ValueError, KeyError):
        print("(The web server did not answer, so only published profiles are offered.)")
        return []


def algorithms(candidates: Callable[[], list[dict]] = web_candidates) -> dict:
    """What an account may start with, by id: the published profiles, then the
    candidates not published yet."""
    from research.strategies.live_profiles import Profile, load_profiles

    found = dict(load_profiles())
    for row in candidates():
        if row["id"] in found or not row.get("step") or not row.get("profit_target"):
            continue
        found[row["id"]] = Profile(
            id=row["id"],
            label=f"Candidate: {row['label']}",
            symbols=tuple(row["symbols"]),
            strategy_id=row["strategy_id"],
            strategy_params=row["strategy_params"],
            step=row["step"],
            profit_target=row["profit_target"],
        )
    return found


def choose(offered: dict, wanted: str | None, fund: str | None, ask: Asker):
    fits = {k: p for k, p in offered.items() if not fund or p.fits(fund)}
    if not fits:
        raise Refused(f"No published profile or candidate trades {fund}.")
    if wanted is None:
        print("\nWhich algorithm should it start with? (Switch it later from the web pages.)")
        names = list(fits)
        for number, name in enumerate(names, 1):
            print(f"  {number:>2}. {fits[name].label}  [{', '.join(fits[name].symbols)}]")
        answer = str(ask("Number: ")).strip()
        if not answer.isdigit() or not 1 <= int(answer) <= len(names):
            raise Refused(f"{answer!r} is not one of 1 to {len(names)}.")
        wanted = names[int(answer) - 1]
    if wanted not in fits:
        where = f" for {fund}" if fund else ""
        raise Refused(f"No algorithm {wanted!r}{where}. There is: {', '.join(fits)}.")
    return fits[wanted]


def add(
    root: Path,
    name: str,
    *,
    label: str | None = None,
    algorithm: str | None = None,
    fund: str | None = None,
    starts: bool = True,
    ask: Asker = input,
    ask_secret: Asker = getpass.getpass,
    get: Callable = alpaca,
    run: Callable = compose,
    candidates: Callable[[], list[dict]] = web_candidates,
) -> str:
    deployment_id = full_id(name)
    registry = root / "config" / "deployments.yaml"
    services = yaml.safe_load((root / "docker-compose.yml").read_text(encoding="utf-8"))["services"]
    config_path = root / "config" / "paper_accounts" / f"{deployment_id}.yaml"
    if deployment_id in deployments.read_entries(registry) or deployment_id in services:
        raise Refused(f"{deployment_id} is already a deployment here.")
    if (config_path.parent / "removed" / config_path.name).exists():
        raise Refused(
            f"{deployment_id} was used before and its ledger is kept, so a new account under that "
            "name would start on the old one's book. Pick another name."
        )
    check_override(root)
    chosen = choose(algorithms(candidates), algorithm, fund and fund.upper(), ask)
    symbol = fund.upper() if fund else chosen.symbols[0]

    env_path = root / f".env.{deployment_id}"
    if env_path.exists():
        print(f"Using the keys already in {env_path.name}.")
        keys = read_keys(env_path)
    else:
        print("\nThe account's keys, from its page at https://app.alpaca.markets (API Keys):")
        keys = {
            KEY: str(ask("  Key ID: ")).strip(),
            SECRET: str(ask_secret("  Secret (not shown): ")).strip(),
        }
    if not usable(keys):
        raise Refused(f"It needs both {KEY} and {SECRET}, copied as they are.")
    account = read_account(keys, get)
    if other := used_elsewhere(root, env_path, keys, account.get("account_number"), get):
        raise Refused(
            f"{other} already uses this account. Two traders on one account both lose track of "
            "it: make another paper account at Alpaca and use its keys."
        )
    check_fund(keys, symbol, get)
    cash = float(account["cash"])
    document = account_config(root, chosen, symbol, cash)

    # Everything is known to be good: write, what lists it last, then start.
    if not env_path.exists():
        write_private(env_path, f"{KEY}={keys[KEY]}\n{SECRET}={keys[SECRET]}\n")
    replace(
        config_path,
        f"# The paper account {deployment_id}, added by tools/paper_account.py to start with\n"
        f"# {chosen.id}. Yours to edit; initial_cash is the account's cash when it was added.\n"
        + yaml.safe_dump(document, sort_keys=False),
    )
    entries = local_entries(root)
    entries[deployment_id] = entry(deployment_id, label or f"{name} (paper)")
    write_registry(root, entries)
    print(f"\n{deployment_id}: {symbol}, {chosen.label}, ${cash:,.2f} in cash.")
    if starts:
        start(root, deployment_id, run)
        print(
            "\nStarted. It is on the Live page now, trades from the next session, and can be "
            "picked for a paper trial on the Algorithms page."
        )
    else:
        print(f"Not started. When you are ready: {RUN} start {deployment_id}")
    return deployment_id


def known(root: Path, name: str) -> tuple[str, dict[str, dict]]:
    deployment_id, entries = full_id(name), local_entries(root)
    if deployment_id not in entries:
        raise Refused(
            f"{deployment_id} was not added with this tool. It added: {', '.join(entries) or 'none'}."
        )
    return deployment_id, entries


def remove(root: Path, name: str, *, run: Callable = compose) -> None:
    deployment_id, entries = known(root, name)
    if run(root, "rm", "--stop", "--force", deployment_id).returncode:
        raise Refused("docker compose could not stop its trader (above); nothing was changed.")
    del entries[deployment_id]
    write_registry(root, entries)
    config = root / "config" / "paper_accounts" / f"{deployment_id}.yaml"
    if config.exists():
        (config.parent / "removed").mkdir(exist_ok=True)
        shutil.move(config, config.parent / "removed" / config.name)
    print(
        f"{deployment_id} is stopped and off the Live page. Kept: its keys (.env.{deployment_id}), "
        "its config (config/paper_accounts/removed/) and its ledger. Whatever it held is still "
        "held at Alpaca: close it there if you are done with the account."
    )


def show(root: Path, *, run: Callable = compose) -> None:
    entries = local_entries(root)
    if not entries:
        print(f"None added yet: {RUN} add NAME")
        return
    up = run(root, "ps", "--services", "--status", "running", quiet=True).stdout or ""
    for deployment_id, line in entries.items():
        path = root / line["config"]
        config = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else {}
        fund = (config.get("backtest") or {}).get("symbol", "?")
        state = "running" if deployment_id in up.split() else "not running"
        print(f"{deployment_id:<24} {fund:<6} {state:<12} {line['label']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Add, list and remove Alpaca paper accounts.")
    commands = parser.add_subparsers(dest="command", required=True)
    adding = commands.add_parser("add", help="add an account and start its trader")
    adding.add_argument("name", help="a short name: blend becomes the deployment paper-blend")
    adding.add_argument("--label", help="how the web pages name it")
    adding.add_argument(
        "--algorithm", help="what it starts with: a profile's or a candidate's id (default: asks)"
    )
    adding.add_argument("--fund", help="offer only this fund's algorithms")
    adding.add_argument("--no-start", action="store_true", help="write its files only")
    commands.add_parser("list", help="the accounts added here")
    for command, words in (
        ("start", "start (or restart) one's trader"),
        ("check", "preflight one in its own container; places no orders"),
        ("remove", "stop one and forget it; keeps its keys and ledger"),
    ):
        commands.add_parser(command, help=words).add_argument("name")
    args = parser.parse_args(argv)
    try:
        if args.command == "add":
            add(
                ROOT,
                args.name,
                label=args.label,
                algorithm=args.algorithm,
                fund=args.fund,
                starts=not args.no_start,
            )
        elif args.command == "list":
            show(ROOT)
        elif args.command == "remove":
            remove(ROOT, args.name)
        elif args.command == "start":
            start(ROOT, known(ROOT, args.name)[0])
        else:
            deployment_id = known(ROOT, args.name)[0]
            check = ("run", "--rm", "--no-deps", "--entrypoint", "python", deployment_id)
            return compose(ROOT, *check, "tools/preflight.py").returncode
    except (Refused, ConfigurationError) as exc:
        print(f"\n{exc}", file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print("\nStopped.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
