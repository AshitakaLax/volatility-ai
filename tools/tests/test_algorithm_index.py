"""tools/algorithm_index.py: every page in docs/algorithms/ carries valid
frontmatter, INDEX.md is current, and the frontmatter writer, validator,
lookups and migration do what the skill relies on."""

from __future__ import annotations

import re

import pytest

from tools import algorithm_index as ai
from tools.build_algorithm_ledger import GENERATED_MARK

SCHEMA = ai.load_schema()


def _meta(**overrides) -> dict:
    meta = {
        "name": "demo-algorithm",
        "title": "Demo Algorithm",
        "description": "Long while the trailing return is positive. Use as a slow regime filter.",
        "kind": "algorithm",
        "id": "RK9999",
        "rank": 9999,
        "family": "Trend / momentum",
        "roles": ["signal", "regime_filter"],
        "inputs": ["ohlcv_daily"],
        "timeframe": "daily",
        "asset_classes": ["index_etfs", "leveraged_etfs"],
        "project_fit": "candidate",
        "implemented": "no",
        "strategy_ids": [],
        "code": [],
        "related": ["RK1"],
        "evidence": "published",
        "influence_tier": "unrated",
        "influence_score": None,
        "evaluated": None,
        "doc_status": "migrated",
        "updated": "2026-12-02",
    }
    meta.update(overrides)
    return meta


def _page(tmp_path, meta, body="# Demo Algorithm\n", name=None, concepts=False) -> ai.Page:
    folder = tmp_path / ("concepts" if concepts else "")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name or meta['name']}.md"
    path.write_text(ai.render_frontmatter(meta, SCHEMA["fields"]) + body, encoding="utf-8")
    return ai.read_page(path)


# ---------------------------------------------------------------- the committed docs


@pytest.fixture(scope="module")
def committed_pages():
    return ai.load_pages()


def test_every_committed_page_is_valid(committed_pages):
    problems = ai.validate_all(committed_pages, SCHEMA, ai.expected_implemented())
    assert problems == {}, "\n".join(f"{k}: {v}" for k, v in sorted(problems.items())[:20])


def test_the_committed_index_is_current(committed_pages):
    assert ai.INDEX_PATH.read_text(encoding="utf-8") == ai.build_index(committed_pages, SCHEMA), (
        "docs/algorithms/INDEX.md is stale: run python tools/algorithm_index.py build"
    )


def test_every_algorithm_and_concept_page_has_frontmatter(committed_pages):
    assert len(committed_pages) == len(ai.page_paths())
    assert all(p.meta is not None for p in committed_pages)
    kinds = {p.meta["kind"] for p in committed_pages}
    assert kinds == {"algorithm", "concept"}


def test_lists_are_one_flow_line_so_grep_finds_them(committed_pages):
    pattern = re.compile(rf"^({'|'.join(ai.LIST_FIELDS)}): \[.*\]$")
    for page in committed_pages[:: max(1, len(committed_pages) // 60)]:
        head = page.path.read_text(encoding="utf-8").split("\n---\n", 1)[0]
        listed = [ln for ln in head.splitlines() if ln.split(":", 1)[0] in ai.LIST_FIELDS]
        assert listed and all(pattern.match(ln) for ln in listed), page.path


# ---------------------------------------------------------------- frontmatter round trip


@pytest.mark.parametrize(
    "value",
    [
        "yes",
        "no",
        "2026-12-02",
        "a: b",
        "[x]",
        "#hash",
        "Trend \u2013 momentum",
        'say "hi"',
        "x, y",
        "null",
        "123",
    ],
)
def test_awkward_strings_round_trip(tmp_path, value):
    meta = _meta(family=value, strategy_ids=[value, "rk14_high52"], code=["pkg.mod:fn", value])
    page = _page(tmp_path, meta)
    assert page.meta == meta


def test_a_long_description_is_folded_and_reads_back_as_one_line(tmp_path):
    text = " ".join(["word"] * 70) + " ending: with a colon # and a hash"
    page = _page(tmp_path, _meta(description=text))
    assert page.meta["description"] == text
    head = page.path.read_text(encoding="utf-8").splitlines()
    assert "description: >-" in head and all(len(ln) <= 90 for ln in head if ln.startswith("  "))


def test_a_page_without_frontmatter_splits_to_none():
    assert ai.split_frontmatter("# Title\n\nbody\n") == (None, "# Title\n\nbody\n")


def test_unclosed_frontmatter_is_an_error():
    with pytest.raises(ValueError):
        ai.split_frontmatter("---\nname: x\n# no closing fence\n")


# ---------------------------------------------------------------- validation


def test_a_valid_page_has_no_problems(tmp_path):
    assert ai.validate_page(_page(tmp_path, _meta()), SCHEMA, evals=tmp_path) == []


@pytest.mark.parametrize(
    ("override", "fragment"),
    [
        ({"roles": ["signal", "teleport"]}, "roles"),
        ({"inputs": ["crystal_ball"]}, "inputs"),
        ({"asset_classes": ["tulips"]}, "asset_classes"),
        ({"project_fit": "maybe"}, "project_fit"),
        ({"timeframe": "hourly"}, "timeframe"),
        ({"influence_tier": "legendary"}, "influence_tier"),
        ({"name": "other-slug"}, "slug"),
        ({"description": "word " * 130}, "description"),
        ({"updated": "Dec 2"}, "updated"),
        ({"influence_score": 150}, "influence_score"),
        ({"roles": []}, "roles: required"),
        ({"roles": ["signal", "signal"]}, "repeats"),
    ],
)
def test_validation_rejects(tmp_path, override, fragment):
    problems = ai.validate_page(
        _page(tmp_path, _meta(**override), name="demo-algorithm"), SCHEMA, evals=tmp_path
    )
    assert any(fragment in p for p in problems), problems


def test_an_unknown_field_is_rejected(tmp_path):
    page = _page(tmp_path, {**_meta(), "vibes": "good"})
    assert any("unknown fields" in p for p in ai.validate_page(page, SCHEMA, evals=tmp_path))


def test_a_tier_needs_its_evaluation_date_and_scorecard(tmp_path):
    meta = _meta(
        influence_tier="strong",
        influence_score=55.0,
        evaluated="2026-12-02",
        doc_status="evaluated",
    )
    page = _page(tmp_path, meta)
    assert any("scorecard.json" in p for p in ai.validate_page(page, SCHEMA, evals=tmp_path))
    (tmp_path / "demo-algorithm").mkdir()
    (tmp_path / "demo-algorithm" / "scorecard.json").write_text("{}", encoding="utf-8")
    assert ai.validate_page(page, SCHEMA, evals=tmp_path) == []


def test_evaluated_status_needs_a_tier(tmp_path):
    page = _page(tmp_path, _meta(doc_status="evaluated"))
    assert any("influence_tier" in p for p in ai.validate_page(page, SCHEMA, evals=tmp_path))


def test_implemented_must_match_the_status_file(tmp_path):
    page = _page(tmp_path, _meta(implemented="yes"))
    problems = ai.validate_page(page, SCHEMA, {"demo-algorithm": "research"}, evals=tmp_path)
    assert any("implementation_status.csv" in p for p in problems)


def test_an_unquoted_yes_is_read_as_yes(tmp_path):
    path = tmp_path / "demo-algorithm.md"
    text = ai.render_frontmatter(_meta(implemented="yes"), SCHEMA["fields"])
    path.write_text(
        text.replace('implemented: "yes"', "implemented: yes") + "# Demo\n", encoding="utf-8"
    )
    page = ai.read_page(path)
    assert page.meta["implemented"] is True
    assert ai.validate_page(page, SCHEMA, {"demo-algorithm": "yes"}, evals=tmp_path) == []


def test_concept_pages_live_in_concepts(tmp_path):
    page = _page(tmp_path, _meta(kind="concept"))
    assert any("concepts/" in p for p in ai.validate_page(page, SCHEMA, evals=tmp_path))


def test_generated_cards_are_not_pages(tmp_path):
    (tmp_path / "card.md").write_text(f"{GENERATED_MARK} from x. -->\n# Card\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("# Readme\n", encoding="utf-8")
    _page(tmp_path, _meta())
    assert [p.name for p in ai.page_paths(tmp_path)] == ["demo-algorithm.md"]


# ---------------------------------------------------------------- lookups


@pytest.fixture
def three_pages(tmp_path):
    return [
        _page(tmp_path, _meta()),
        _page(
            tmp_path,
            _meta(
                name="vix-gate",
                title="VIX Gate",
                id="RK9998",
                roles=["entry_gate"],
                inputs=["vix_family", "ohlcv_daily"],
                asset_classes=["index_etfs"],
                project_fit="worth_testing",
                related=["RK9999"],
            ),
        ),
        _page(
            tmp_path,
            _meta(
                name="perp-carry",
                title="Perpetual Funding Carry",
                id="RK9997",
                family="Crypto derivatives / carry",
                roles=["relative_value"],
                inputs=["funding_rates"],
                asset_classes=["crypto"],
                project_fit="out_of_scope",
                related=[],
            ),
        ),
    ]


def test_query_filters_combine(three_pages):
    names = lambda hits: [p.slug for p in hits]  # noqa: E731
    assert names(ai.query(three_pages, SCHEMA, inputs=["vix_family"])) == ["vix-gate"]
    assert names(ai.query(three_pages, SCHEMA, assets=["crypto"])) == ["perp-carry"]
    assert sorted(names(ai.query(three_pages, SCHEMA, in_scope=True))) == [
        "demo-algorithm",
        "vix-gate",
    ]
    assert names(ai.query(three_pages, SCHEMA, available=True, roles=["entry_gate"])) == [
        "vix-gate"
    ]
    assert names(ai.query(three_pages, SCHEMA, available=True, assets=["crypto"])) == []
    assert names(ai.query(three_pages, SCHEMA, text="funding")) == ["perp-carry"]
    assert names(
        ai.query(three_pages, SCHEMA, fits=["worth_testing", "candidate"], roles=["signal"])
    ) == ["demo-algorithm"]


def test_find_by_id_slug_or_title_words(three_pages):
    assert [p.slug for p in ai.find_pages(three_pages, "rk9998")] == ["vix-gate"]
    assert [p.slug for p in ai.find_pages(three_pages, "perp-carry")] == ["perp-carry"]
    assert [p.slug for p in ai.find_pages(three_pages, "funding carry")] == ["perp-carry"]


def test_related_ranks_listed_and_same_family_pages_first(three_pages):
    demo = three_pages[0]
    ranked = ai.related(three_pages, demo)
    assert ranked[0][1].slug == "vix-gate"
    assert "listed as related" in ranked[0][2]
    assert all(p.slug != "demo-algorithm" for _, p, _ in ranked)


def test_index_lists_every_page_and_the_leaderboard(tmp_path, three_pages):
    evals = tmp_path / "evals" / "vix-gate"
    evals.mkdir(parents=True)
    (evals / "scorecard.json").write_text("{}", encoding="utf-8")
    three_pages[1].meta.update(
        influence_tier="moderate", influence_score=30.0, evaluated="2026-12-02"
    )
    text = ai.build_index(three_pages, SCHEMA)
    assert text.startswith("# Algorithm index\n")
    assert "| moderate | 30 | [VIX Gate](vix-gate.md)" in text
    for p in three_pages:
        assert f"]({p.rel})" in text


# ---------------------------------------------------------------- input availability


def test_inputs_report_present_absent_and_ask_user(tmp_path, monkeypatch):
    monkeypatch.setenv("VAI_WAREHOUSE_DIR", str(tmp_path / "wh"))
    (tmp_path / "wh" / "ohlcv" / "ticker=TQQQ").mkdir(parents=True)
    ext = tmp_path / "data" / "external"
    ext.mkdir(parents=True)
    (ext / "yahoo_QQQ.csv").write_text("timestamp,close\n", encoding="utf-8")
    (ext / "cboe_VIX.csv").write_text("timestamp,close\n", encoding="utf-8")
    rows = {
        r["input"]: r
        for r in ai.check_inputs(
            ["ohlcv_daily", "vix_term_structure", "fundamentals", "realized_volatility", "nope"],
            ["TQQQ", "QQQ"],
            SCHEMA,
            root=tmp_path,
        )
    }
    assert rows["ohlcv_daily"]["status"] == "present"
    assert any("TQQQ: warehouse" in f for f in rows["ohlcv_daily"]["found"])
    assert rows["vix_term_structure"]["status"] == "partial"
    assert rows["fundamentals"]["status"] == "ask_user"
    assert rows["realized_volatility"]["status"] == "absent"  # its module is not under tmp_path
    assert rows["nope"]["status"] == "unknown"
    missing = ai.check_inputs(["ohlcv_daily"], ["IWM"], SCHEMA, root=tmp_path)[0]
    assert missing["status"] == "absent" and "fetch" in missing["obtain"]
    assert (
        ai.check_inputs(["ohlcv_daily"], [], SCHEMA, root=tmp_path)[0]["status"] == "needs_symbols"
    )


def test_every_schema_input_says_how_to_obtain_it():
    for key, spec in SCHEMA["inputs"].items():
        assert spec["repo"] in ("available", "fetchable", "file_only", "missing"), key
        assert spec.get("obtain") and spec.get("pit") and spec.get("label"), key
        if spec["repo"] in ("available", "fetchable"):
            assert spec.get("check"), f"{key}: an available input needs a check"


# ---------------------------------------------------------------- migration helpers


HEADER = """# Demo Breakout

**Ledger ID RK77** · rank 77 of 14,225 in the list · researched 2026-10-27

| | |
|---|---|
| Family | Trend / breakout |
| Fit with this project | ⛔ as published (short side) · ⏳ as a long-or-cash regime |
| Useful for volatility-ai | **Reference only.** Nothing new to test. |
| Implemented in volatility-ai | **Research code** in `research.catalog.x` |
| Related ledger entries | X7 (a sleeve), V16 / Q1, RK2 |

## In one paragraph

Buy when the close breaks the **20-day high**, as in [Donchian](x.md). It worked in
futures for decades. A third sentence that should not be needed here at all because
the first two already say enough.

## The rule
"""


def test_parse_header_reads_title_table_and_summary():
    head = ai.parse_header(HEADER)
    assert head["title"] == "Demo Breakout"
    assert head["table"]["Family"] == "Trend / breakout"
    assert "Ledger ID RK77" in head["byline"]
    assert head["paragraph"].startswith("Buy when the close breaks")


def test_summarize_strips_markdown_and_ends_on_a_sentence():
    text = ai.summarize(ai.parse_header(HEADER)["paragraph"], "fallback")
    assert text.startswith("Buy when the close breaks the 20-day high, as in Donchian. It worked")
    assert "**" not in text and "](" not in text
    assert text.endswith(".") and len(text.split()) <= 70


def test_summarize_keeps_a_long_first_sentence_alone():
    first = "Hold " + "the asset and " * 12 + "rebalance monthly."
    assert ai.summarize(f"{first} Second sentence here.", "") == first


def test_summarize_falls_back_to_the_csv_description():
    assert ai.summarize("", "Fade **gaps** at the open.") == "Fade gaps at the open."


@pytest.mark.parametrize(
    ("table", "fit"),
    [
        (
            {
                "Useful for volatility-ai": "**Reference only.** x",
                "Fit with this project": "✅ in use",
            },
            "reference_only",
        ),
        ({"Fit with this project": "⛔ as published · ⏳ as a long-or-cash regime"}, "candidate"),
        (
            {"Fit with this project": "⛔ not useful · out of scope or without evidence"},
            "not_useful",
        ),
        ({"Fit with this project": "🧪 worth testing · a concrete test is below"}, "worth_testing"),
        ({"Fit with this project": "⛔ (no evidence)"}, "not_useful"),
        ({"Fit with this project": "❌ rejected on mechanism"}, "rejected"),
        ({"Fit with this project": "🔬 this is the project's own regime work"}, "in_use"),
        ({}, "candidate"),
    ],
)
def test_project_fit_reads_the_page_verdict(table, fit):
    assert ai.project_fit(table) == fit


@pytest.mark.parametrize(
    ("cell", "status"),
    [
        ("**Research code** in `research.catalog.concepts`", "research"),
        ("Nothing.", "no"),
        ("**Yes.** wired", "yes"),
        ("`tools/rotation.py --mode relative_strength` runs it", "partial"),
        ("Macro series are in the warehouse", "no"),
    ],
)
def test_concept_implemented(cell, status):
    assert ai.concept_implemented(cell) == status


def test_rules_map_free_text_to_the_vocabulary():
    for _, values in ai.ASSET_RULES:
        assert set(values) <= set(SCHEMA["asset_classes"])
    for _, values in ai.ROLE_RULES:
        assert set(values) <= set(SCHEMA["roles"])
    assert {v for _, v in ai.INPUT_RULES} <= set(SCHEMA["inputs"])
    assert {v for _, v in ai.TIMEFRAME_RULES} <= set(SCHEMA["timeframes"])
    inputs = ai._match_all(
        ai.INPUT_RULES, "adjusted close or ohlcv bars; vix level; optional macro sequences"
    )
    assert inputs[:2] == ["vix_family", "macro_releases"] and "ohlcv_daily" in inputs
    assert "options_chain" not in inputs  # "optional" is not "options"
    assets = ai._match_all(ai.ASSET_RULES, "equity/sector etfs, stocks, futures, fx, crypto")
    assert {"sector_etfs", "index_etfs", "futures", "fx", "crypto", "individual_stocks"} <= set(
        assets
    )


def test_migrate_leaves_pages_with_frontmatter_alone(tmp_path):
    page = _page(tmp_path, _meta())
    before = page.path.read_text(encoding="utf-8")
    assert ai.migrate(pages_dir=tmp_path, dry_run=False) == []
    assert page.path.read_text(encoding="utf-8") == before
