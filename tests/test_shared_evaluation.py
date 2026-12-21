"""The AIPOS handoff works from the installed plugin without GovKit or a network."""

import hashlib
import importlib.util
import json
import subprocess
import sys

import pytest
import yaml

from skill_paths import skill_path

CREATE = skill_path("aipos-feature-create")
CONTRACT = CREATE.parents[1] / "references/evaluation-v2"
EXPECTED = json.loads((CONTRACT / "expected.json").read_text())
METRICS = skill_path("aipos-metrics-emit") / "scripts/emit_metrics.py"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate(path, *options):
    return subprocess.run(
        [sys.executable, str(CONTRACT / "validate.py"), *options, str(path)],
        cwd=path.parent, capture_output=True, text=True,
    )


def test_pinned_version_matches_the_govkit_distribution():
    assert EXPECTED["revision"] == "evaluation-v2.1"
    assert digest(CONTRACT / "expected.json") == "9279b974372c5f0b7e409225f4f9f5857947559fd5e2fb4dc817fada3a0a2acb"
    assert digest(CONTRACT / "eval_criteria.schema.json") == EXPECTED["schema_sha256"]
    assert digest(CONTRACT / "evaluation_contract.py") == EXPECTED["validator_sha256"]


@pytest.mark.parametrize("case", EXPECTED["cases"])
def test_refinement_map_and_metrics_keep_the_reviewed_bytes(tmp_path, repo_ingest, case):
    expected = EXPECTED["cases"][case]
    directory = tmp_path / "features" / EXPECTED["package"]
    directory.mkdir(parents=True)
    path = directory / "eval_criteria.yaml"
    path.write_bytes((CONTRACT / f"{case}.yaml").read_bytes())
    result = validate(path, "--allow-draft")
    assert result.returncode == 0, result.stderr
    ready = validate(path)
    assert (ready.returncode == 0) == expected["ready"]
    entries = repo_ingest.parse_evals(path.read_text())
    assert entries and [directory.name + "#evaluation:" + e["name"] for e in entries] == expected["ids"]
    assert [e["id"] for e in entries] == [item["id"] for item in yaml.safe_load(path.read_text())["criteria"]]
    if case == "mixed":
        assert [e["pass_threshold"] for e in entries] == ["== 0 count", ">= 0.95 ratio"]
    snapshot, = load_metrics().snapshot_events(tmp_path, {})
    assert snapshot["eval_criteria_summary"]["criteria_count"] == len(entries)
    points = next(c["awarded"] for c in snapshot["completeness"]["components"] if c["name"] == "eval_criteria")
    assert points == (15 if expected["ready"] else 0)
    assert digest(path) == expected["sha256"]


@pytest.mark.parametrize("problem", ["empty", "name", "id", "strict", "aliases", "duplicate-key", "missing"])
def test_readiness_rejects_ambiguous_or_incomplete_criteria(tmp_path, problem):
    doc = yaml.safe_load((CONTRACT / "mixed.yaml").read_bytes())
    one, two = doc["criteria"]
    if problem in ("name", "id"):
        two[problem] = one[problem]
    if problem == "strict":
        two["target"] = dict(metric="latency", comparator="<", value=3, unit="seconds")
    if problem == "empty":
        doc["criteria"] = []
    if problem == "missing":
        one.pop("target")
    if problem == "aliases":
        one["target"] = two["target"]
    path = tmp_path / "eval_criteria.yaml"
    path.write_text(yaml.safe_dump(doc) + ("mode: llm\n" if problem == "duplicate-key" else ""))
    result = validate(path)
    assert result.returncode == 1
    if problem == "strict":
        assert "unsupported comparison" in result.stderr


def test_authoring_template_ships_the_reviewed_mixed_example():
    template = (CREATE / "references/feature-template.md").read_text()
    assert (CONTRACT / "mixed.yaml").read_text() in template

def load_metrics():
    spec = importlib.util.spec_from_file_location("metrics", METRICS)
    metrics = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(metrics)
    return metrics


def test_legacy_mirror_is_counted_once_and_the_reviewed_upgrade_keeps_product_intent(repo_ingest, tmp_path):
    reviewed = (CONTRACT / "probabilistic.yaml").read_bytes()
    entry = yaml.safe_load(reviewed)["criteria"][0]
    # A historical draft lacks an execution class and a stable graph name.
    legacy = {k: entry[k] for k in ("id", "rule_link", "method", "data_source", "evidence", "owner", "gate")}
    legacy.update(type="groundedness", pass_threshold=">= 0.95")
    items = [legacy]
    original = yaml.safe_dump({"mode": "llm", "evaluation_criteria": items,
                               "llm_evaluation": {"criteria": items}})
    source = tmp_path / "legacy.yaml"
    source.write_text(original)
    assert len(load_metrics().criteria_items(yaml.safe_load(original))) == 1
    old, = repo_ingest.parse_evals(original)
    new, = repo_ingest.parse_evals(reviewed.decode())
    for field in ("id", "rule_link", "method", "gate"):
        assert old[field] == new[field]
    assert old["pass_threshold"] + " ratio" == new["pass_threshold"]
    assert new["target"]["metric"] == old["type"]
    proposal = tmp_path / "proposal.yaml"
    proposal.write_bytes(reviewed)
    assert validate(proposal).returncode == 0
    assert source.read_text() == original


def test_shallow_map_reader_keeps_product_and_graph_ids(repo_ingest, monkeypatch):
    monkeypatch.setitem(sys.modules, "yaml", None)
    entries = repo_ingest.parse_evals((CONTRACT / "mixed.yaml").read_text())
    assert [(item["id"], item["name"]) for item in entries] == [
        ("E1", "shipped-order-protection"), ("E2", "explanation-grounding")
    ]
