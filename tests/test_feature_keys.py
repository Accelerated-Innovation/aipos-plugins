"""Feature keys agree between feature-create, workflow-create and map-render (AI-958).

The 3 Dec 2026 Validate dry run wrote two packages in opportunity mode with no tracker
(folders `AIPOS-BP-capture`, `AIPOS-BP-handover`) and a journey whose references used
the folder names. The ingester keyed the packages `FEATURE-<folder>`, so all 19
references dangled. `fixtures/folder_keys` is that corpus and that journey, with the
references in their correct form.

The rule under test is the one in plugins/aipos/references/spec-identifiers.md,
"Feature keys".
"""

import copy
import json
import pathlib
import subprocess
import sys

import pytest

from skill_paths import skill_path

FIXTURE = pathlib.Path(__file__).resolve().parent / "fixtures" / "folder_keys"


@pytest.fixture(scope="module")
def dryrun_features(repo_ingest):
    return repo_ingest.walk(str(FIXTURE / "features"), "dir", "")


@pytest.fixture(scope="module")
def dryrun_workflow():
    return json.loads((FIXTURE / "workflow.json").read_text(encoding="utf-8"))


def _errors(result):
    return [d for d in result["diagnostics"] if d["level"] == "error"]


def _write_package(root, folder, source_text=""):
    d = root / folder
    d.mkdir(parents=True)
    (d / "acceptance.feature").write_text(
        "Feature: Example\n\n  @rule:a-rule\n  Rule: A rule\n\n"
        "    @scenario:a-scenario\n    Scenario: A scenario\n      Given a thing\n"
        "      Then it holds\n",
        encoding="utf-8",
    )
    if source_text:
        (d / "feature_source.md").write_text(source_text, encoding="utf-8")
    return d


# ------------------------------------------------------------- one canonical key

def test_a_package_with_no_tracker_key_is_keyed_feature_folder(dryrun_features):
    assert sorted(f["key"] for f in dryrun_features) == [
        "FEATURE-AIPOS-BP-capture", "FEATURE-AIPOS-BP-handover"]


def test_a_tracker_key_in_feature_source_is_kept(repo_ingest, tmp_path):
    _write_package(tmp_path, "blueprint-capture",
                   "# Capture\n\n| | |\n|---|---|\n| **Key** | AI-958 |\n")
    [feat] = repo_ingest.walk(str(tmp_path), "dir", "")
    assert feat["key"] == "AI-958"


@pytest.mark.parametrize("folder, expected", [
    ("AI-958-blueprint", "AI-958"),       # tracker key in the folder name
    ("ai204_content_and_gates", "AI-204"),  # the letters+digits folder pattern
    ("AIPOS-BP-capture", "FEATURE-AIPOS-BP-capture"),
    ("inv_full", "FEATURE-inv_full"),
    # The two folder shapes spec-identifiers.md tells authors to avoid, and why.
    ("v2-capture", "V-2"),
    ("FEATURE-claims", "FEATURE-FEATURE-claims"),
])
def test_derivation_order_is_unchanged(repo_ingest, folder, expected):
    assert repo_ingest.derive_key(folder, "", "", "dir", "") == expected


def test_epic_no_longer_changes_the_prefix(repo_ingest):
    """Decision 7 Dec 2026 (option a). The same package used to answer to
    `AI-957-<folder>` or `FEATURE-<folder>` depending on how the ingester ran."""
    assert repo_ingest.derive_key("AIPOS-BP-capture", "", "", "dir", "AI-957") == \
        "FEATURE-AIPOS-BP-capture"


def test_the_epic_flag_warns_and_is_ignored(tmp_path):
    out = tmp_path / "features.json"
    script = skill_path("aipos-map-render") / "scripts" / "repo_ingest.py"
    run = subprocess.run(
        [sys.executable, str(script), str(FIXTURE / "features"), "-o", str(out),
         "--epic", "AI-957"],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert run.returncode == 0, run.stderr
    assert "--epic is deprecated and ignored" in run.stderr
    keys = sorted(f["key"] for f in json.loads(out.read_text(encoding="utf-8")))
    assert keys == ["FEATURE-AIPOS-BP-capture", "FEATURE-AIPOS-BP-handover"]


def test_the_same_corpus_always_yields_the_same_keys(repo_ingest):
    first = [f["key"] for f in repo_ingest.walk(str(FIXTURE / "features"), "dir", "")]
    again = [f["key"] for f in repo_ingest.walk(str(FIXTURE / "features"), "dir", "AI-1")]
    assert first == again


# ------------------------------------------------------------- the journey resolves

def test_the_dry_run_journey_resolves_first_time(workflow_resolve, dryrun_workflow,
                                                 dryrun_features):
    result = workflow_resolve.resolve(dryrun_workflow, dryrun_features)
    assert _errors(result) == []
    assert result["ok"] is True


def test_every_dry_run_reference_uses_a_key_the_corpus_carries(dryrun_workflow,
                                                               dryrun_features):
    keys = {f["key"] for f in dryrun_features}
    folders = {pathlib.Path(f["sourcePath"]).name for f in dryrun_features}
    refs = [r for a in dryrun_workflow["activities"] for r in a.get("behavior", [])]
    assert len(refs) == 19
    for ref in refs:
        feature_key = ref.split("/", 1)[1].split("#", 1)[0]
        assert feature_key in keys
        assert feature_key not in folders


# ------------------------------------------------------------- a wrong key is explained

def test_a_folder_name_used_as_a_key_gets_a_hint(workflow_resolve, dryrun_workflow,
                                                 dryrun_features):
    wf = copy.deepcopy(dryrun_workflow)
    wf["activities"][0]["behavior"] = ["aipos-dryrun/AIPOS-BP-capture#rule:save-and-resume"]

    result = workflow_resolve.resolve(wf, dryrun_features)
    [dangling] = [d for d in result["diagnostics"] if d["code"] == "dangling-ref"]

    assert dangling["activity"] == wf["activities"][0]["id"]
    assert dangling["suggestion"] == "aipos-dryrun/FEATURE-AIPOS-BP-capture#rule:save-and-resume"
    assert "did you mean" in dangling["message"]
    assert result["ok"] is False


def test_the_dry_run_failure_replays_with_a_hint_on_every_reference(workflow_resolve,
                                                                    dryrun_workflow,
                                                                    dryrun_features):
    """The 3 Dec failure itself: every reference written with the folder name. All 19
    still dangle -- the hint never resolves a reference for the author -- and each one
    names the reference that would have worked."""
    wf = copy.deepcopy(dryrun_workflow)
    originals = {}
    for activity in wf["activities"]:
        rewritten = []
        for ref in activity.get("behavior", []):
            bare = ref.replace("/FEATURE-", "/", 1)
            originals[bare] = ref
            rewritten.append(bare)
        activity["behavior"] = rewritten

    result = workflow_resolve.resolve(wf, dryrun_features)
    dangling = [d for d in result["diagnostics"] if d["code"] == "dangling-ref"]

    assert len(dangling) == 19
    assert all(d["suggestion"] == originals[d["ref"]] for d in dangling)


def test_a_missing_feature_that_is_not_a_folder_gets_no_hint(workflow_resolve,
                                                             dryrun_workflow,
                                                             dryrun_features):
    wf = copy.deepcopy(dryrun_workflow)
    wf["activities"][0]["behavior"] = ["aipos-dryrun/FEATURE-not-here#rule:save-and-resume"]

    result = workflow_resolve.resolve(wf, dryrun_features)
    [dangling] = [d for d in result["diagnostics"] if d["code"] == "dangling-ref"]

    assert "suggestion" not in dangling
