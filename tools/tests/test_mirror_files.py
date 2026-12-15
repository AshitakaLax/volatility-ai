"""tools/mirror_files.py: the backup service's copy of the run history and
the warehouse's files. Copies what is new or changed and nothing else,
never deletes from the mirror, leaves databases to the archive, and stops
before the backup disk (Docker's disk too) runs out."""

from __future__ import annotations

import json
import os

from tools.mirror_files import (
    DEFAULT_EXCLUDES,
    EXIT_ERRORS,
    EXIT_FLOOR,
    EXIT_OK,
    STATUS_FILE,
    excluded,
    main,
    mirror,
)

PLENTY = lambda _path: 10**15  # noqa: E731 - a disk that never fills


def _write(path, text="x", mtime=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    if mtime is not None:
        os.utime(path, (mtime, mtime))
    return path


def _sources(tmp_path):
    out, wh = tmp_path / "output", tmp_path / "warehouse"
    _write(out / "runs" / "a.json", "run a")
    _write(out / "runs" / "derived" / "a.npz", "rebuildable")
    _write(wh / "executions" / "simulation_id=1" / "part.parquet", "trades")
    _write(wh / "sim_results.duckdb", "live database")
    _write(wh / "forecasts" / "risk_reports.db", "live database")
    return [("output", out), ("warehouse", wh)]


def test_it_copies_files_and_leaves_databases_and_derived_files_to_others(tmp_path):
    sources, dest = _sources(tmp_path), tmp_path / "mirror"
    report = mirror(sources, dest, free_bytes=PLENTY, log=lambda _: None)
    assert (dest / "output/runs/a.json").read_text() == "run a"
    assert (dest / "warehouse/executions/simulation_id=1/part.parquet").read_text() == "trades"
    assert not (dest / "warehouse/sim_results.duckdb").exists()
    assert not (dest / "warehouse/forecasts/risk_reports.db").exists()
    assert not (dest / "output/runs/derived").exists()
    assert (report.copied, report.excluded, report.exit_code) == (2, 3, EXIT_OK)


def test_a_second_run_copies_only_what_changed(tmp_path):
    sources, dest = _sources(tmp_path), tmp_path / "mirror"
    mirror(sources, dest, free_bytes=PLENTY, log=lambda _: None)
    _write(tmp_path / "output/runs/a.json", "run a, rewritten", mtime=2_000_000_000)
    _write(tmp_path / "output/runs/b.json", "run b")
    again = mirror(sources, dest, free_bytes=PLENTY, log=lambda _: None)
    assert (again.copied, again.unchanged) == (2, 1)
    assert (dest / "output/runs/a.json").read_text() == "run a, rewritten"
    # The copy keeps the source's modification time, so the next run skips it.
    assert (dest / "output/runs/a.json").stat().st_mtime_ns == (
        (tmp_path / "output/runs/a.json").stat().st_mtime_ns
    )
    assert mirror(sources, dest, free_bytes=PLENTY, log=lambda _: None).copied == 0


def test_nothing_is_deleted_from_the_mirror(tmp_path):
    sources, dest = _sources(tmp_path), tmp_path / "mirror"
    mirror(sources, dest, free_bytes=PLENTY, log=lambda _: None)
    (tmp_path / "output/runs/a.json").unlink()
    mirror(sources, dest, free_bytes=PLENTY, log=lambda _: None)
    assert (dest / "output/runs/a.json").read_text() == "run a"


def test_it_stops_before_the_backup_disk_falls_below_the_floor(tmp_path):
    sources, dest = _sources(tmp_path), tmp_path / "mirror"
    lines = []
    report = mirror(sources, dest, min_free_bytes=100, free_bytes=lambda _p: 102, log=lines.append)
    # 102 free, a 5-byte file would leave 97: under the floor, so nothing is copied.
    assert report.copied == 0 and report.stopped_at_floor
    assert report.exit_code == EXIT_FLOOR
    assert "STOPPED" in lines[0]
    assert not any(p.is_file() for p in dest.rglob("*"))


def test_links_are_not_followed_and_a_missing_source_is_reported(tmp_path):
    out = tmp_path / "output"
    _write(out / "runs" / "a.json")
    (out / "elsewhere").symlink_to(tmp_path)  # would loop if followed
    report = mirror(
        [("output", out), ("warehouse", tmp_path / "absent")],
        tmp_path / "mirror",
        free_bytes=PLENTY,
        log=lambda _: None,
    )
    assert report.copied == 1
    assert report.exit_code == EXIT_ERRORS and "absent" in report.errors[0]


def test_patterns_match_the_path_or_the_name():
    assert excluded("warehouse/sim_results.duckdb", DEFAULT_EXCLUDES)
    assert excluded("output/runs/derived/index.json", DEFAULT_EXCLUDES)
    assert not excluded("output/runs/abc.json", DEFAULT_EXCLUDES)
    assert not excluded("warehouse/ohlcv/ticker=TQQQ/year=2026/data.parquet", DEFAULT_EXCLUDES)


def test_the_command_writes_its_status_beside_the_mirror(tmp_path, capsys):
    out = tmp_path / "output"
    _write(out / "runs" / "a.json")
    dest = tmp_path / "mirror"
    code = main(["--source", f"output={out}", "--dest", str(dest), "--min-free-gb", "0"])
    status = json.loads((dest / STATUS_FILE).read_text())
    assert code == EXIT_OK and status["copied"] == 1 and status["exit_code"] == 0
    assert status["sources"] == {"output": str(out)}
    assert "1 copied" in capsys.readouterr().out
