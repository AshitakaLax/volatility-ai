"""Every relative link in the documentation points at a file that exists.

docs/ is mostly cross-references: research logs cite each other, the
algorithm ledger links each entry's page, and every guide links the docs.
Pages get removed (the 2026-12-02 cleanup removed over 600), so a dead link
should fail here rather than in a reader's hands. Links with a scheme
(https:, mailto:), bare anchors and anything inside a fenced code block are
not checked; anchors within a file are not checked either.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = ("engine", "research", "fidelity_gateway", "server", "web", "tools", "config", "tests")
LINK = re.compile(r"(?<!!)\[[^\[\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def _documents() -> list[Path]:
    docs = set(ROOT.glob("docs/**/*.md"))
    docs |= {ROOT / name for name in ("README.md", "CHANGELOG.md", "plan.md", "CLAUDE.md")}
    docs |= {ROOT / s / "CLAUDE.md" for s in SECTIONS} | {ROOT / "tools" / "README.md"}
    return sorted(p for p in docs if p.is_file())


def _dead_links(doc: Path) -> list[str]:
    text = re.sub(r"^```.*?^```", "", doc.read_text(encoding="utf-8"), flags=re.M | re.S)
    dead = []
    for target in LINK.findall(text):
        if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith(("#", "<")):
            continue
        path = target.split("#", 1)[0]
        if path and not (doc.parent / path).exists():
            dead.append(target)
    return dead


@pytest.mark.parametrize("doc", _documents(), ids=lambda p: str(p.relative_to(ROOT)))
def test_relative_links_resolve(doc):
    assert _dead_links(doc) == []


def test_the_checker_sees_a_dead_link(tmp_path):
    page = tmp_path / "page.md"
    page.write_text(
        "[ok](page.md) [gone](missing.md#x) [web](https://example.org) [anchor](#top)\n"
        "```\n[in code](also-missing.md)\n```\n",
        encoding="utf-8",
    )
    assert _dead_links(page) == ["missing.md#x"]
