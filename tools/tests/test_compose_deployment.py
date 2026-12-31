"""The single-host deployment's moving parts, checked without Docker.

docker-compose.yml, the session and backup loops, the supervisor and the
configs are edited independently and fail far from where they broke: a
compose entrypoint naming a renamed script, a loop passing a flag the
supervisor dropped, two trading services sharing one ledger. These pin
the joins.
"""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

yaml = pytest.importorskip("yaml")

ROOT = Path(__file__).resolve().parent.parent.parent
COMPOSE = ROOT / "docker-compose.yml"
LOOP = ROOT / "tools" / "docker_session_loop.sh"
BACKUP_LOOP = ROOT / "tools" / "docker_backup_loop.sh"
TRADERS = ("paper", "paper-ultimate", "live")


@pytest.fixture(scope="module")
def compose() -> dict:
    return yaml.safe_load(COMPOSE.read_text(encoding="utf-8"))


def _services(compose, *, profile=None) -> set:
    """Services `up` starts (profile=None), or those behind one profile."""
    names = set()
    for name, service in compose["services"].items():
        profiles = service.get("profiles", [])
        if (profile in profiles) if profile else not profiles:
            names.add(name)
    return names


def _env_files(service) -> list:
    return [e["path"] if isinstance(e, dict) else e for e in service.get("env_file", [])]


def _state_volume(service) -> str:
    return next(m.split(":")[0] for m in service["volumes"] if m.split(":")[1] == "/app/state")


def test_up_starts_what_must_keep_running_and_nothing_else(compose):
    """Real money and one-off tools are started only by name."""
    assert _services(compose) == {
        "web",
        "paper-ultimate",
        "backup",
        "market-data",
        "market-inputs",
        "forecast",
        "tracking",
    }
    assert _services(compose, profile="champion") == {"paper"}
    assert _services(compose, profile="production") == {"live"}
    assert _services(compose, profile="fidelity") == {"fidelity", "fidelity-bridge"}
    assert _services(compose, profile="tools") == {
        "test",
        "preflight",
        "check",
        "fetch-data",
        "ingest",
        "backtest",
        "research",
        "account-folders",
    }


def test_each_trading_loop_has_its_own_ledger_and_its_own_account(compose):
    """Two loops on one ledger, or one Alpaca account, diverge from the venue
    while both believe they are authoritative."""
    services = compose["services"]
    volumes = [_state_volume(services[name]) for name in TRADERS]
    env_files = [tuple(_env_files(services[name])) for name in TRADERS]
    assert len(set(volumes)) == len(TRADERS), volumes
    assert len(set(env_files)) == len(TRADERS), env_files
    for volume in volumes:
        assert volume in compose["volumes"], f"{volume} must be a named volume"


def test_the_ui_reads_every_ledger_read_only(compose):
    """Belt to server/live.py's mode=ro braces."""
    mounts = compose["services"]["web"]["volumes"]
    for name in TRADERS[:2]:
        volume = _state_volume(compose["services"][name])
        mount = next(m for m in mounts if m.startswith(f"{volume}:"))
        assert mount.endswith(":ro"), mount


def test_the_ui_sees_the_backups_without_being_able_to_touch_them(compose):
    """The Warehouse tab reports the newest archive; only `backup` writes them."""
    web = compose["services"]["web"]
    (mount,) = [m for m in web["volumes"] if m.split(":")[-2:-1] == ["/app/backups"]]
    assert mount.endswith(":ro"), mount
    assert web["environment"]["VAI_BACKUP_DIR"] == "/app/backups"
    backup = compose["services"]["backup"]["volumes"]
    assert mount.removesuffix(":ro") in backup


def test_the_live_page_controls_each_trader_through_its_own_directory(compose):
    """config/deployments.yaml is the page's map of the deployments, in the
    web container's paths. Each entry must be the service it names: its
    config, its ledger (read-only in `web`), and a control volume the trader
    mounts as its own and `web` mounts read-write -- the only thing `web`
    writes beside a trading loop. The image must have every mount point, or
    the volume comes up owned by root."""
    registry = yaml.safe_load((ROOT / "config" / "deployments.yaml").read_text())["deployments"]
    assert set(registry) == {"paper-ultimate", "paper", "live", "fidelity"}
    web = compose["services"]["web"]
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    for deployment_id, entry in registry.items():
        service = compose["services"][entry["service"]]
        environment = service["environment"]
        assert "/app/" + entry["config"] == environment["VAI_CONFIG"], deployment_id

        ledger = _state_volume(service)
        (seen,) = [m for m in web["volumes"] if m.startswith(f"{ledger}:")]
        assert seen.endswith(":ro"), seen
        assert (
            entry["state_db"] == seen.split(":")[1] + "/" + Path(environment["VAI_STATE_DB"]).name
        )

        assert environment["VAI_CONTROL_DIR"] == "/app/control"
        (own,) = [m for m in service["volumes"] if m.endswith(":/app/control")]
        volume = own.split(":")[0]
        assert volume in compose["volumes"], f"{volume} must be a named volume"
        assert f"{volume}:{entry['control_dir']}" in web["volumes"], deployment_id
        assert entry["control_dir"] in dockerfile, f"no mount point for {entry['control_dir']}"
    assert "/app/control " in dockerfile


def test_fidelity_runs_only_by_name_on_this_hosts_network_with_its_own_ledger(compose):
    """Real money through the browser extension. Host networking, so the
    bridge's allow list sees the browser's real address; its own ledger and
    control volumes, backed up like the others; its config (it names the
    account) read from the host, never baked into the image."""
    services = compose["services"]
    fidelity = services["fidelity"]
    assert fidelity["profiles"] == ["fidelity"]
    assert fidelity["network_mode"] == "host"
    assert "ports" not in fidelity
    assert fidelity["restart"] == "unless-stopped" and fidelity["oom_score_adj"] < 0
    ledger = _state_volume(fidelity)
    assert ledger == "state_fidelity" and ledger in compose["volumes"]
    others = {_state_volume(services[name]) for name in TRADERS}
    assert ledger not in others, "never another deployment's ledger"
    assert "./config:/app/config:ro" in fidelity["volumes"]
    assert any(
        m.startswith(f"{ledger}:") and m.endswith(":ro") for m in services["backup"]["volumes"]
    )
    dockerignore = (ROOT / ".dockerignore").read_text(encoding="utf-8").splitlines()
    assert "config/fidelity_live.yaml" in dockerignore, "the account stays out of the image"


def test_the_fidelity_bridge_stays_up_and_only_its_trader_can_reach_it(compose):
    """fidelity_gateway/bridge/host.py: the extension's connection outlives
    every session. Its socket is in a volume only it and the Fidelity trader
    mount -- the web server must never be able to reach Fidelity -- and its
    status, events and the Live page's check_connection go through the
    deployment's control volume, which the page reads. It reads the trader's
    ledger for the book, through a read-only mount of that trader's state."""
    services = compose["services"]
    host = services["fidelity-bridge"]
    trader = services["fidelity"]
    assert host["profiles"] == ["fidelity"] and host["network_mode"] == "host"
    assert host["restart"] == "unless-stopped" and "ports" not in host
    assert host["entrypoint"] == ["python", "-m", "fidelity_gateway.bridge", "host"]
    assert (
        host["command"][host["command"].index("--config") + 1] == "/app/config/fidelity_live.yaml"
    )
    assert "./config:/app/config:ro" in host["volumes"]
    # The book the phone shows (fidelity_gateway/bridge/book.py) reads the
    # trader's ledger, so the bridge mounts the trader's own state volume --
    # read-only, so the trader stays the ledger's only writer -- and no other.
    trader_state = next(m for m in trader["volumes"] if m.split(":")[1] == "/app/state")
    host_state = [m for m in host["volumes"] if m.split(":")[1] == "/app/state"]
    assert host_state == [f"{trader_state.split(':')[0]}:/app/state:ro"], "the ledger, read-only"
    assert host["environment"]["VAI_STATE_DB"] == trader["environment"]["VAI_STATE_DB"]

    socket_path = host["environment"]["VAI_BRIDGE_SOCKET"]
    assert trader["environment"]["VAI_BRIDGE_SOCKET"] == socket_path
    socket_dir = str(Path(socket_path).parent)
    (mount,) = [m for m in host["volumes"] if m.split(":")[1] == socket_dir]
    volume = mount.split(":")[0]
    assert volume in compose["volumes"] and f"{volume}:{socket_dir}" in trader["volumes"]
    for name, service in services.items():
        if name not in ("fidelity", "fidelity-bridge"):
            assert not any(m.startswith(f"{volume}:") for m in service.get("volumes", [])), name
    assert socket_dir in (ROOT / "Dockerfile").read_text(encoding="utf-8")

    control = next(m for m in trader["volumes"] if m.endswith(":/app/control"))
    assert control in host["volumes"] and host["environment"]["VAI_CONTROL_DIR"] == "/app/control"
    assert host["environment"]["VAI_DEPLOYMENT"] == trader["environment"]["VAI_DEPLOYMENT"]


def test_the_ui_is_published_on_loopback_unless_asked(compose):
    """It has no authentication and serves balances, cost bases and the halt."""
    (port,) = compose["services"]["web"]["ports"]
    assert port.startswith("${VAI_WEB_BIND:-127.0.0.1}:"), port


def test_trading_loops_restart_stop_gracefully_and_survive_memory_pressure(compose):
    for name in TRADERS:
        service = compose["services"][name]
        assert service["restart"] == "unless-stopped"
        # The supervisor waits up to 120s for the loop to settle.
        assert service["stop_grace_period"] in ("3m", "4m", "5m")
        assert service["oom_score_adj"] < 0


def test_the_scripts_and_configs_compose_names_exist(compose):
    """A renamed script surfaces as a container that exits at once, which
    reads like a crash rather than a typo."""
    for name, service in compose["services"].items():
        for part in service.get("entrypoint", []):
            if part.startswith("/app/"):
                assert (ROOT / part.removeprefix("/app/")).exists(), f"{name}: {part}"
        config = service.get("environment", {}).get("VAI_CONFIG")
        if config:
            path = ROOT / config.removeprefix("/app/")
            # A config that names an account is git-ignored; its template
            # is what the repository carries (config/fidelity_live.yaml).
            template = path.with_name(path.name + ".example")
            assert path.exists() or template.exists(), f"{name}: {config}"


def test_every_trading_config_builds_for_live(compose):
    """The live rules (live_algorithm.build_strategy) are checked at start-up;
    a config that breaks them would only surface as a loop that never starts."""
    from engine.core.config import BacktestConfig
    from research.strategies.live_algorithm import build_strategy
    from research.strategies.strategy_registry import STRATEGIES

    for name in TRADERS:
        path = compose["services"][name]["environment"]["VAI_CONFIG"]
        config = BacktestConfig.from_yaml(str(ROOT / path.removeprefix("/app/")))
        config.validate()
        assert config.live.enabled, name
        assert config.live.paper_trading is (name != "live"), name
        build_strategy(config, STRATEGIES)


def test_the_session_loop_only_passes_flags_the_supervisor_accepts():
    """THE JOIN MOST LIKELY TO ROT. Asks the supervisor's own parser rather
    than keeping a second list here that could go stale the same way."""
    import io
    from contextlib import redirect_stdout

    from tools.market_hours_supervisor import parse_args

    buffer = io.StringIO()
    with redirect_stdout(buffer), pytest.raises(SystemExit):
        parse_args(["--help"])
    help_text = buffer.getvalue()

    used = {word for word in LOOP.read_text(encoding="utf-8").split() if word.startswith("--")}
    assert used, "the loop passes no flags at all -- this test would prove nothing"
    for flag in sorted(used):
        assert flag in help_text, f"{flag} is passed by docker_session_loop.sh but not accepted"


def test_the_forecast_database_is_backed_up(compose):
    """Every risk report checked lives only there: the loop names it, and
    `backup` mounts the warehouse that holds it."""
    assert "/app/warehouse/forecasts/risk_reports.db" in BACKUP_LOOP.read_text(encoding="utf-8")
    assert "./warehouse:/app/warehouse:ro" in compose["services"]["backup"]["volumes"]


def test_the_backup_loop_only_passes_flags_the_backup_tool_accepts():
    from tools.backup_databases import build_parser

    help_text = build_parser().format_help()
    loop = BACKUP_LOOP.read_text(encoding="utf-8")
    backup, mirror = loop.split("mirror() {", 1)
    used = {word.strip('"') for word in backup.split() if word.startswith(("--", '"--'))}
    assert {"--db", "--out-dir", "--keep", "--local-only", "--remote-host"} <= used
    for flag in sorted(used):
        assert flag in help_text, f"{flag} is passed by docker_backup_loop.sh but not accepted"
    # The mirror's call, against tools/mirror_files.py's own parser.
    from tools.mirror_files import main

    mirrored = {
        word.strip('"')
        for word in mirror.split()
        if word.startswith(("--", '"--')) and len(word.strip('"')) > 2  # not a dash in prose
    }
    assert mirrored == {"--source", "--dest"}
    with pytest.raises(SystemExit) as shown:
        main(["--help"])
    assert shown.value.code == 0


def test_the_backup_service_mirrors_the_run_history_read_only(compose):
    """The archive holds the databases; the run history and the warehouse's
    Parquet are mirrored beside it, read through read-only mounts."""
    service = compose["services"]["backup"]
    assert "./output:/app/output:ro" in service["volumes"]
    assert "./warehouse:/app/warehouse:ro" in service["volumes"]
    assert "tools/mirror_files.py" in BACKUP_LOOP.read_text(encoding="utf-8")


def test_the_market_data_service_writes_only_the_warehouse_with_the_flags_it_accepts(compose):
    """It needs the bar lake and Alpaca's market data, nothing that trades:
    no ledger and no control directory, and a command its own parser takes."""
    from tools.refresh_warehouse import build_parser

    service = compose["services"]["market-data"]
    assert service["volumes"] == ["./warehouse:/app/warehouse"]
    assert service["restart"] == "unless-stopped"
    command = [part.replace("${VAI_REFRESH_AT:-20:30}", "20:30") for part in service["command"]]
    build_parser().parse_args(command)
    help_text = build_parser().format_help()
    assert all(flag in help_text for flag in command if flag.startswith("--"))


def test_the_market_inputs_service_writes_where_the_traders_read(compose):
    """It keeps the outside series a strategy's risk governor reads, and
    the earnings calendar the event table loads. It writes ./data (which
    every trader mounts read-only) and the warehouse, holds no key file --
    the SEC contact comes from the environment, never from this file -- and
    takes a command its own parser accepts."""
    from tools.refresh_external import build_parser

    service = compose["services"]["market-inputs"]
    assert service["volumes"] == ["./data:/app/data", "./warehouse:/app/warehouse"]
    assert service["environment"]["VAI_EXTERNAL_DIR"] == "/app/data/external"
    assert service["environment"]["VAI_SEC_CONTACT"] == "${VAI_SEC_CONTACT:-}"
    assert "env_file" not in service
    assert service["restart"] == "unless-stopped"
    for name in TRADERS:
        assert "./data:/app/data:ro" in compose["services"][name]["volumes"], name
    command = [
        part.replace("${VAI_EXTERNAL_AT:-20:45}", "20:45").replace(
            "${VAI_EXTERNAL_AT_2:-07:30}", "07:30"
        )
        for part in service["command"]
    ]
    args = build_parser().parse_args(command)
    assert args.daily == ["20:45", "07:30"]
    assert str(args.earnings_file) == "/app/data/earnings_releases_derived.csv"


def test_the_forecast_service_writes_only_through_the_live_pages_own_routes(compose):
    """It makes each morning's risk report on its own image (Chronos-2), and
    keeps and applies it through `web`'s routes -- the Live page's Check and
    Apply -- so it mounts nothing it writes but the model's weights: no
    ledger, no control directory, no warehouse, no key file. It reads the
    outside data read-only, for the EDGAR earnings reaction file
    (research/forecast_generator/events.py). Its command is one its own
    parser takes, before the last try."""
    from tools.forecast_morning import LAST_TRY, build_parser

    service = compose["services"]["forecast"]
    assert service["build"]["target"] == "forecast"
    assert service["image"] == "volatility-ai:forecast" != compose["services"]["web"]["image"]
    assert service["volumes"] == [
        "hf_cache:/app/hf-cache",
        "./data/external:/app/data/external:ro",
    ]
    assert service["environment"]["VAI_EXTERNAL_DIR"] == "/app/data/external"
    assert "hf_cache" in compose["volumes"]
    assert "env_file" not in service and "profiles" not in service
    assert service["environment"]["VAI_WEB_URL"] == "http://web:8000"
    assert service["restart"] == "unless-stopped"
    command = [part.replace("${VAI_FORECAST_AT:-07:45}", "07:45") for part in service["command"]]
    args = build_parser().parse_args(command)
    assert args.daily == ["07:45"] and not args.no_apply and not args.dry_run
    assert all(t < f"{LAST_TRY:%H:%M}" for t in args.daily)


def test_a_bare_docker_build_is_still_the_deployed_app():
    """The Dockerfile's last stage is what `docker build .` makes; the
    research and forecast images are targets of their own, before it."""
    stages = [
        line.split()[-1]
        for line in (ROOT / "Dockerfile").read_text(encoding="utf-8").splitlines()
        if line.startswith("FROM ")
    ]
    assert stages[-1] == "app"
    assert {"research", "forecast"} <= set(stages[:-1])


def test_the_tracking_service_reads_what_the_ui_reads_and_writes_only_its_record(compose):
    """It compares each deployment's journals with a backtest: every ledger
    folder and control directory `web` mounts, at the same paths (so
    config/deployments.yaml names them for both), all read-only; two
    writable folders, its own record and the forecast database's (closes
    and scores, research/risk_overlay/forecasts.py) -- never the rest of
    the warehouse; and a command its parser takes."""
    from tools.track_live import build_parser

    service = compose["services"]["tracking"]
    web = compose["services"]["web"]["volumes"]
    writable = [m for m in service["volumes"] if not m.endswith(":ro")]
    assert writable == [
        "./warehouse/forecasts:/app/warehouse/forecasts",
        "./output/tracking:/app/output/tracking",
    ]
    assert "./warehouse:/app/warehouse:ro" in service["volumes"]
    for mount in web:
        source, target = mount.split(":")[:2]
        if target.startswith(("/app/state", "/app/controls/")):
            assert f"{source}:{target}:ro" in service["volumes"], mount
    assert "env_file" not in service
    command = [part.replace("${VAI_TRACKING_AT:-20:40}", "20:40") for part in service["command"]]
    args = build_parser().parse_args(command)
    assert args.all and args.daily == "20:40"


def test_tzdata_is_a_declared_dependency():
    """NOT optional: engine/data/fomc_calendar does ZoneInfo("America/New_York")
    at import, and slim images ship no /usr/share/zoneinfo."""
    assert "tzdata" in (ROOT / "requirements.txt").read_text(encoding="utf-8")
    assert "tzdata" in (ROOT / "Dockerfile").read_text(encoding="utf-8")


def test_the_loop_checks_for_the_timezone_database_and_waits_between_sessions():
    text = LOOP.read_text(encoding="utf-8")
    assert "ZoneInfo" in text and "tzdata" in text
    assert "sleep" in text and "VAI_IDLE_SECONDS" in text


def test_the_deployment_guide_leads_with_stopping_the_other_host():
    """Two hosts on one account diverge the ledger, and the ordering of the
    guide is the only thing preventing it."""
    guide = (ROOT / "docs" / "DEPLOY.md").read_text(encoding="utf-8")
    assert guide.index("Stop every other host") < guide.index("docker compose up")


# -- the session loop end to end, with a stand-in supervisor ----------------

# Each start is a line in $MARKERS/runs. The first $FAIL_FIRST starts exit 1
# at once; any other runs until SIGTERM, which it takes gracefully.
_STUB = """#!/bin/sh
[ "$1" = "-c" ] && exit 0
echo run >> "$MARKERS/runs"
[ "$(grep -c . "$MARKERS/runs")" -le "${FAIL_FIRST:-0}" ] && exit 1
echo started > "$MARKERS/started"
trap 'echo graceful > "$MARKERS/stopped"; exit 0' TERM
while :; do sleep 0.05; done
"""


def _wait_for(path: Path, seconds: float = 10.0) -> bool:
    deadline = time.time() + seconds
    while time.time() < deadline:
        if path.exists():
            return True
        time.sleep(0.05)
    return False


def _start_loop(tmp_path: Path, **env: str) -> tuple[subprocess.Popen, Path]:
    """The real session loop, with the stub as its `python`. Returns the
    process and the directory the stub leaves its markers in."""
    bin_dir, markers = tmp_path / "bin", tmp_path / "markers"
    bin_dir.mkdir()
    markers.mkdir()
    stub = bin_dir / "python"
    stub.write_text(_STUB)
    stub.chmod(0o755)
    env = {
        **os.environ,
        "PATH": f"{bin_dir}:{os.environ['PATH']}",
        "MARKERS": str(markers),
        "VAI_CONFIG_POLL_SECONDS": "0.05",
        **env,
    }
    loop = subprocess.Popen(
        ["/bin/sh", str(LOOP)], cwd=ROOT, env=env, stdout=subprocess.PIPE, text=True
    )
    return loop, markers


def _stop(loop: subprocess.Popen) -> str:
    """docker stop: SIGTERM to the shell. Returns everything it printed."""
    loop.send_signal(signal.SIGTERM)
    out, _ = loop.communicate(timeout=10)
    return out


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX signals and /bin/sh")
def test_docker_stop_reaches_the_supervisor_as_a_graceful_stop(tmp_path):
    """docker stop signals PID 1, the shell; a shell forwards nothing by
    itself, so the trading loop used to be killed mid-tick when the grace
    period ran out."""
    config = tmp_path / "config.yaml"
    config.write_text("live: {}\n")
    loop, markers = _start_loop(tmp_path, VAI_CONFIG=str(config))
    try:
        assert _wait_for(markers / "started"), "the supervisor never started"
        out = _stop(loop)
    finally:
        loop.kill()
    assert (markers / "stopped").read_text().strip() == "graceful"
    assert loop.returncode == 0
    assert "[loop] stop requested" in out and out.rstrip().endswith("[loop] stopped")


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX signals and /bin/sh")
def test_a_config_that_does_not_exist_yet_is_waited_for(tmp_path):
    """The Fidelity service can be started before its config is written (it
    names the account, so it is never committed). That used to fail a session
    with a traceback every VAI_IDLE_SECONDS; the loop now says once what it
    is waiting for, and starts when the file appears."""
    config = tmp_path / "fidelity_live.yaml"
    loop, markers = _start_loop(tmp_path, VAI_CONFIG=str(config))
    try:
        assert not _wait_for(markers / "runs", 0.5), "the supervisor ran without its config"
        config.write_text("live: {}\n")
        assert _wait_for(markers / "started"), "it never started once the config was there"
        out = _stop(loop)
    finally:
        loop.kill()
    assert out.count("does not exist yet") == 1, out
    assert loop.returncode == 0


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX signals and /bin/sh")
def test_a_failed_session_is_tried_again_as_soon_as_the_config_changes(tmp_path):
    """A config being written for the first time fails on its mistakes, and
    the fix should not wait out VAI_IDLE_SECONDS to be tried."""
    config = tmp_path / "fidelity_live.yaml"
    config.write_text("live: {broker: fidelity}\n")
    loop, markers = _start_loop(
        tmp_path, VAI_CONFIG=str(config), VAI_IDLE_SECONDS="3600", FAIL_FIRST="1"
    )
    try:
        assert _wait_for(markers / "runs"), "the supervisor never started"
        assert not _wait_for(markers / "started", 0.5), "it tried again with nothing changed"
        config.write_text("live: {broker: fidelity, enabled: true}\n")
        assert _wait_for(markers / "started"), "the changed config was never tried"
        out = _stop(loop)
    finally:
        loop.kill()
    assert "supervisor exited with 1" in out and "changed; trying again" in out, out


def test_sigterm_takes_the_supervisors_ctrl_c_path():
    """run_session stops the trading loop on KeyboardInterrupt; SIGTERM must
    arrive as one."""
    from tools.market_hours_supervisor import _interrupt

    with pytest.raises(KeyboardInterrupt):
        _interrupt(signal.SIGTERM, None)


def test_paper_ultimate_reads_the_risk_reports_and_cannot_write_them(compose):
    """A forecast_harvest profile with forecast_from_db reads the session's
    report from the forecast database; the paper trader only ever reads it."""
    volumes = compose["services"]["paper-ultimate"]["volumes"]
    assert "./warehouse/forecasts:/app/warehouse/forecasts:ro" in volumes
    assert not any(m.startswith("./warehouse") and not m.endswith(":ro") for m in volumes)
