"""tools/paper_account.py: one command adds a paper account, wired to its own
keys, ledger and controls, and refuses one a trader could not start on. No
network, no Docker and no real key file: Alpaca, compose and the prompts are
handed in."""

from __future__ import annotations

import http.client
import shutil
import stat
import subprocess
import urllib.error

import pytest
import yaml

from engine.core import deployments
from engine.core.config import BacktestConfig
from fidelity_gateway.bridge.trader_notifier import load_deployments
from server import live_registry
from tools import paper_account as tool

ROOT = tool.ROOT
KEYS = {tool.KEY: "PKNEW", tool.SECRET: "s3cret"}


@pytest.fixture
def root(tmp_path):
    (tmp_path / "config").mkdir()
    for name in ("docker-compose.yml", "config/deployments.yaml", tool.TEMPLATE):
        shutil.copy(ROOT / name, tmp_path / name)
    return tmp_path


class Alpaca:
    """The paper endpoint: accounts by key id."""

    def __init__(self, **accounts):
        self.accounts = {"PKNEW": {}, **accounts}

    def __call__(self, keys, path):
        account = self.accounts.get(keys[tool.KEY])
        if account is None:
            raise urllib.error.HTTPError(path, 403, "forbidden", None, None)
        if path.startswith("positions"):
            return account.get("positions", [])
        if path.startswith("orders"):
            return account.get("orders", [])
        if path.startswith("assets/"):
            if path == "assets/STQQQ":
                raise urllib.error.HTTPError(path, 404, "not found", None, None)
            return {"tradable": True}
        return {
            "status": "ACTIVE",
            "cash": "99500.25",
            "account_number": f"PA-{keys[tool.KEY]}",
            **account,
        }


class Docker:
    def __init__(self, fails=(), notifier=""):
        self.calls, self.fails, self.notifier = [], fails, notifier

    def __call__(self, _root, *args, quiet=False):
        self.calls.append(args)
        failed = any(word in args for word in self.fails)
        return subprocess.CompletedProcess(args, int(failed), stdout=self.notifier, stderr="")


def add(root, name="blend", *, get=None, run=None, algorithm="ultimate-tqqq", **more):
    more.setdefault("candidates", list)
    more.setdefault("ask", lambda _question: KEYS[tool.KEY])
    return tool.add(
        root,
        name,
        algorithm=algorithm,
        ask_secret=lambda _question: KEYS[tool.SECRET],
        get=get or Alpaca(),
        run=run or Docker(),
        **more,
    )


def test_one_command_writes_everything_an_account_needs_and_starts_it(root, monkeypatch, capsys):
    docker = Docker()
    assert add(root, run=docker, label="Blend trial") == "paper-blend"

    keys = root / ".env.paper-blend"
    assert tool.read_keys(keys) == KEYS
    assert stat.S_IMODE(keys.stat().st_mode) == 0o600
    assert KEYS[tool.SECRET] not in capsys.readouterr().out

    config = BacktestConfig.from_yaml(str(root / "config/paper_accounts/paper-blend.yaml"))
    config.validate()
    assert config.live.enabled and config.live.paper_trading
    assert config.backtest.initial_cash == 99500.25 and config.backtest.symbol == "TQQQ"
    assert config.strategy.strategy_id == "ultimate"

    # The server finds it with no restart and no edit to the committed file.
    monkeypatch.setenv("VAI_DEPLOYMENTS", str(root / "config" / "deployments.yaml"))
    found = live_registry.registry()
    assert list(found)[-1] == "paper-blend" and "paper-ultimate" in found
    assert found["paper-blend"].label == "Blend trial"
    # So does the phone notifier, when it next starts.
    assert "paper-blend" in [d.id for d in load_deployments()]
    assert (root / "config/deployments.yaml").read_text() == (
        ROOT / "config/deployments.yaml"
    ).read_text()

    made, started = docker.calls[:2]
    assert made[-2:] == (
        "/app/state-accounts/paper-blend",
        "/app/controls/accounts/paper-blend",
    )
    assert started == ("up", "-d", "--no-deps", "--no-build", "paper-blend")


def test_its_trader_and_the_page_agree_on_where_its_files_are(root):
    """The trader mounts its own folder of each shared volume; `web` mounts
    the whole of both, the ledgers read-only."""
    add(root)
    line = tool.local_entries(root)["paper-blend"]
    text = (root / tool.OVERRIDE).read_text()
    services = yaml.safe_load(text.replace("!override", ""))["services"]
    trader = services["paper-blend"]
    mounts = {m["target"]: (m["source"], m["volume"]["subpath"]) for m in trader["volumes"]}
    base = yaml.safe_load((root / "docker-compose.yml").read_text())
    for service, control_mode in (("web", ""), ("tracking", ":ro"), ("trader-notifier", ":ro")):
        seen = base["services"][service]["volumes"]
        assert "state_accounts:/app/state-accounts:ro" in seen, service
        assert f"control_accounts:/app/controls/accounts{control_mode}" in seen, service
    assert "state_accounts:/app/state-accounts:ro" in base["services"]["backup"]["volumes"]
    assert mounts == {
        "/app/state": ("state_accounts", "paper-blend"),
        "/app/control": ("control_accounts", "paper-blend"),
    }
    ledger = trader["environment"]["VAI_STATE_DB"].replace("/app/state/", "")
    assert line["state_db"] == f"/app/state-accounts/paper-blend/{ledger}"
    assert line["control_dir"] == "/app/controls/accounts/paper-blend"
    assert trader["environment"]["VAI_CONFIG"] == f"/app/{line['config']}"
    # Its keys REPLACE paper-ultimate's: joined, a missing one would trade that account.
    assert "env_file: !override [{path: .env.paper-blend, required: false}]" in text
    # The volumes come up owned by the image's user only if the image has the paths.
    dockerfile = (ROOT / "Dockerfile").read_text()
    assert "/app/state-accounts /app/controls/accounts" in dockerfile
    assert "/app/state-accounts/*/*.db" in (ROOT / "tools/docker_backup_loop.sh").read_text()


def test_accounts_add_up_and_one_is_removed_without_losing_its_ledger(root, capsys):
    add(root, "blend")
    other = Alpaca(PKTWO={})
    add(root, "two", get=other, ask=lambda _question: "PKTWO")
    assert list(tool.local_entries(root)) == ["paper-blend", "paper-two"]

    docker = Docker()
    tool.remove(root, "blend", run=docker)
    assert docker.calls == [("rm", "--stop", "--force", "paper-blend")]
    assert list(tool.local_entries(root)) == ["paper-two"]
    assert "paper-blend" not in (root / tool.OVERRIDE).read_text()
    assert (root / ".env.paper-blend").exists()
    assert (root / "config/paper_accounts/removed/paper-blend.yaml").exists()
    assert "Kept" in capsys.readouterr().out
    with pytest.raises(tool.Refused, match="used before"):
        add(root, "blend")

    tool.remove(root, "two", run=docker)
    assert yaml.safe_load((root / tool.OVERRIDE).read_text()) == {"services": {}}
    assert deployments.read_entries(root / "config/deployments.yaml")


@pytest.mark.parametrize(
    ("account", "why"),
    [
        (None, "paper endpoint refused"),
        ({"positions": [{"symbol": "TQQQ"}]}, "already holds TQQQ"),
        ({"orders": [{}]}, "already holds open orders"),
        ({"status": "INACTIVE"}, "cannot trade"),
        ({"cash": "0"}, "no cash"),
    ],
)
def test_an_account_its_trader_could_not_start_on_is_refused_and_nothing_written(
    root, account, why
):
    before = sorted(root.rglob("*"))
    with pytest.raises(tool.Refused, match=why):
        add(root, get=Alpaca(PKNEW=account))
    assert sorted(root.rglob("*")) == before


@pytest.mark.parametrize("number", ["PA-other", "PA-PKNEW"])
def test_an_account_another_key_file_trades_is_refused(root, number):
    """By its key, or as the same account under another key."""
    key = "PKNEW" if number == "PA-other" else "PKOLD"
    (root / ".env.ultimate").write_text(f'export {tool.KEY}="{key}"\n{tool.SECRET}=x\n')
    with pytest.raises(tool.Refused, match=r"\.env\.ultimate already uses"):
        add(root, get=Alpaca(PKOLD={"account_number": number}))


def test_a_key_file_that_is_no_paper_account_does_not_stop_it(root):
    (root / ".env.production").write_text(f"{tool.KEY}=AKLIVE\n{tool.SECRET}=x\n")
    assert add(root) == "paper-blend"


def test_a_comment_beside_a_key_does_not_hide_the_account_it_trades(root):
    lines = f"export {tool.KEY}=PKNEW # ultimate\n{tool.SECRET}='s3cret'\n"
    (root / ".env.ultimate").write_text(lines)
    with pytest.raises(tool.Refused, match=r"\.env\.ultimate already uses"):
        add(root)


@pytest.mark.parametrize(
    "failure",
    [
        urllib.error.HTTPError("account", 500, "server error", None, None),
        urllib.error.URLError("no route"),
        http.client.RemoteDisconnected("closed"),
        TimeoutError(),
    ],
    ids=lambda failure: type(failure).__name__,
)
@pytest.mark.parametrize("asked", ["PKNEW", "PKOLD"])
def test_no_answer_about_either_account_stops_the_add_with_nothing_written(root, failure, asked):
    """An unanswered question about another key file may be the same account."""
    (root / ".env.ultimate").write_text(f"{tool.KEY}=PKOLD\n{tool.SECRET}=x\n")
    paper = Alpaca(PKOLD={})

    def get(keys, path):
        if keys[tool.KEY] == asked:
            raise failure
        return paper(keys, path)

    with pytest.raises(tool.Refused, match="Alpaca"):
        add(root, get=get)
    assert not (root / ".env.paper-blend").exists()
    assert not (root / "config/deployments.local.yaml").exists()


def test_a_key_no_request_can_carry_is_refused_before_one_is_made(root):
    def get(_keys, _path):
        raise AssertionError("asked Alpaca")

    for typed in ("", "PK…NEW"):
        with pytest.raises(tool.Refused, match="copied as they are"):
            add(root, get=get, ask=lambda _question, typed=typed: typed)


def test_names_already_taken_and_profiles_unknown_are_refused(root):
    for name in ("ultimate", "Blend", "../x", "a" * 32):
        with pytest.raises(tool.Refused):
            add(root, name)
    with pytest.raises(tool.Refused, match="No algorithm 'nope'"):
        add(root, algorithm="nope")
    with pytest.raises(tool.Refused, match="trades XYZ"):
        add(root, fund="xyz")


def test_the_algorithm_is_chosen_from_a_list_when_none_is_named(root, capsys):
    answers = iter(["1", KEYS[tool.KEY]])
    add(root, algorithm=None, fund="RSP", ask=lambda _question: next(answers))
    config = yaml.safe_load((root / "config/paper_accounts/paper-blend.yaml").read_text())
    assert config["backtest"]["symbol"] == "RSP"
    assert "RSP" in capsys.readouterr().out


def candidate(symbol="SOXL", **fields):
    return {
        "id": f"fixed-{symbol.lower()}-abc123-0",
        "label": f"fixed on {symbol}",
        "symbols": [symbol],
        "strategy_id": "fixed",
        "strategy_params": {"allocation_pct": 0.05},
        "step": 0.01,
        "profit_target": 0.02,
        **fields,
    }


def test_it_can_start_with_a_candidate_on_a_fund_no_profile_trades(root):
    rows = [candidate(), candidate("XBI", step=None)]
    add(root, algorithm=rows[0]["id"], candidates=lambda: rows)
    config = yaml.safe_load((root / "config/paper_accounts/paper-blend.yaml").read_text())
    assert config["backtest"]["symbol"] == "SOXL" and config["live"]["step"] == 0.01
    assert config["strategy"]["strategy_params"] == {"allocation_pct": 0.05}
    assert rows[1]["id"] not in tool.algorithms(lambda: rows)  # it has no step to trade


def test_a_simulated_fund_is_refused(root):
    row = candidate("STQQQ")
    with pytest.raises(tool.Refused, match="does not trade STQQQ"):
        add(root, algorithm=row["id"], candidates=lambda: [row])
    assert not list(root.glob(".env*"))


def test_somebody_elses_override_file_is_never_overwritten(root):
    (root / tool.OVERRIDE).write_text("services: {web: {ports: ['1:1']}}\n")
    with pytest.raises(tool.Refused, match="your own"):
        add(root)
    assert "1:1" in (root / tool.OVERRIDE).read_text()
    assert not tool.local_entries(root) and not list(root.glob(".env*"))


def test_a_failed_start_says_how_to_go_on_and_the_notifier_restarts_only_when_up(root):
    with pytest.raises(tool.Refused, match="start paper-blend"):
        add(root, run=Docker(fails=("up",)))
    assert "paper-blend" in tool.local_entries(root)
    for notifier, restarts in (("", 0), ("abc123", 1)):
        docker = Docker(notifier=notifier)
        tool.start(root, "paper-blend", docker)
        assert sum("restart" in call for call in docker.calls) == restarts


def test_every_committed_profile_can_start_an_account(root):
    from research.strategies.live_profiles import load_profiles

    for profile in load_profiles().values():
        for symbol in profile.symbols:
            tool.account_config(root, profile, symbol, 100_000.0)


def test_the_registry_is_both_files_and_refuses_an_id_in_each(tmp_path):
    path = tmp_path / "deployments.yaml"
    path.write_text("deployments: {a: {config: c, state_db: s}}\n")
    assert list(deployments.read_entries(path)) == ["a"]
    before = deployments.stamp(path)
    deployments.local_path(path).write_text("deployments: {b: {config: c, state_db: s}}\n")
    assert list(deployments.read_entries(path)) == ["a", "b"]
    assert deployments.stamp(path) != before
    deployments.local_path(path).write_text("deployments: {a: {}}\n")
    with pytest.raises(deployments.ConfigurationError, match=r"already in deployments\.yaml"):
        deployments.read_entries(path)
