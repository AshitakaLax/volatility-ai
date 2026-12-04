#!/usr/bin/env python3
"""algo-discovery helpers. Run from the repository root.

  dedupe   search the catalog (ledger entries and tables, page frontmatter, the registry,
           earlier briefs and batch logs) for a candidate's name, synonyms and authors
  next-id  the next free discovery ID (D<n>)
  add      write a ledger entry in section 8D and its registry entry, together, so
           research/tests/test_catalog_registry.py stays green
  check    validate a batch folder: its README and every brief against schema.yaml,
           the ledger and the registry

Examples:
  python .claude/skills/algo-discovery/scripts/discovery.py dedupe \
      --terms "intraday momentum" "first half hour" --authors Gao Zarattini
  python .claude/skills/algo-discovery/scripts/discovery.py next-id
  python .claude/skills/algo-discovery/scripts/discovery.py add D1 "Title" --mark ⏳ \
      --text "One paragraph." --brief docs/algorithms/discovery/2026-12-04-exits/title.md
  python .claude/skills/algo-discovery/scripts/discovery.py check \
      docs/algorithms/discovery/2026-12-04-exits
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import yaml

ID = r"[A-Z]+(?:-[A-Z]+)?\d+[a-z]?"  # as research/tests/test_catalog_registry.py
DASH = chr(0x2013)  # the ledger writes ID ranges with an en dash
SECTION = "## 8D. Discovery batches"
SECTION_INTRO = (
    "*Added {today}.* Algorithms found outside the repository by the `algo-discovery` skill\n"
    "(`.claude/skills/algo-discovery/`), each with its verdict under the owner's rules. A\n"
    "candidate worth researching links its **Brief**, the hand-off to `algo-research`; each\n"
    "batch's README (`docs/algorithms/discovery/<batch>/`) logs what was searched, every lead\n"
    "considered and new evidence found for existing entries."
)
REGISTRY_COMMENT = "    # ---- section 8D: discovery batches (algo-discovery)"
MARKS = ("⏳", "⛔", "❌")
CHECKED = re.compile(r"\[checked: (abstract|full text|summary|secondary|cited only)\]")
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
BRIEF_FIELDS = (
    "candidate",
    "name",
    "title",
    "description",
    "family",
    "roles",
    "inputs",
    "timeframe",
    "asset_classes",
    "proposed_fit",
    "evidence",
    "related",
    "aspect",
    "discovered",
    "batch",
    "status",
)
BRIEF_SECTIONS = (
    "## Why it is here",
    "## The rule as published",
    "## The form the owner's rules allow",
    "## Inputs",
    "## Evidence",
    "## Closest existing entries",
    "## Evaluation sketch",
    "## Open questions",
    "## References",
)
ASPECTS = (
    "entry",
    "exit",
    "sizing",
    "regime",
    "allocation",
    "risk_overlay",
    "execution",
    "information",
    "other",
)
AVAILABILITY = ("present", "partial", "absent", "needs_symbols", "ask_user", "missing", "file")


def repo_root() -> Path:
    for p in (Path.cwd(), *Path.cwd().parents, *Path(__file__).resolve().parents):
        if (p / "docs" / "algorithm_ledger.md").is_file():
            return p
    sys.exit("run from inside the volatility-ai repository (docs/algorithm_ledger.md not found)")


ROOT = repo_root()
LEDGER = ROOT / "docs" / "algorithm_ledger.md"
REGISTRY = ROOT / "research" / "catalog" / "registry.py"
PAGES = ROOT / "docs" / "algorithms"
DISCOVERY = PAGES / "discovery"
SCHEMA = PAGES / "schema.yaml"


def frontmatter(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, text
    try:
        return yaml.safe_load(m.group(1)) or {}, text[m.end() :]
    except yaml.YAMLError as exc:
        return {"__error__": str(exc)}, text[m.end() :]


# ---------------------------------------------------------------- the catalog as records


@dataclass
class Record:
    ident: str
    where: str
    title: str
    body: str


def ledger_records() -> list[Record]:
    text = LEDGER.read_text(encoding="utf-8")
    out = []
    heads = list(re.finditer(rf"^### ({ID})[.{DASH}]\s*(.*)$", text, re.M))
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        nxt = re.search(r"^## ", text[m.end() : end], re.M)
        body = text[m.end() : m.end() + nxt.start()] if nxt else text[m.end() : end]
        out.append(Record(m.group(1), "ledger", m.group(2).strip(), body))
    for m in re.finditer(rf"^\|\s*({ID})\s*\|(.*)$", text, re.M):
        out.append(Record(m.group(1), "ledger table", m.group(2)[:120].strip(" |"), m.group(2)))
    return out


def page_records() -> list[Record]:
    out = []
    for path in [*sorted(PAGES.glob("*.md")), *sorted((PAGES / "concepts").glob("*.md"))]:
        meta, body = frontmatter(path)
        if not meta or "__error__" in meta:
            continue
        ident = str(meta.get("id") or meta.get("name") or path.stem)
        text = f"{meta.get('description', '')}\n{body[:4000]}"
        out.append(Record(ident, f"page {path.relative_to(ROOT)}", str(meta.get("title")), text))
    return out


def registry_records() -> list[Record]:
    text = REGISTRY.read_text(encoding="utf-8")
    pat = rf'_e\(\s*"({ID})",\s*"((?:[^"\\]|\\.)*)"'
    return [Record(m.group(1), "registry", m.group(2), "") for m in re.finditer(pat, text)]


def brief_records() -> list[Record]:
    out = []
    for path in sorted(DISCOVERY.glob("*/*.md")):
        meta, body = frontmatter(path)
        if path.name == "README.md":
            out.append(Record(path.parent.name, "batch log", path.parent.name, body))
        elif meta:
            ident = str(meta.get("candidate", path.stem))
            text = f"{meta.get('description', '')}\n{body}"
            out.append(
                Record(ident, f"brief {path.relative_to(ROOT)}", str(meta.get("title")), text)
            )
    return out


# ---------------------------------------------------------------------------- dedupe


def norm(text: str) -> str:
    """Lowercase, punctuation to spaces: 'Turn-of-the-Month' and 'turn of the month' match."""
    return " " + " ".join(re.sub(r"[^0-9a-z]+", " ", text.lower()).split()) + " "


def cmd_dedupe(args: argparse.Namespace) -> int:
    terms = [norm(t).strip() for t in args.terms]
    authors = [norm(a).strip() for a in args.authors]
    if not terms and not authors:
        sys.exit("give --terms and/or --authors")
    records = ledger_records() + page_records() + registry_records() + brief_records()
    scored = []
    for r in records:
        title, body = norm(r.title), norm(r.body)
        hits, score = [], 0
        for t in terms:
            if t in title:
                hits.append(t)
                score += 3
            elif t in body:
                hits.append(t)
                score += 1
        for a in authors:
            if f" {a} " in body or f" {a} " in title:
                hits.append(a)
                score += 2
        if score:
            scored.append((score, r, hits))
    scored.sort(key=lambda s: (-s[0], s[1].ident))
    if not scored:
        print("no matches: nothing in the ledger, pages, registry or earlier briefs names these")
        return 0
    for score, r, hits in scored[: args.limit]:
        print(f"{score:>3}  {r.ident:<10} {r.where:<52.52} {r.title[:70]}")
        print(f"     matched: {', '.join(hits)}")
        flat = norm(r.body)
        first = next((h for h in hits if h in flat), None)
        if first:
            i = flat.index(first)
            print(f"     ...{flat[max(0, i - 80) : i + 120].strip()}...")
    if len(scored) > args.limit:
        print(f"({len(scored) - args.limit} more; --limit to see them)")
    return 0


# --------------------------------------------------------------------------- next-id


def used_d_ids() -> set[int]:
    nums = {int(n) for n in re.findall(rf"^### D(\d+)[.{DASH}]", LEDGER.read_text("utf-8"), re.M)}
    nums |= {int(n) for n in re.findall(r'_e\(\s*"D(\d+)"', REGISTRY.read_text("utf-8"))}
    for path in DISCOVERY.glob("*/*.md"):
        meta, _ = frontmatter(path)
        m = re.fullmatch(r"D(\d+)", str(meta.get("candidate", "")))
        if m:
            nums.add(int(m.group(1)))
    return nums


def cmd_next_id(_: argparse.Namespace) -> int:
    print(f"D{max(used_d_ids(), default=0) + 1}")
    return 0


# ------------------------------------------------------------------------------- add


def py_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def cmd_add(args: argparse.Namespace) -> int:
    ident = args.id
    if not re.fullmatch(r"D\d+", ident):
        sys.exit(f"{ident}: discovery IDs are D<n>; get the next with next-id")
    if args.mark not in MARKS:
        sys.exit(f"--mark must be one of {' '.join(MARKS)}")
    ledger = LEDGER.read_text(encoding="utf-8")
    registry = REGISTRY.read_text(encoding="utf-8")
    if re.search(rf"^### {ident}[.{DASH}]", ledger, re.M) or f'"{ident}",' in registry:
        sys.exit(f"{ident} is already in the ledger or the registry")
    if "\n" in args.title:
        sys.exit("the title must be one line")

    text = " ".join(args.text.split())
    brief_link = ""
    if args.brief:
        brief = Path(args.brief)
        rel = brief.resolve().relative_to(ROOT) if brief.is_absolute() else brief
        if not str(rel).startswith("docs/algorithms/discovery/"):
            sys.exit("--brief must be under docs/algorithms/discovery/<batch>/")
        link = str(rel).removeprefix("docs/")
        brief_link = f" **Brief:** [{rel.stem}]({link})."
    entry = f"### {ident}. {args.title} {args.mark}\n{text}{brief_link}\n"

    # ledger: section 8D sits just before "## 9."
    nine = re.search(r"^## 9\. ", ledger, re.M)
    if not nine:
        sys.exit("ledger: '## 9.' heading not found")
    if SECTION not in ledger:
        head = ledger[: nine.start()].rstrip()
        sep = ""
        if head.endswith("---"):
            head, sep = head[:-3].rstrip(), "---\n"
        intro = SECTION_INTRO.format(today=date.today().isoformat())
        ledger = f"{head}\n\n---\n{SECTION}\n\n{intro}\n\n{sep}{ledger[nine.start() :]}"
        nine = re.search(r"^## 9\. ", ledger, re.M)
    before = ledger[: nine.start()].rstrip()
    sep = ""
    if before.endswith("---"):
        before, sep = before[:-3].rstrip(), "\n---\n"
    ledger = f"{before}\n\n{entry}{sep}{ledger[nine.start() :]}"

    # registry: before the closing paren of ENTRIES
    start = registry.index("ENTRIES: tuple[Entry, ...] = (")
    close = re.compile(r"^\)$", re.M).search(registry, start)
    if not close:
        sys.exit("registry: end of ENTRIES not found")
    note = args.note or (
        f"No code: found by algo-discovery; brief {args.brief}."
        if args.brief
        else f"No code: found by algo-discovery; verdict in the ledger ({args.mark})."
    )
    block = (
        f"    _e(\n        {py_str(ident)},\n        {py_str(args.title)},\n"
        f"        {py_str(args.mark)},\n        note={py_str(note)},\n    ),\n"
    )
    if REGISTRY_COMMENT not in registry:
        block = REGISTRY_COMMENT + "\n" + block
    registry = registry[: close.start()] + block + registry[close.start() :]

    if args.dry_run:
        print(entry)
        print(block)
        return 0
    LEDGER.write_text(ledger, encoding="utf-8")
    REGISTRY.write_text(registry, encoding="utf-8")
    print(f"added {ident} to {LEDGER.relative_to(ROOT)} §8D and {REGISTRY.relative_to(ROOT)}")
    return 0


# ----------------------------------------------------------------------------- check


def known_ids() -> set[str]:
    text = LEDGER.read_text(encoding="utf-8")
    ids = set(re.findall(rf"^### ({ID})[.{DASH}]", text, re.M))
    ids |= set(re.findall(rf"^\|\s*({ID})\s*\|", text, re.M))
    for prefix, lo, hi in re.findall(rf"^### ([A-Z]+)(\d+){DASH}[A-Z]*(\d+)\.", text, re.M):
        ids |= {f"{prefix}{i}" for i in range(int(lo), int(hi) + 1)}
    return ids


def bullets(text: str) -> list[str]:
    """Top-level '* ' or '- ' items of a section, each joined onto one line."""
    items = re.split(r"^[*-] ", text, flags=re.M)[1:]
    return [" ".join(i.split()) for i in items]


def placeholders(text: str) -> list[str]:
    """Template placeholders such as <Author (Year)> left in, outside code blocks; autolinks
    (<https://...>) are fine."""
    prose = re.sub(r"^```.*?^```", "", text, flags=re.S | re.M)
    return re.findall(r"<(?!https?://)[A-Za-z][^<>\n]*>", prose)


def section(body: str, heading: str) -> str:
    i = body.find(heading + "\n")
    if i < 0:
        return ""
    rest = body[i + len(heading) + 1 :]
    m = re.search(r"^## ", rest, re.M)
    return rest[: m.start()] if m else rest


def check_brief(path: Path, schema: dict, ids: set[str], ledger: str, registry: str) -> list[str]:
    errs: list[str] = []
    meta, body = frontmatter(path)
    if not meta:
        return ["no YAML frontmatter"]
    if "__error__" in meta:
        return [f"frontmatter does not parse: {meta['__error__']}"]
    errs += [f"missing field `{f}`" for f in BRIEF_FIELDS if f not in meta]

    def vocab(field: str, allowed, many: bool) -> None:
        vals = meta.get(field)
        vals = vals if isinstance(vals, list) else [vals]
        if many and not isinstance(meta.get(field), list):
            errs.append(f"`{field}` must be a list")
        for v in vals:
            if v not in allowed:
                errs.append(f"`{field}`: {v!r} is not in schema.yaml")

    vocab("roles", schema["roles"], True)
    vocab("inputs", schema["inputs"], True)
    vocab("asset_classes", schema["asset_classes"], True)
    vocab("timeframe", schema["timeframes"], False)
    vocab("evidence", schema["evidence"], False)
    if meta.get("proposed_fit") not in ("worth_testing", "candidate"):
        errs.append(
            "`proposed_fit` of a brief is worth_testing or candidate (others are ledger-only)"
        )
    if meta.get("aspect") not in ASPECTS:
        errs.append(f"`aspect` must be one of {', '.join(ASPECTS)}")
    if meta.get("status") not in ("brief", "researched"):
        errs.append("`status` is brief, or researched once algo-research has written the page")
    name = str(meta.get("name", ""))
    if not SLUG.match(name) or name != path.stem:
        errs.append(f"`name` must be the file's slug ({path.stem})")
    if meta.get("status") == "brief" and (PAGES / f"{name}.md").exists():
        errs.append(f"a page {name}.md already exists: is this a duplicate?")
    if meta.get("batch") != path.parent.name:
        errs.append(f"`batch` must be the folder name ({path.parent.name})")
    words = len(str(meta.get("description", "")).split())
    if words > 90:
        errs.append(f"description is {words} words; keep it to about 80")
    for rel in meta.get("related") or []:
        if rel not in ids and not (PAGES / f"{rel}.md").exists():
            errs.append(f"`related`: {rel} is neither a ledger ID nor a page")

    cand = str(meta.get("candidate", ""))
    if not re.search(rf"^### {re.escape(cand)}[.{DASH}]", ledger, re.M):
        errs.append(f"{cand} has no ledger entry (run `add`)")
    elif f"discovery/{path.parent.name}/{path.name}" not in ledger:
        errs.append(f"{cand}'s ledger entry does not link this brief")
    if f'"{cand}",' not in registry:
        errs.append(f"{cand} has no registry entry (run `add`)")

    for h in BRIEF_SECTIONS:
        if h + "\n" not in body:
            errs.append(f"missing section '{h}'")
    if placeholders(body):
        errs.append(f"template placeholders left in the body: {placeholders(body)[:3]}")
    refs = bullets(section(body, "## References"))
    if not refs:
        errs.append("no references")
    errs += [f"reference without [checked: ...]: {e[:60]}" for e in refs if not CHECKED.search(e)]
    for e in bullets(section(body, "## Evidence")):
        if e.startswith("**") and not CHECKED.search(e):
            errs.append(f"evidence item without [checked: ...]: {e[:60]}")
    rows = [
        r for r in section(body, "## Inputs").splitlines() if r.startswith("| ") and "---" not in r
    ]
    for r in rows[1:]:
        cells = [c.strip() for c in r.strip("|").split("|")]
        if len(cells) >= 5 and not any(a in cells[4].lower() for a in AVAILABILITY):
            errs.append(f"Inputs row without availability: {cells[0]}")
    return errs


def cmd_check(args: argparse.Namespace) -> int:
    batch = Path(args.batch)
    batch = batch if batch.is_absolute() else ROOT / batch
    if not batch.is_dir():
        sys.exit(f"{batch} is not a folder")
    schema = yaml.safe_load(SCHEMA.read_text(encoding="utf-8"))
    ids = known_ids()
    ledger = LEDGER.read_text(encoding="utf-8")
    registry = REGISTRY.read_text(encoding="utf-8")
    problems: dict[str, list[str]] = {}

    readme = batch / "README.md"
    rerr = []
    if not readme.is_file():
        rerr.append("no README.md (write it from assets/batch_template.md)")
    else:
        text = readme.read_text(encoding="utf-8")
        for h in ("## The question", "## Already in the catalog", "## Candidates", "## Search log"):
            if h + "\n" not in text:
                rerr.append(f"missing section '{h}'")
        log = [r for r in section(text, "## Search log").splitlines() if r.startswith("|")]
        if len([r for r in log if "---" not in r]) < 2:  # a header and at least one query
            rerr.append("the search log has no rows")
        if not re.search(r"\*\*Aspect:\*\* (" + "|".join(ASPECTS) + r")\b", text):
            rerr.append(f"the question names no **Aspect:** ({', '.join(ASPECTS)})")
        if placeholders(text):
            rerr.append(f"template placeholders left in the README: {placeholders(text)[:3]}")
    briefs = sorted(p for p in batch.glob("*.md") if p.name != "README.md")
    for b in briefs:
        errs = check_brief(b, schema, ids, ledger, registry)
        meta, _ = frontmatter(b)
        if readme.is_file() and str(meta.get("candidate")) not in readme.read_text("utf-8"):
            errs.append("the batch README's Candidates table does not list this candidate")
        if errs:
            problems[b.name] = errs
    if rerr:
        problems["README.md"] = rerr

    for name, errs in problems.items():
        print(f"{name}:")
        for e in errs:
            print(f"  - {e}")
    print(f"{len(briefs)} brief(s); {sum(map(len, problems.values()))} problem(s)")
    return 1 if problems else 0


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("dedupe", help="search the catalog for a candidate")
    p.add_argument("--terms", nargs="+", default=[], help="names, synonyms, key phrases")
    p.add_argument("--authors", nargs="+", default=[], help="author surnames")
    p.add_argument("--limit", type=int, default=15)
    p.set_defaults(func=cmd_dedupe)
    p = sub.add_parser("next-id", help="the next free D<n>")
    p.set_defaults(func=cmd_next_id)
    p = sub.add_parser("add", help="add a ledger §8D entry and its registry entry")
    p.add_argument("id")
    p.add_argument("title")
    p.add_argument("--mark", required=True, help="⏳ fits, ⛔ out of scope, ❌ rejected/not useful")
    p.add_argument("--text", required=True, help="one paragraph: rule, source, verdict, why")
    p.add_argument("--brief", help="docs/algorithms/discovery/<batch>/<slug>.md, for a brief")
    p.add_argument("--note", help="registry note (default derived)")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_add)
    p = sub.add_parser("check", help="validate a batch folder")
    p.add_argument("batch")
    p.set_defaults(func=cmd_check)
    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
