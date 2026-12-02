"""research/catalog/registry.py -- every ledger ID is mapped, once, to code
that exists (or to a reason it has none); docs/algorithms/ agrees with it."""

from __future__ import annotations

import csv
import re
from pathlib import Path

import pytest

from research.catalog.registry import (
    CATALOG_ALIASES,
    CATALOG_VARIANTS,
    ENTRIES,
    LEAD_NOTES,
    LEADS,
    REGISTRY,
    implementations,
    resolve,
)

ROOT = Path(__file__).resolve().parents[2]
LEDGER = ROOT / "docs" / "algorithm_ledger.md"
PAGES = ROOT / "docs" / "algorithms"
STATUS = PAGES / "implementation_status.csv"
ID = r"[A-Z]+(?:-[A-Z]+)?\d+[a-z]?"
DASH = chr(0x2013)  # the ledger writes ID ranges with an en dash


def _status_rows() -> list[dict[str, str]]:
    with STATUS.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _split_refs(field: str) -> list[str]:
    """implementation_status.csv's ';'- or whitespace-separated lists: ledger IDs,
    or 'module:qualname', 'package.module' and 'tools/x.py' references."""
    return [r for r in re.split(r"[;\s]+", field) if r]


def _ledger_ids() -> set[str]:
    text = LEDGER.read_text(encoding="utf-8")
    rows = set(re.findall(rf"^\|\s*({ID})\s*\|", text, re.M))
    heads = set(re.findall(rf"^### ({ID})[.{DASH}]", text, re.M))
    ranges = re.findall(rf"^### ([A-Z]+)(\d+){DASH}[A-Z]*(\d+)\.", text, re.M)
    for prefix, lo, hi in ranges:
        rows |= {f"{prefix}{i}" for i in range(int(lo), int(hi) + 1)}
    return rows | heads


def test_every_ledger_id_is_registered_exactly_once():
    ids = [e.ledger_id for e in ENTRIES]
    assert len(ids) == len(set(ids))
    missing = _ledger_ids() - set(ids)
    assert not missing, f"ledger IDs without a registry entry: {sorted(missing)}"
    extra = set(ids) - _ledger_ids()
    assert not extra, f"registry IDs not in the ledger: {sorted(extra)}"


def test_every_entry_has_code_or_a_reason():
    for e in ENTRIES:
        assert e.implementations or e.note, e.ledger_id


def _all_refs():
    for e in ENTRIES:
        yield from e.implementations
    for refs in (*CATALOG_VARIANTS.values(), *LEADS.values()):
        yield from refs


@pytest.mark.parametrize("ref", sorted(set(_all_refs())))
def test_every_reference_resolves(ref):
    if ref.endswith(".py"):
        assert (ROOT / ref).is_file(), ref
    else:
        obj = resolve(ref)
        assert obj is not None


def test_aliases_and_leads_point_at_known_entries():
    for code, targets in CATALOG_ALIASES.items():
        assert targets and all(t in REGISTRY for t in targets), code
    for lead, refs in LEADS.items():
        assert refs or lead in LEAD_NOTES, lead


def test_implementations_helper():
    objs = implementations("C-RJ5")
    assert callable(objs[0]) and objs[0].__name__ == "ghost_trader"


@pytest.mark.parametrize(
    "ref", sorted({r for row in _status_rows() for r in _split_refs(row["code"])})
)
def test_every_status_code_reference_resolves(ref):
    """docs/algorithms/implementation_status.csv names code that exists."""
    if ref.endswith(".py"):
        assert (ROOT / ref).is_file(), ref
    else:
        assert resolve(ref) is not None


def test_every_ledger_id_in_the_status_file_is_registered():
    cited = {i for row in _status_rows() for i in _split_refs(row["ledger"])}
    assert cited - set(REGISTRY) == set()


def test_every_algorithm_page_is_a_registered_entry():
    """Each page in docs/algorithms/ is the long form of one ledger entry."""
    for page in sorted(PAGES.glob("*.md")):
        if page.name in ("README.md", "INDEX.md"):  # INDEX.md: tools/algorithm_index.py
            continue
        m = re.search(rf"\*\*Ledger ID ({ID})\*\*", page.read_text(encoding="utf-8"))
        assert m and m.group(1) in REGISTRY, page.name
