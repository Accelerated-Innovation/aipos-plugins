"""The Validate documents keep one home per section, and the format check enforces it (AI-961, AI-962, AI-984, AI-1085, AI-987).

An opportunity's Validate documents live at fixed paths under `validation/<opportunity>/`:
the evidence base, the viability brief, the commitment package (on GO) and the Development
handoff. Each section is written in one of them; the others point to it and cite its
numbered items. `fixtures/validate_artifacts/go` and `.../revise` are passing sets; each
failing case below changes one thing in a copy and expects exactly the rule it breaks.

These tests check the script's behavior on documents, not the wording of any SKILL.md.
"""

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from skill_paths import skill_path

SCRIPT = skill_path("aipos-rapid-validation") / "scripts" / "check_validate_artifacts.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures" / "validate_artifacts"


@pytest.fixture(scope="module")
def checker():
    spec = importlib.util.spec_from_file_location("check_validate_artifacts", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _copy(tmp_path, name):
    target = tmp_path / name
    shutil.copytree(FIXTURES / name, target)
    return target


def _edit(folder, document, old, new):
    path = folder / document
    text = path.read_text(encoding="utf-8")
    assert old in text, f"fixture {document} no longer contains {old!r}"
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def _rules(checker, folder):
    return [rule for _, rule, _ in checker.check(folder)]


@pytest.mark.parametrize("name", ["go", "revise"])
def test_a_complete_set_passes(checker, name):
    assert checker.check(FIXTURES / name) == []


# Rule 1 — every document is at its path.

def test_a_missing_evidence_base_fails(checker, tmp_path):
    folder = _copy(tmp_path, "go")
    (folder / "evidence-base.md").unlink()
    assert "missing-document" in _rules(checker, folder)


def test_a_go_without_a_commitment_package_fails(checker, tmp_path):
    folder = _copy(tmp_path, "go")
    (folder / "commitment-package.md").unlink()
    (folder / "development-handoff.md").unlink()
    _edit(folder, "viability-brief.md", "See commitment package Q1, Q2", "see the register")
    assert _rules(checker, folder) == ["missing-document"]


def test_a_package_without_a_brief_fails(checker, tmp_path):
    folder = _copy(tmp_path, "go")
    (folder / "viability-brief.md").unlink()
    assert "missing-document" in _rules(checker, folder)


def test_a_misnamed_document_is_not_found(checker, tmp_path):
    folder = _copy(tmp_path, "go")
    (folder / "commitment-package.md").rename(folder / "opp31-commitment-package.md")
    assert "missing-document" in _rules(checker, folder)


def test_a_handoff_is_not_required_before_a_recorded_decision(checker, tmp_path):
    folder = _copy(tmp_path, "go")
    (folder / "development-handoff.md").unlink()
    assert checker.check(folder) == []


def test_a_brief_must_state_one_decision(checker, tmp_path):
    folder = _copy(tmp_path, "go")
    _edit(folder, "viability-brief.md", "**GO** (on a narrowed scope)", "**GO / NO-GO / REVISE**")
    assert "decision-not-stated" in _rules(checker, folder)


# Rule 2 — required headings.

def test_a_missing_required_heading_fails(checker, tmp_path):
    folder = _copy(tmp_path, "go")
    _edit(folder, "development-handoff.md", "## Owners", "Owners")
    assert _rules(checker, folder) == ["missing-heading"]


# Rule 3 — a heading owned by one document does not appear in another.

@pytest.mark.parametrize("heading", ["## Evidence base", "## Unresolved register", "## Validation work completed"])
def test_a_section_copied_into_the_brief_fails(checker, tmp_path, heading):
    folder = _copy(tmp_path, "go")
    _edit(folder, "viability-brief.md", "## Output quality summary", f"{heading}\nCopied.\n\n## Output quality summary")
    assert _rules(checker, folder) == ["foreign-heading"]


def test_a_pointer_written_as_a_plain_line_passes(checker):
    text = (FIXTURES / "go" / "viability-brief.md").read_text(encoding="utf-8")
    assert "**Evidence:** evidence-base.md" in text
    assert checker.check(FIXTURES / "go") == []


# Rule 4 — selected behavior is the graph's identifier, of the right kind: the package's folder,
# then `#rule:` or `#scenario:` and the slug (AI-984).

@pytest.mark.parametrize("bad", [
    "@rule:owner-per-source",
    "aipos-dryrun/FEATURE-AIPOS-BP-capture#rule:owner-per-source",
    "AIPOS-BP-capture#scenario:owner-per-source",
    "AIPOS-BP-capture#rule:Owner_Per_Source",
    "the owner rules",
], ids=["bare-tag", "source-key-form", "wrong-kind", "slug-not-kebab", "prose"])
def test_a_selected_rule_not_in_the_graphs_form_fails(checker, tmp_path, bad):
    folder = _copy(tmp_path, "go")
    _edit(folder, "commitment-package.md", "- AIPOS-BP-capture#rule:owner-per-source", f"- {bad}")
    assert _rules(checker, folder) == ["unqualified-reference"]


# Rule 5 — the revision is a full commit SHA.

@pytest.mark.parametrize("bad", ["main", "c5629e8", "C5629E856ECD00D26C0EFDB353F9CCEA1D4D9AC7"])
def test_a_revision_that_is_not_a_full_sha_fails(checker, tmp_path, bad):
    folder = _copy(tmp_path, "go")
    _edit(folder, "commitment-package.md", "c5629e856ecd00d26c0efdb353f9ccea1d4d9ac7", bad)
    assert _rules(checker, folder) == ["revision-not-sha"]


def test_a_sha256_revision_passes(checker, tmp_path):
    folder = _copy(tmp_path, "go")
    sha256 = "a" * 64
    _edit(folder, "commitment-package.md", "c5629e856ecd00d26c0efdb353f9ccea1d4d9ac7", sha256)
    _edit(folder, "development-handoff.md", "c5629e856ecd00d26c0efdb353f9ccea1d4d9ac7", sha256)
    assert checker.check(folder) == []


def test_an_unknown_revision_is_allowed_only_while_not_ready(checker, tmp_path):
    folder = _copy(tmp_path, "go")
    (folder / "development-handoff.md").unlink()
    _edit(folder, "commitment-package.md", "c5629e856ecd00d26c0efdb353f9ccea1d4d9ac7", "unknown")
    assert checker.check(folder) == []
    _edit(folder, "commitment-package.md",
          "not ready for commitment — 2 blocking items in the unresolved register", "ready")
    assert _rules(checker, folder) == ["revision-not-sha"]


# Rule 6 — every cited item is defined in the document that owns it.

@pytest.mark.parametrize("document, old, new", [
    ("viability-brief.md", "**Rests on:** E3", "**Rests on:** E9"),
    ("viability-brief.md", "See commitment package Q1, Q2", "See commitment package Q1, Q7"),
    ("commitment-package.md", "**Contradicting evidence:** C1", "**Contradicting evidence:** C4"),
    ("development-handoff.md", "Q1 (blocking), Q2 (blocking).", "Q1 (blocking), Q2 (blocking), R5."),
])
def test_a_citation_with_no_definition_fails(checker, tmp_path, document, old, new):
    folder = _copy(tmp_path, "go")
    _edit(folder, document, old, new)
    assert _rules(checker, folder) == ["undefined-item"]


def test_an_open_question_cited_with_no_package_fails(checker, tmp_path):
    folder = _copy(tmp_path, "revise")
    _edit(folder, "viability-brief.md", "| Open | Product |", "| Open (see commitment package Q1) | Product |")
    assert _rules(checker, folder) == ["undefined-item"]


@pytest.mark.parametrize("text", [
    "FEATURE-AIPOS-BP-capture U7", "AIPOS-BP-handover U3", "launch in FY26 Q3", "the 2027 Q1 pilot",
    "pasted from the Q4 planning session log", "the Q3 roadmap", "due Q1 2027", "a Q2-review item",
])
def test_numbers_that_belong_to_something_else_are_not_citations(checker, tmp_path, text):
    folder = _copy(tmp_path, "go")
    _edit(folder, "viability-brief.md", "it is what testing supported", f"it is what testing supported ({text})")
    assert checker.check(folder) == []


@pytest.mark.parametrize("text", ["Q4 blocks commitment", "see Q3 for the threshold", "Q5 planning"])
def test_a_quarter_like_citation_with_no_definition_still_fails(checker, tmp_path, text):
    folder = _copy(tmp_path, "go")
    _edit(folder, "viability-brief.md", "it is what testing supported", f"it is what testing supported ({text})")
    assert _rules(checker, folder) == ["undefined-item"]


# Rule 7 — no package or handoff beside a NO-GO or REVISE brief.

def test_a_package_beside_a_revise_fails(checker, tmp_path):
    folder = _copy(tmp_path, "revise")
    shutil.copy(FIXTURES / "go" / "commitment-package.md", folder)
    assert "package-without-go" in _rules(checker, folder)


def test_a_handoff_beside_a_no_go_fails(checker, tmp_path):
    folder = _copy(tmp_path, "revise")
    _edit(folder, "viability-brief.md", "**REVISE**", "**NO-GO**")
    shutil.copy(FIXTURES / "go" / "development-handoff.md", folder)
    assert "package-without-go" in _rules(checker, folder)


# Rule 8 — the package binds the problem, decision thread and opportunity ref the decision is
# recorded against, copied from the evidence base (AI-962).

@pytest.mark.parametrize("line", [
    "**Problem:** PRB-31\n",
    "**Decision thread:** DT-31\n",
    "**Opportunity ref:** OPP-31\n",
])
def test_a_package_missing_a_binding_fails(checker, tmp_path, line):
    folder = _copy(tmp_path, "go")
    _edit(folder, "commitment-package.md", line, "")
    assert _rules(checker, folder) == ["missing-binding"]


def test_an_unknown_binding_is_allowed_only_while_not_ready(checker, tmp_path):
    folder = _copy(tmp_path, "go")
    _edit(folder, "commitment-package.md", "**Problem:** PRB-31", "**Problem:** unknown")
    assert checker.check(folder) == []
    _edit(folder, "commitment-package.md",
          "not ready for commitment — 2 blocking items in the unresolved register", "ready")
    assert _rules(checker, folder) == ["missing-binding"]


@pytest.mark.parametrize("old, new", [
    ("**Problem:** PRB-31", "**Problem:** prb-31"),
    ("**Decision thread:** DT-31", "**Decision thread:** thread:DT-31"),
    ("**Opportunity ref:** OPP-31", "**Opportunity ref:** OPP-32"),
])
def test_a_binding_that_differs_from_the_evidence_base_fails(checker, tmp_path, old, new):
    folder = _copy(tmp_path, "go")
    _edit(folder, "commitment-package.md", old, new)
    assert _rules(checker, folder) == ["binding-mismatch"]


def test_a_proposed_problem_binds_its_problem_id_as_the_opportunity_ref(checker, tmp_path):
    folder = _copy(tmp_path, "go")
    for document in ("evidence-base.md", "commitment-package.md"):
        _edit(folder, document, "**Problem:** PRB-31", "**Problem:** prop-3f9a1c0e7b2d4e68")
        _edit(folder, document, "**Opportunity ref:** OPP-31", "**Opportunity ref:** prop-3f9a1c0e7b2d4e68")
    assert checker.check(folder) == []


def test_a_binding_the_evidence_base_does_not_know_yet_is_not_a_mismatch(checker, tmp_path):
    folder = _copy(tmp_path, "go")
    _edit(folder, "evidence-base.md", "**Decision thread:** DT-31", "**Decision thread:** unknown")
    assert checker.check(folder) == []


# Rule 9 — the package names the baseline its selection is in, and whether the graph holds it
# (AI-984).

@pytest.mark.parametrize("line", [
    "**Repository:** acme/setup-blueprint\n",
    "**Baseline tag:** baseline/setup-blueprint/1\n",
    "**Indexed:** yes — the graph holds the tag at this commit and every selected scenario, read 2026-12-16\n",
], ids=["repository", "baseline-tag", "indexed"])
def test_a_package_missing_a_baseline_line_fails(checker, tmp_path, line):
    folder = _copy(tmp_path, "go")
    _edit(folder, "commitment-package.md", line, "")
    assert _rules(checker, folder) == ["missing-binding"]


@pytest.mark.parametrize("bad", ["Acme/Setup-Blueprint", "setup-blueprint", "https://github.com/acme/x"])
def test_a_repository_not_in_lowercase_owner_name_fails(checker, tmp_path, bad):
    folder = _copy(tmp_path, "go")
    _edit(folder, "commitment-package.md", "**Repository:** acme/setup-blueprint", f"**Repository:** {bad}")
    assert _rules(checker, folder) == ["repository-name"]


@pytest.mark.parametrize("bad", [
    "main", "v1.2.0", "baseline/setup-blueprint", "baseline/setup-blueprint/0",
    "baseline/Setup_Blueprint/1", "baseline/setup-blueprint/1/extra",
])
def test_a_baseline_tag_not_named_by_opportunity_and_number_fails(checker, tmp_path, bad):
    folder = _copy(tmp_path, "go")
    _edit(folder, "commitment-package.md", "**Baseline tag:** baseline/setup-blueprint/1", f"**Baseline tag:** {bad}")
    assert _rules(checker, folder) == ["baseline-tag-name"]


def _ready(folder):
    _edit(folder, "commitment-package.md",
          "not ready for commitment — 2 blocking items in the unresolved register", "ready")


def test_a_ready_package_with_a_published_baseline_passes(checker, tmp_path):
    folder = _copy(tmp_path, "go")
    _ready(folder)
    assert checker.check(folder) == []


def test_a_baseline_not_confirmed_in_the_graph_is_allowed_only_while_not_ready(checker, tmp_path):
    folder = _copy(tmp_path, "go")
    _edit(folder, "commitment-package.md",
          "**Indexed:** yes — the graph holds the tag at this commit and every selected scenario, read 2026-12-16",
          "**Indexed:** not confirmed — no graph is connected")
    assert checker.check(folder) == []
    _ready(folder)
    assert _rules(checker, folder) == ["not-indexed"]


@pytest.mark.parametrize("line, unknown", [
    ("**Repository:** acme/setup-blueprint", "**Repository:** unknown"),
    ("**Baseline tag:** baseline/setup-blueprint/1", "**Baseline tag:** unknown — not tagged yet"),
], ids=["repository", "baseline-tag"])
def test_an_unknown_baseline_line_is_allowed_only_while_not_ready(checker, tmp_path, line, unknown):
    folder = _copy(tmp_path, "go")
    _edit(folder, "commitment-package.md", line, unknown)
    assert checker.check(folder) == []
    _ready(folder)
    assert _rules(checker, folder) == ["missing-binding"]


# A package checked inside its repository: a selected feature edited after the bound commit
# makes it stale.

def _git(root, *args):
    return subprocess.run(["git", "-C", str(root), "-c", "user.name=test", "-c", "user.email=test@example.com",
                           "-c", "commit.gpgsign=false", *args], check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def repository(tmp_path):
    """A repository with the two selected packages committed, and the go set bound to that commit."""
    root = tmp_path / "spec"
    for package in ("AIPOS-BP-capture", "AIPOS-BP-handover"):
        feature = root / "features" / package / "acceptance.feature"
        feature.parent.mkdir(parents=True)
        feature.write_text(f"Feature: {package}\n\n  Scenario: one\n    Given a start\n", encoding="utf-8")
    _git(tmp_path, "init", "-q", str(root))
    _git(root, "add", ".")
    _git(root, "commit", "-qm", "baseline")
    folder = root / "validation" / "setup-blueprint"
    shutil.copytree(FIXTURES / "go", folder)
    _edit(folder, "commitment-package.md", "c5629e856ecd00d26c0efdb353f9ccea1d4d9ac7", _git(root, "rev-parse", "HEAD"))
    _ready(folder)
    return root, folder


def test_a_package_unchanged_since_its_commit_passes(checker, repository):
    _, folder = repository
    assert checker.check(folder) == []


@pytest.mark.parametrize("change", ["edit", "commit", "delete"])
def test_a_selected_feature_changed_since_the_commit_is_stale(checker, repository, change):
    root, folder = repository
    feature = root / "features" / "AIPOS-BP-handover" / "acceptance.feature"
    if change == "delete":
        feature.unlink()
    else:
        feature.write_text(feature.read_text(encoding="utf-8") + "    Then it changed\n", encoding="utf-8")
    if change == "commit":
        _git(root, "commit", "-qam", "edit after the tag")
    findings = checker.check(folder)
    assert [rule for _, rule, _ in findings] == ["stale-baseline"]
    assert "features/AIPOS-BP-handover/acceptance.feature" in findings[0][2]


def test_a_change_outside_the_selected_features_is_not_stale(checker, repository):
    root, folder = repository
    (root / "features" / "AIPOS-BP-capture" / "nfrs.md").write_text("# NFRs\n", encoding="utf-8")
    other = root / "features" / "AIPOS-BP-other" / "acceptance.feature"
    other.parent.mkdir()
    other.write_text("Feature: other\n", encoding="utf-8")
    _git(root, "add", ".")
    _git(root, "commit", "-qm", "unrelated")
    assert checker.check(folder) == []


def test_a_stale_package_that_says_it_is_not_ready_passes(checker, repository):
    root, folder = repository
    feature = root / "features" / "AIPOS-BP-capture" / "acceptance.feature"
    feature.write_text("Feature: changed\n", encoding="utf-8")
    _edit(folder, "commitment-package.md", "**Commitment readiness:** ready",
          "**Commitment readiness:** not ready for commitment — selected scenarios changed since the tag")
    assert checker.check(folder) == []


def test_a_commit_the_checkout_does_not_hold_fails(checker, repository):
    root, folder = repository
    _edit(folder, "commitment-package.md", _git(root, "rev-parse", "HEAD"), "0" * 40)
    assert _rules(checker, folder) == ["revision-not-found"]


def test_a_folder_outside_a_checkout_is_not_checked_for_staleness(checker, tmp_path):
    folder = tmp_path / "validation" / "setup-blueprint"
    shutil.copytree(FIXTURES / "go", folder)
    _ready(folder)
    assert checker.check(folder) == []


# Rule 11 — a pilot agreement, when present, has its sections and ties every success criterion
# to a decision rule (AI-987). It is optional: the passing sets above have none.

CRITERION = ("| S1 | U1, C1 | Working days from start to a first complete configuration | 5 or fewer [A] "
             "| more than 15 [A] | Carry into the viability brief as evidence for GO | Repeat with one more partner "
             "| Stop: the blueprint does not change the time |")


def _with_pilot(tmp_path, name="revise"):
    folder = _copy(tmp_path, name)
    shutil.copy(FIXTURES / "pilot-agreement.md", folder / "pilot-agreement.md")
    return folder


@pytest.mark.parametrize("name", ["go", "revise"])
def test_a_pilot_agreement_beside_a_set_passes(checker, tmp_path, name):
    assert checker.check(_with_pilot(tmp_path, name)) == []


def test_a_pilot_agreement_without_criteria_fails(checker, tmp_path):
    folder = _with_pilot(tmp_path)
    _edit(folder, "pilot-agreement.md", CRITERION + "\n", "")
    assert _rules(checker, folder) == ["no-success-criteria"]


def test_a_criterion_that_settles_nothing_fails(checker, tmp_path):
    folder = _with_pilot(tmp_path)
    _edit(folder, "pilot-agreement.md", "| S1 | U1, C1 |", "| S1 | |")
    assert _rules(checker, folder) == ["criterion-not-tied"]


def test_a_criterion_without_an_action_at_weak_fails(checker, tmp_path):
    folder = _with_pilot(tmp_path)
    _edit(folder, "pilot-agreement.md", "| Stop: the blueprint does not change the time |", "| |")
    assert _rules(checker, folder) == ["criterion-without-rule"]


def test_a_criterion_without_a_threshold_fails(checker, tmp_path):
    folder = _with_pilot(tmp_path)
    _edit(folder, "pilot-agreement.md", "| 5 or fewer [A] |", "| |")
    assert _rules(checker, folder) == ["criterion-without-rule"]


def test_a_pilot_agreement_missing_a_section_fails(checker, tmp_path):
    folder = _with_pilot(tmp_path)
    _edit(folder, "pilot-agreement.md", "## Exit terms — for Legal & Compliance", "Exit terms:")
    assert _rules(checker, folder) == ["missing-heading"]


def test_a_pilot_agreement_citing_an_undefined_item_fails(checker, tmp_path):
    folder = _with_pilot(tmp_path)
    _edit(folder, "pilot-agreement.md", "| S1 | U1, C1 |", "| S1 | U9 |")
    assert _rules(checker, folder) == ["undefined-item"]


def test_another_document_may_use_a_pilot_section_name(checker, tmp_path):
    folder = _with_pilot(tmp_path)
    path = folder / "viability-brief.md"
    path.write_text(path.read_text(encoding="utf-8") + "\n## Open terms\nNone.\n", encoding="utf-8")
    assert checker.check(folder) == []


# The command line.

def _run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, encoding="utf-8")


def test_the_command_exits_zero_on_a_passing_set():
    result = _run(str(FIXTURES / "go"))
    assert result.returncode == 0, result.stdout + result.stderr


def test_the_command_exits_one_and_names_each_finding(tmp_path):
    folder = _copy(tmp_path, "go")
    (folder / "evidence-base.md").unlink()
    result = _run(str(folder))
    assert result.returncode == 1
    assert "evidence-base.md: missing-document:" in result.stdout


def test_the_command_exits_two_without_a_folder(tmp_path):
    assert _run(str(tmp_path / "absent")).returncode == 2
    assert _run().returncode == 2


# Rule 12 — the conformance check, when present.
def _conforming(tmp_path):
    folder = _copy(tmp_path, "go")
    shutil.copy(FIXTURES / "conformance.md", folder)
    return folder


def test_a_set_with_a_conformance_check_passes(checker, tmp_path):
    assert checker.check(_conforming(tmp_path)) == []


def test_another_document_may_use_a_conformance_section_name(checker, tmp_path):
    folder = _conforming(tmp_path)
    _edit(folder, "viability-brief.md", "## Next", "## Evaluation notes\nSee the conformance check.\n\n## Next")
    assert checker.check(folder) == []


def test_a_conformance_check_missing_a_section_fails(checker, tmp_path):
    folder = _conforming(tmp_path)
    _edit(folder, "conformance.md", "## Sign-offs", "## Approvals")
    assert "missing-heading" in _rules(checker, folder)


@pytest.mark.parametrize("bad", ["**Status:** Ready, 2026-12-04", "**Status:** 2026-12-04"])
def test_a_conformance_status_that_is_not_met_or_not_met_fails(checker, tmp_path, bad):
    folder = _conforming(tmp_path)
    _edit(folder, "conformance.md", "**Status:** Met, 2026-12-04", bad)
    assert _rules(checker, folder) == ["status-not-stated"]


@pytest.mark.parametrize("old, new", [
    ("| Every blocking criterion passes | yes |", "| Every blocking criterion passes | not met: red-team not run |"),
    ("Signed by Sam Okafor (Security lead) on 2026-12-04, as stated by Sam Okafor", "Not signed"),
])
def test_met_with_an_open_requirement_fails(checker, tmp_path, old, new):
    folder = _conforming(tmp_path)
    _edit(folder, "conformance.md", old, new)
    assert _rules(checker, folder) == ["met-with-open-requirement"]


def test_not_met_with_open_requirements_passes(checker, tmp_path):
    folder = _conforming(tmp_path)
    _edit(folder, "conformance.md", "**Status:** Met, 2026-12-04", "**Status:** Not met, 2026-12-04")
    _edit(folder, "conformance.md", "| Every required sign-off recorded | yes |", "| Every required sign-off recorded | not met: Security |")
    _edit(folder, "conformance.md", "Signed by Sam Okafor (Security lead) on 2026-12-04, as stated by Sam Okafor", "Not signed")
    assert checker.check(folder) == []


@pytest.mark.parametrize("bad", [
    "Signed by Sam Okafor on 2026-12-04, as stated by Sam Okafor",
    "Signed by Sam Okafor (Security lead), as stated by Sam Okafor",
    "Signed by Sam Okafor (Security lead) on 2026-12-04",
    "Signed by Security",
])
def test_a_sign_off_without_who_role_date_and_source_fails(checker, tmp_path, bad):
    folder = _conforming(tmp_path)
    _edit(folder, "conformance.md", "Signed by Sam Okafor (Security lead) on 2026-12-04, as stated by Sam Okafor", bad)
    assert _rules(checker, folder) == ["sign-off-incomplete"]


def test_a_conformance_citation_with_no_definition_fails(checker, tmp_path):
    folder = _conforming(tmp_path)
    _edit(folder, "conformance.md", "areas the intake rated low.", "areas the intake rated low; see U99.")
    assert "undefined-item" in _rules(checker, folder)
