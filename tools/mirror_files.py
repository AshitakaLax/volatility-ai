"""Mirror the run history and the warehouse's files onto the backup disk.

The `backup` service's second job, after tools/backup_databases.py's
archive. That archive holds the ledgers and the databases. It does not hold
what every simulation leaves behind: the run history (output/runs, each run
as it finished), the queue's checkpoints, the candidates and the warehouse's
Parquet (each simulation's trades, the bars). Those live on one disk, and the
owner keeps every simulation so that it can be reproduced.

A one-way, incremental copy:

  * a file is copied when the mirror has no file there or one whose size or
    modification time differs, into a temporary name first and renamed over,
    so a half-copied file is never left under its own name;
  * nothing is deleted from the mirror: a run deleted on purpose stays in it
    (prune the mirror by hand if that is wanted);
  * databases (*.db, *.duckdb and their journals) are left out, as the
    archive takes them with a consistent online copy and a live file copied
    byte by byte can be torn;
  * it stops copying, and says so, before the destination's free space falls
    below a floor. The default backup disk also holds Docker's data, the
    ledgers' volumes included: filling it would stop the traders writing;
  * a file that vanishes or cannot be read is counted and passed over, never
    the end of the run, and the next run tries it again.

    python tools/mirror_files.py --source output=/app/output \\
        --source warehouse=/app/warehouse --dest /app/backups/mirror

Each source is copied under its name (mirror/output/..., mirror/warehouse/...).
MIRROR.json in the destination records the last run. Exit 0 when everything
is mirrored, 1 when some files failed, 3 when it stopped at the floor.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass, field
from fnmatch import fnmatch
from pathlib import Path

#: Left out unless --no-default-excludes: the archive copies databases safely,
#: and derived run files are rebuilt from each run's archive when missing
#: (server/history.py).
DEFAULT_EXCLUDES: tuple[str, ...] = (
    "*.db",
    "*.db-wal",
    "*.db-shm",
    "*.db-journal",
    "*.duckdb",
    "*.duckdb.wal",
    "*.lock",
    "output/runs/derived/*",
)
DEFAULT_MIN_FREE_GB = 50.0
STATUS_FILE = "MIRROR.json"
_TMP_SUFFIX = ".mirror-tmp"

EXIT_OK, EXIT_ERRORS, EXIT_FLOOR = 0, 1, 3


@dataclass
class MirrorReport:
    copied: int = 0
    copied_bytes: int = 0
    unchanged: int = 0
    excluded: int = 0
    vanished: int = 0
    errors: list[str] = field(default_factory=list)
    stopped_at_floor: bool = False
    free_bytes: int | None = None
    seconds: float = 0.0

    @property
    def exit_code(self) -> int:
        if self.stopped_at_floor:
            return EXIT_FLOOR
        return EXIT_ERRORS if self.errors else EXIT_OK


def excluded(relative: str, patterns: Iterable[str]) -> bool:
    """`relative` is '<source name>/<path inside it>'. A pattern matches
    either that whole path or the file's own name."""
    name = relative.rsplit("/", 1)[-1]
    return any(fnmatch(relative, p) or fnmatch(name, p) for p in patterns)


def _files(root: Path) -> Iterable[Path]:
    """Every regular file under `root`, symlinks not followed or copied."""
    for directory, dirs, names in os.walk(root, followlinks=False):
        dirs.sort()
        for name in sorted(names):
            path = Path(directory, name)
            if not path.is_symlink():
                yield path


def _same(src: os.stat_result, dest: Path) -> bool:
    try:
        have = dest.stat()
    except OSError:
        return False
    return have.st_size == src.st_size and have.st_mtime_ns == src.st_mtime_ns


def mirror(
    sources: list[tuple[str, Path]],
    dest: Path,
    *,
    excludes: Iterable[str] = DEFAULT_EXCLUDES,
    min_free_bytes: int = int(DEFAULT_MIN_FREE_GB * 1024**3),
    free_bytes: Callable[[Path], int] | None = None,
    log: Callable[[str], None] = print,
) -> MirrorReport:
    """Copy each (name, root) under dest/name. See the module docstring."""
    free = free_bytes or (lambda path: shutil.disk_usage(path).free)
    patterns = tuple(excludes)
    report = MirrorReport()
    started = time.monotonic()
    dest.mkdir(parents=True, exist_ok=True)
    for name, root in sources:
        if not root.is_dir():
            report.errors.append(f"{name}: {root} is not a directory")
            continue
        for path in _files(root):
            relative = f"{name}/{path.relative_to(root).as_posix()}"
            if excluded(relative, patterns):
                report.excluded += 1
                continue
            try:
                stat = path.stat()
            except FileNotFoundError:
                report.vanished += 1
                continue
            except OSError as exc:
                report.errors.append(f"{relative}: {exc}")
                continue
            target = dest / relative
            if _same(stat, target):
                report.unchanged += 1
                continue
            if free(dest) - stat.st_size < min_free_bytes:
                report.stopped_at_floor = True
                log(
                    f"[mirror] STOPPED: copying {relative} would leave less than "
                    f"{min_free_bytes / 1024**3:.0f} GB free on {dest}"
                )
                break
            tmp = target.with_name(target.name + _TMP_SUFFIX)
            try:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, tmp)
                os.utime(tmp, ns=(stat.st_atime_ns, stat.st_mtime_ns))
                os.replace(tmp, target)
            except FileNotFoundError:
                tmp.unlink(missing_ok=True)
                report.vanished += 1
                continue
            except OSError as exc:
                tmp.unlink(missing_ok=True)
                report.errors.append(f"{relative}: {exc}")
                continue
            report.copied += 1
            report.copied_bytes += stat.st_size
        if report.stopped_at_floor:
            break
    report.free_bytes = free(dest)
    report.seconds = round(time.monotonic() - started, 1)
    return report


def write_status(dest: Path, report: MirrorReport, sources: list[tuple[str, Path]]) -> None:
    """MIRROR.json: the last run, for a person or a page to read."""
    body = {
        "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "sources": {name: str(root) for name, root in sources},
        **asdict(report),
        "errors": report.errors[:50],
        "error_count": len(report.errors),
        "exit_code": report.exit_code,
    }
    tmp = dest / (STATUS_FILE + _TMP_SUFFIX)
    tmp.write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, dest / STATUS_FILE)


def _source(text: str) -> tuple[str, Path]:
    name, sep, path = text.partition("=")
    if not sep or not name or "/" in name:
        raise argparse.ArgumentTypeError(f"--source takes NAME=PATH, not {text!r}")
    return name, Path(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--source", type=_source, action="append", required=True)
    parser.add_argument("--dest", type=Path, required=True)
    parser.add_argument("--exclude", action="append", default=[], help="an fnmatch pattern")
    parser.add_argument("--no-default-excludes", action="store_true")
    parser.add_argument(
        "--min-free-gb",
        type=float,
        default=float(os.environ.get("VAI_MIRROR_MIN_FREE_GB", DEFAULT_MIN_FREE_GB)),
    )
    args = parser.parse_args(argv)
    patterns = [*(() if args.no_default_excludes else DEFAULT_EXCLUDES), *args.exclude]
    report = mirror(
        args.source,
        args.dest,
        excludes=patterns,
        min_free_bytes=int(args.min_free_gb * 1024**3),
    )
    write_status(args.dest, report, args.source)
    print(
        f"[mirror] {report.copied} copied ({report.copied_bytes / 1024**3:.2f} GB), "
        f"{report.unchanged} unchanged, {report.excluded} left out, {report.vanished} "
        f"vanished, {len(report.errors)} failed, in {report.seconds:.0f}s; "
        f"{(report.free_bytes or 0) / 1024**3:.0f} GB free on {args.dest}"
    )
    for line in report.errors[:20]:
        print(f"[mirror]   failed: {line}")
    return report.exit_code


if __name__ == "__main__":
    sys.exit(main())
