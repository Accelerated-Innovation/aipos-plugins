"""feature_source.md list sections reach the map whatever shape they were written in.

Regression for the 3 Dec 2026 Validate dry run (AI-959): an unresolved register written
as a table ingested as 0 open questions, and `(none)` under Consumes became an artifact
called "none" on the producer/consumer chain.
"""

import pathlib
import re

import pytest

SOURCE_FORMATS = pathlib.Path(__file__).resolve().parent / "fixtures" / "source_formats"


@pytest.fixture(scope="module")
def packages(repo_ingest):
    feats = repo_ingest.walk(str(SOURCE_FORMATS), "dir", "")
    return {pathlib.Path(f["sourcePath"]).name: f for f in feats}


# ------------------------------------------------------- the register shows on the map

@pytest.mark.parametrize("name", ["dry_run_table", "bullet_format"])
def test_the_unresolved_register_shows_on_the_map(packages, render_map, name):
    feat = packages[name]
    assert len(feat["openQuestions"]) == 2
    out = render_map.render([feat], {}, {}, {})
    assert re.search(r"Open questions<span class=\"ct\">2</span>", out)
    assert "Where does the brief go" in out


def test_a_register_written_as_a_table_still_ingests(packages):
    u1, u2 = packages["dry_run_table"]["openQuestions"]
    assert u1.startswith("U1 — Yes — Where does the brief go")
    assert u1.endswith("Decision from Jason / Marty")
    assert u2.startswith("U2 — No — Skip a request")


def test_table_header_and_separator_rows_are_not_items(repo_ingest):
    meta = repo_ingest.parse_source(
        "## Open questions\n\n| ID | Question |\n|:--|--:|\n| U1 | Who owns it? |\n")
    assert meta["openQuestions"] == ["U1 — Who owns it?"]


@pytest.mark.parametrize("table", [
    "ID | Question\n--- | ---\nU1 | Who owns it?\n",
    "ID | Question\n:-- | --:\nU1 | Who owns it?\n",
    "ID | Question |\n--- | --- |\nU1 | Who owns it? |\n",
])
def test_a_table_without_outer_pipes_still_ingests(repo_ingest, table):
    meta = repo_ingest.parse_source("## Open questions\n\n" + table)
    assert meta["openQuestions"] == ["U1 — Who owns it?"]


@pytest.mark.parametrize("body", [
    "Delivery is by portal | email, to be decided.\n",
    "Portal | email\n---\n",
    "Portal | email\n\n--- | ---\n",
])
def test_prose_with_a_pipe_is_not_a_table(repo_ingest, body):
    meta = repo_ingest.parse_source("## Open questions\n\n" + body + "\n- A real question?\n")
    assert meta["openQuestions"] == ["A real question?"]


def test_a_bullet_after_a_table_is_a_bullet(repo_ingest):
    meta = repo_ingest.parse_source(
        "## Open questions\n\nID | Question\n--- | ---\nU1 | Who owns it?\n"
        "- Portal | email?\n")
    assert meta["openQuestions"] == ["U1 — Who owns it?", "Portal | email?"]


def test_a_placeholder_cell_does_not_drop_the_row(repo_ingest):
    meta = repo_ingest.parse_source(
        "## Open questions\n\n| Blocking | Question |\n|---|---|\n"
        "| — | Who owns retention? |\n| n/a | (none) |\n| | |\n| Yes | Where does it go? |\n")
    assert meta["openQuestions"] == ["Who owns retention?", "Yes — Where does it go?"]


def test_a_table_under_a_prose_section_is_not_a_list(repo_ingest):
    meta = repo_ingest.parse_source("## Summary\n\n| a | b |\n|---|---|\n| 1 | 2 |\n")
    assert all(meta[k] == [] for k in ("scope", "openQuestions", "produces", "consumes"))


# ------------------------------------------------------- empty lists add nothing

def test_an_empty_consumes_list_adds_no_artifact(packages):
    for name in ("dry_run_table", "bullet_format"):
        feat = packages[name]
        assert feat["consumes"] == [], name
        assert feat["outOfScope"] == [], name
        assert feat["produces"] == ["discovery-session-brief", "connector-request"], name


@pytest.mark.parametrize("item", [
    "(none)", "none", "None.", "*None*", "`none`", "N/A", "n/a — nothing upstream",
    "—", "-", "nothing", "[none]", "None yet", "Not applicable",
])
def test_a_placeholder_bullet_is_not_an_artifact(repo_ingest, item):
    meta = repo_ingest.parse_source(f"## Consumes\n\n- {item}\n\n## Open questions\n\n- {item}\n")
    assert meta["consumes"] == []
    assert meta["openQuestions"] == []


@pytest.mark.parametrize("item", [
    "none-handler-config",
    "N/A handling for missing values — who decides?",
    "Is none of this needed for MVP?",
])
def test_a_real_item_that_mentions_none_is_kept(repo_ingest, item):
    meta = repo_ingest.parse_source(f"## Open questions\n\n- {item}\n")
    assert meta["openQuestions"] == [item]


def test_a_prose_line_under_a_list_section_is_not_an_item(repo_ingest):
    meta = repo_ingest.parse_source("## Consumes\n\nNo artifacts consumed.\n")
    assert meta["consumes"] == []


# ------------------------------------------------------- existing registers unchanged

def test_existing_bullet_registers_ingest_unchanged(repo_ingest):
    src = ("## Open questions and gaps\n\n"
           "- **U1 · Blocking** — Where does the brief go? Settled by: Jason.\n"
           "1. A numbered question?\n"
           "* A starred question\n")
    assert repo_ingest.parse_source(src)["openQuestions"] == [
        "**U1 · Blocking** — Where does the brief go? Settled by: Jason.",
        "A numbered question?",
        "A starred question",
    ]
