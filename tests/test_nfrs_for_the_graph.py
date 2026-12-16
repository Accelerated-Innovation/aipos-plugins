"""What the Product Definition Graph reads from a feature package's nfrs.md.

feature-create writes two things after the NFR table for the graph: a `## <Category>` heading for
each of the graph's NFR categories the table constrains, and a fenced `references:` block linking
the package to its problem, decision thread and evidence. These tests take the nfrs.md example
from feature-create's template and check that both kinds of reader get what they need from it:

- the skill pack's own readers (map-render's table parser, metrics-emit's heading count) see the
  table exactly as before;
- the graph's readers find the categories and the references.

`read_nfr_categories` and `read_references` below mirror the graph's readers rather than importing
them: the engine is another repository. They were copied from discovery-engine
`src/engine/domain/requirements.py` (`read_nfrs`, `read_references`, `_block_references`,
`_flow_list`, `_unquote`) at commit 3b02307. Update them when those readers change.
"""

import importlib.util
import re
import sys

import pytest

from skill_paths import skill_path

TEMPLATE = skill_path("aipos-feature-create") / "references" / "feature-template.md"
NFR_CATEGORIES = {"performance", "security", "availability", "scalability", "observability", "compliance"}
REFERENCE_KEYS = {
    "problems": "problem",
    "decisions": "decision",
    "personas": "persona",
    "evidence": "evidence",
    "findings": "finding",
}


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


repo_ingest = _load(
    "repo_ingest_for_nfrs_refs", skill_path("aipos-map-render") / "scripts" / "repo_ingest.py"
)
emit_metrics = _load(
    "emit_metrics_for_nfrs_refs", skill_path("aipos-metrics-emit") / "scripts" / "emit_metrics.py"
)


# --- the graph's reader, mirrored ------------------------------------------------------------


class ParseError(ValueError):
    pass


def _unquote(item):
    item = item.strip()
    if len(item) >= 2 and item[0] == item[-1] and item[0] in "\"'":
        return item[1:-1]
    return item


def _flow_list(value):
    if not value.startswith("["):
        return [_unquote(value)]
    if not value.endswith("]"):
        raise ParseError("open flow list")
    return [_unquote(item) for item in value[1:-1].split(",")]


def _block_references(body):
    found, n = [], 0
    while n < len(body):
        key, colon, value = body[n].strip().partition(":")
        n += 1
        kind = REFERENCE_KEYS.get(key) if colon else None
        if kind is None:
            continue
        items = _flow_list(value.strip()) if value.strip() else []
        while n < len(body) and body[n].strip().startswith("- "):
            items.append(_unquote(body[n].strip()[2:]))
            n += 1
        found.extend((kind, item) for item in items if item)
    return found


def read_references(text):
    lines = text.splitlines()
    blocks = []
    if lines and lines[0].strip() == "---":
        end = next((n for n in range(1, len(lines)) if lines[n].strip() == "---"), None)
        if end is None:
            raise ParseError("open front matter")
        blocks.append(lines[1:end])
        lines = lines[end + 1 :]
    fences, body = [], None
    for line in lines:
        if line.strip().startswith("```"):
            if body is None:
                body = []
            else:
                fences.append(body)
                body = None
        elif body is not None:
            body.append(line)
    if body is not None:
        raise ParseError("open fence")
    first = lambda b: next((l.strip() for l in b if l.strip()), "")  # noqa: E731
    blocks.extend(f for f in fences if first(f) == "references:")
    return list(dict.fromkeys(ref for block in blocks for ref in _block_references(block)))


def _outside_fences(lines):
    outside, inside = [], False
    for line in lines:
        if line.strip().startswith("```"):
            inside = not inside
        elif not inside:
            outside.append(line)
    if inside:
        raise ParseError("open fence")
    return outside


def read_nfr_categories(text):
    found = []
    for line in _outside_fences(text.splitlines()):
        title = line[3:].strip() if line.startswith("## ") else ""
        if title.lower() not in NFR_CATEGORIES:
            continue
        if title.lower() in found:
            raise ParseError("slug_collision")
        found.append(title.lower())
    return found


# --- the template's example ------------------------------------------------------------------


def template_nfrs():
    """The nfrs.md example: the body of the four-backtick fence under `## nfrs.md`."""
    text = TEMPLATE.read_text(encoding="utf-8")
    section = text.split("\n## nfrs.md", 1)[1]
    match = re.search(r"^````markdown\n(.*?)^````$", section, flags=re.M | re.S)
    assert match, "the nfrs.md example is not in a four-backtick markdown fence"
    return match.group(1)


def without_block(nfrs):
    return re.sub(r"\n```yaml\nreferences:.*?\n```\n", "\n", nfrs, flags=re.S)


def without_headings(nfrs):
    return re.sub(r"^## .*\n(?:(?!## |```).*\n)*", "", nfrs, flags=re.M)


def table_only(nfrs):
    return without_headings(without_block(nfrs))


def test_the_example_carries_a_references_block():
    nfrs = template_nfrs()
    assert without_block(nfrs) != nfrs


def test_the_graph_reads_the_problem_thread_and_evidence_from_the_example():
    kinds = {kind for kind, _ in read_references(template_nfrs())}
    assert {"problem", "decision", "evidence"} <= kinds


def test_the_graph_keeps_an_evidence_reference_with_colons_whole():
    refs = read_references(template_nfrs())
    evidence = [item for kind, item in refs if kind == "evidence"]
    assert evidence and all(":" in item and not item.startswith('"') for item in evidence)


def test_map_render_reads_the_same_nfr_rows_with_and_without_what_the_graph_reads():
    nfrs = template_nfrs()
    full = repo_ingest.parse_nfrs(nfrs)
    assert full == repo_ingest.parse_nfrs(table_only(nfrs))
    assert [row["dim"] for row in full] == ["Performance", "Security", "Compliance"]


def test_metrics_emit_counts_the_same_headings_with_and_without_the_block(tmp_path):
    nfrs = template_nfrs()
    with_block, plain = tmp_path / "with.md", tmp_path / "plain.md"
    with_block.write_text(nfrs, encoding="utf-8")
    plain.write_text(without_block(nfrs), encoding="utf-8")
    assert emit_metrics.count_nfr_headings(with_block) == emit_metrics.count_nfr_headings(plain)


def test_a_table_with_no_block_gives_the_graph_no_references():
    assert read_references(without_block(template_nfrs())) == []


@pytest.mark.parametrize(
    "block, expected",
    [
        ("references:\n  problems:\n    - p-1\n    - p-2\n", [("problem", "p-1"), ("problem", "p-2")]),
        ('references:\n  findings: ["reops:study:3#f1"]\n', [("finding", "reops:study:3#f1")]),
        ("references:\n  owners: [someone]\n", []),
    ],
    ids=["dash-items", "quoted-hash", "unknown-key-ignored"],
)
def test_the_mirrored_reader_matches_the_graphs_rules(block, expected):
    assert read_references(f"| a | b |\n\n```yaml\n{block}```\n") == expected


def test_a_block_that_is_not_first_line_references_is_not_read():
    assert read_references("```yaml\nproblems: [p-1]\n```\n") == []


# --- category headings -----------------------------------------------------------------------


def test_the_graph_reads_one_category_per_constrained_dimension_in_the_example():
    nfrs = template_nfrs()
    table_dims = {row["dim"].lower() for row in repo_ingest.parse_nfrs(nfrs)}
    assert set(read_nfr_categories(nfrs)) == table_dims & NFR_CATEGORIES


def test_each_heading_lists_only_the_rows_of_its_dimension():
    nfrs = template_nfrs()
    ids_by_dim = {}
    for row in repo_ingest.parse_nfrs(nfrs):
        ids_by_dim.setdefault(row["dim"].lower(), set()).add(row["id"])
    for match in re.finditer(r"^## (.+)\n((?:(?!## |```).*\n)*)", nfrs, flags=re.M):
        listed = set(re.findall(r"\bN\d+\b", match.group(2)))
        assert listed == ids_by_dim[match.group(1).strip().lower()]


def test_the_headings_are_invisible_to_the_table_reader_but_not_to_the_graph():
    nfrs = template_nfrs()
    assert read_nfr_categories(table_only(nfrs)) == []
    assert read_nfr_categories(nfrs) != []


@pytest.mark.parametrize(
    "text, expected",
    [
        ("## performance\nN1\n## Security\nN2\n", ["performance", "security"]),
        ("## Privacy\nN4\n## Reliability\nN5\n", []),
        ("```\n## Security\n```\n", []),
        ("### Security\n# Security\n", []),
    ],
    ids=["case-insensitive", "other-areas-not-indexed", "inside-a-fence", "only-level-two"],
)
def test_the_mirrored_category_reader_matches_the_graphs_rules(text, expected):
    assert read_nfr_categories(text) == expected


def test_a_repeated_category_heading_fails_the_package():
    with pytest.raises(ParseError, match="slug_collision"):
        read_nfr_categories("## Security\nN1\n## Security\nN2\n")
