#!/usr/bin/env python3
"""Check the structure of an opportunity's Validate documents in a spec repo.

The Validate phase hands on up to four documents, at fixed paths under
`validation/<opportunity>/`: the evidence base, the viability brief, the
commitment package (on GO) and the Development handoff (after a recorded GO).
A pilot agreement may sit beside them; when it does, it is checked too: its
sections, and every success criterion naming what it settles, both thresholds
and an action for each.
The package binds the problem, decision thread and opportunity reference the
decision is recorded against, copied from the evidence base, and the baseline the
selection is in: repository, baseline tag, commit and whether the graph holds it.
When the folder sits in a git checkout of that repository, the check also reports a
selected feature package whose `acceptance.feature` has changed since the bound commit:
the decision would be made against text the baseline does not hold.
An AI product may also have a conformance check (`conformance.md`): when it is present,
its sections are checked, it states Met or Not met, it says Met only when every requirement
in its Result table is met and every sign-off is recorded, and each recorded sign-off names
who, their role, the date and who stated it. Being optional, it owns no heading.
Each section has exactly one home. The others point to it and cite its numbered
items (E, C, U in the evidence base; R in the brief; Q in the package) instead
of copying them.

This check reads one opportunity folder and reports where that structure is
broken. It checks structure only: whether the content is right is the reviewers'
call. Read-only; it never edits a document.

Usage:
    check_validate_artifacts.py validation/<opportunity>/

Exit status: 0 when nothing is found, 1 when anything is, 2 on a usage error.
"""

import re
import subprocess
import sys
from pathlib import Path

EVIDENCE = "evidence-base.md"
BRIEF = "viability-brief.md"
PACKAGE = "commitment-package.md"
HANDOFF = "development-handoff.md"
PILOT = "pilot-agreement.md"
CONFORMANCE = "conformance.md"

# The second-level headings each document must have, in the words its template uses.
# A heading matches when it starts with these words.
REQUIRED = {
    EVIDENCE: (
        "Evidence base",
        "Mandate ledger",
        "Validation work completed",
        "Results and evidence log",
        "Contradicting evidence",
        "Unverified claims",
    ),
    BRIEF: (
        "Validation Decision recommendation",
        "1. Is the problem real and worth solving",
        "2. Will the proposed solution actually solve it",
        "3. Is it feasible and economic",
        "Gap and risk log",
        "Output quality summary",
        "Recommended MVP scope",
        "Next",
    ),
    PACKAGE: (
        "Bindings",
        "Selected Rules",
        "Selected scenarios",
        "Exclusions and reasons",
        "Unresolved register",
        "Evidence that bears on the selection",
        "Authority and next action",
    ),
    HANDOFF: (
        "Decision",
        "Final Build Spec",
        "Changes since the Preliminary Build Spec",
        "Evaluation criteria and guardrails",
        "Architecture and data constraints",
        "Carried open questions",
        "Owners",
    ),
    PILOT: (
        "Evidence base",
        "Hypothesis",
        "Partners and why them",
        "Scope",
        "Success criteria and decision rule",
        "Duration",
        "Data terms",
        "Exit terms",
        "Open terms",
        "What this can't prove",
    ),
    CONFORMANCE: (
        "Risk tier",
        "Evaluation",
        "Sign-offs",
        "Result",
        "What this doesn't cover",
    ),
}

# Documents that may be absent at any stage and own no heading: another document may use their
# section names (a brief's own "Hypothesis") without pointing to them.
OPTIONAL = (PILOT, CONFORMANCE)
# The columns of a success criterion that must be filled: what it settles, the strong and weak
# thresholds, and the action at each.
CRITERION_COLUMNS = ("Settles", "Strong", "Weak", "At strong", "At weak")

# Which document defines each kind of numbered item.
ITEM_OWNER = {"E": EVIDENCE, "C": EVIDENCE, "U": EVIDENCE, "R": BRIEF, "Q": PACKAGE}

HEADING_RE = re.compile(r"^##\s+(.+?)\s*$")
DEFINED_RE = re.compile(r"^\|\s*([ECURQ])(\d+)\s*\|")
CITED_RE = re.compile(r"(?<![\w/#.-])([ECURQ])(\d+)\b")
# A token in front of a number that makes it someone else's item: a feature key
# (`FEATURE-x U1`, `AIPOS-BP-capture U1`), the word "feature", or a fiscal year or
# year (`FY26 Q3`, `2026 Q1`).
FOREIGN_PREFIX_RE = re.compile(r"(?:[A-Za-z0-9_.]+-[A-Za-z0-9_.-]+|feature|FY\d{2,4}|\d{4})\W*$", re.IGNORECASE)
# A calendar quarter named by what follows it (`Q4 planning session`, `the Q3 roadmap`,
# `Q1 2027`). Only Q1 to Q4; a real open question (`Q4 blocks commitment`) is still a citation.
QUARTER_SUFFIX_RE = re.compile(
    r"^[\s-]*(?:\d{4}\b|FY\d{2,4}\b|(?:planning|plans?|roadmaps?|reviews?|sessions?|OKRs?|targets?"
    r"|goals?|budgets?|close|earnings|results|board|offsite|kick-?off|release|launch)\b)",
    re.IGNORECASE,
)
# The graph's identifier: the feature package's folder under `features/`, then the kind and slug.
REF_RE = re.compile(
    r"^(?P<package>[A-Za-z0-9_][A-Za-z0-9._-]*)"
    r"#(?P<kind>rule|scenario):(?P<slug>[a-z0-9]+(?:-[a-z0-9]+)*)$"
)
SHA_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
REVISION_RE = re.compile(r"^\*\*Immutable source revision:\*\*\s*(.*)$", re.MULTILINE)
DECISION_RE = re.compile(r"^##\s+Validation Decision recommendation:?(.*)$", re.MULTILINE)
# The graph identifiers a commitment is recorded against. The package binds all three; the
# evidence base header is where they are first written, and the package copies them from there.
BINDINGS = ("Problem", "Decision thread", "Opportunity ref")
# The baseline the selection is in. The graph registers repositories in lowercase `owner/name`,
# and a Validate baseline is tagged `baseline/<opportunity>/<n>`.
REPOSITORY_RE = re.compile(r"^[a-z0-9_.-]+/[a-z0-9_.-]+$")
BASELINE_TAG_RE = re.compile(r"^baseline/[a-z0-9]+(?:-[a-z0-9]+)*/[1-9][0-9]*$")
# A sign-off in the conformance check: "Signed by <person> (<role>) on <date>, as stated by <who>".
SIGNED_RE = re.compile(r"^Signed by [^()]+?\s\([^()]+\) on [^,]+, as stated by \S.*$")


def _strip(value):
    return value.strip().strip("`*<> ").strip()


def headings(text):
    return [m.group(1) for m in (HEADING_RE.match(line) for line in text.splitlines()) if m]


def _starts(heading, wanted):
    return heading.lower().startswith(wanted.lower())


def section(text, name):
    """The lines under the second-level heading that starts with `name`."""
    lines, inside = [], False
    for line in text.splitlines():
        match = HEADING_RE.match(line)
        if match:
            inside = _starts(match.group(1), name)
            continue
        if line.startswith("# "):
            inside = False
        if inside:
            lines.append(line)
    return lines


def binding(text, name):
    """The value on the `**<name>:**` line, or None when there is no such line."""
    match = re.search(rf"^\*\*{re.escape(name)}:\*\*[ \t]*(.*)$", text, re.MULTILINE)
    return _strip(match.group(1)) if match else None


def _cell(value):
    return value.strip()


def _unknown(value):
    return value.lower().startswith("unknown")


def _git(root, *args):
    """Run git in `root`; the completed process, or None when git cannot run."""
    try:
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    except OSError:
        return None


def repository_root(folder):
    """The checkout `validation/<opportunity>/` sits in, or None when it is not the top of one."""
    root = Path(folder).resolve().parent.parent
    result = _git(root, "rev-parse", "--show-toplevel")
    if result is None or result.returncode != 0:
        return None
    return root if Path(result.stdout.strip()).resolve() == root else None


def selected_packages(text):
    """The feature packages the selected Rules and scenarios are in, in order of first mention."""
    packages = []
    for heading in ("Selected Rules", "Selected scenarios"):
        for line in section(text, heading):
            item = line.strip()
            match = REF_RE.match(_strip(item[2:])) if item.startswith(("- ", "* ")) else None
            if match and match.group("package") not in packages:
                packages.append(match.group("package"))
    return packages


def decision(brief_text):
    """GO, NO-GO or REVISE as the brief states it; None when it states none or several."""
    match = DECISION_RE.search(brief_text)
    if not match:
        return None
    words = set(re.findall(r"NO-GO|REVISE|(?<!NO-)\bGO\b", match.group(1)))
    return words.pop() if len(words) == 1 else None


def citations(text):
    found = []
    for line in text.splitlines():
        if REVISION_RE.match(line):
            continue
        for match in CITED_RE.finditer(line):
            if FOREIGN_PREFIX_RE.search(line[: match.start()]):
                continue
            if (match.group(1) == "Q" and 1 <= int(match.group(2)) <= 4
                    and QUARTER_SUFFIX_RE.match(line[match.end():])):
                continue
            found.append((match.group(1), int(match.group(2))))
    return found


def defined(text):
    return {(m.group(1), int(m.group(2))) for m in (DEFINED_RE.match(line) for line in text.splitlines()) if m}


def table_rows(lines):
    """The cells of each body row of the first Markdown table in `lines`."""
    rows, body = [], False
    for line in lines:
        item = line.strip()
        if not item.startswith("|"):
            if body:
                break
            continue
        cells = [_strip(cell) for cell in item.strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells if cell):
            body = True
        elif body:
            rows.append(cells)
    return rows


def check(folder):
    """Return the findings for one opportunity folder, as (document, rule, message)."""
    folder = Path(folder)
    docs = {name: (folder / name).read_text(encoding="utf-8")
            for name in REQUIRED if (folder / name).is_file()}
    findings = []

    def found(document, rule, message):
        findings.append((document, rule, message))

    # 1. Every document is at its path.
    if EVIDENCE not in docs:
        found(EVIDENCE, "missing-document", "the evidence base is not at its path")
    verdict = decision(docs[BRIEF]) if BRIEF in docs else None
    if BRIEF in docs and verdict is None:
        found(BRIEF, "decision-not-stated", "the recommendation line does not state exactly one of GO, NO-GO or REVISE")
    if BRIEF not in docs and (PACKAGE in docs or HANDOFF in docs):
        found(BRIEF, "missing-document", "a commitment package or handoff exists, but the viability brief is not at its path")
    if verdict == "GO" and PACKAGE not in docs:
        found(PACKAGE, "missing-document", "the brief recommends GO, but the commitment package is not at its path")

    # 7. No package or handoff beside a NO-GO or REVISE.
    if verdict in ("NO-GO", "REVISE"):
        for name in (PACKAGE, HANDOFF):
            if name in docs:
                found(name, "package-without-go", f"exists beside a {verdict} brief; there is nothing to commit")

    # 2. Required headings; 3. no heading owned by another document.
    for name, text in docs.items():
        present = headings(text)
        for wanted in REQUIRED[name]:
            if not any(_starts(h, wanted) for h in present):
                found(name, "missing-heading", f'no "## {wanted}" section')
        for heading in present:
            for owner, owned in REQUIRED.items():
                if owner in OPTIONAL:
                    continue
                if owner != name and any(_starts(heading, o) for o in owned) \
                        and not any(_starts(heading, w) for w in REQUIRED[name]):
                    found(name, "foreign-heading", f'"## {heading}" belongs to {owner}; point to it instead')

    # 4. Selected behavior is qualified; 5. the revision is a full SHA.
    if PACKAGE in docs:
        text = docs[PACKAGE]
        for heading, kind in (("Selected Rules", "rule"), ("Selected scenarios", "scenario")):
            for line in section(text, heading):
                item = line.strip()
                if not item.startswith(("- ", "* ")):
                    continue
                ref = _strip(item[2:])
                match = REF_RE.match(ref)
                if not match or match.group("kind") != kind:
                    found(PACKAGE, "unqualified-reference",
                          f'"{ref}" under {heading} is not <package>#{kind}:<slug>, '
                          "with <package> the folder under features/")
        not_ready = "not ready" in text.lower()
        for name in (PACKAGE, HANDOFF):
            if name not in docs:
                continue
            for raw in REVISION_RE.findall(docs[name]):
                value = _strip(raw)
                if SHA_RE.match(value):
                    continue
                if value.lower().startswith("unknown") and name == PACKAGE and not_ready:
                    continue
                found(name, "revision-not-sha",
                      f'revision "{value}" is not a full commit SHA (40 or 64 hexadecimal characters)')

    # 8. The package binds the problem, decision thread and opportunity ref, as the evidence
    # base records them. Unknown is allowed only while the package says it is not ready.
    if PACKAGE in docs:
        text = docs[PACKAGE]
        not_ready = "not ready" in text.lower()
        for name in BINDINGS:
            value = binding(text, name)
            if not value:
                found(PACKAGE, "missing-binding", f'no "**{name}:**" identifier under Bindings')
                continue
            if _unknown(value):
                if not not_ready:
                    found(PACKAGE, "missing-binding",
                          f"{name} is unknown, but the package does not say it is not ready for commitment")
                continue
            recorded = binding(docs[EVIDENCE], name) if EVIDENCE in docs else None
            if recorded and not _unknown(recorded) and recorded != value:
                found(PACKAGE, "binding-mismatch",
                      f'{name} "{value}" differs from the evidence base\'s "{recorded}"; copy it exactly')

    # 9. The package names the baseline its selection is in, and says whether the graph holds
    # it. Unknown, or not confirmed, is allowed only while the package says it is not ready.
    if PACKAGE in docs:
        text = docs[PACKAGE]
        not_ready = "not ready" in text.lower()
        for name, pattern, rule in (("Repository", REPOSITORY_RE, "repository-name"),
                                    ("Baseline tag", BASELINE_TAG_RE, "baseline-tag-name")):
            value = binding(text, name)
            if not value:
                found(PACKAGE, "missing-binding", f'no "**{name}:**" line under Bindings')
            elif _unknown(value):
                if not not_ready:
                    found(PACKAGE, "missing-binding",
                          f"{name} is unknown, but the package does not say it is not ready for commitment")
            elif not pattern.match(value):
                expected = "lowercase owner/name" if rule == "repository-name" else "baseline/<opportunity>/<n>"
                found(PACKAGE, rule, f'{name} "{value}" is not {expected}')
        indexed = binding(text, "Indexed")
        if not indexed:
            found(PACKAGE, "missing-binding", 'no "**Indexed:**" line under Bindings')
        elif not indexed.lower().startswith("yes") and not not_ready:
            found(PACKAGE, "not-indexed",
                  "the graph is not confirmed to hold the baseline, but the package does not say it is not ready for commitment")

    # 10. No selected package has changed since the bound commit. Checked only when the folder
    # is in a checkout of the repository; a stale package must say it is not ready.
    if PACKAGE in docs:
        text = docs[PACKAGE]
        revision = binding(text, "Immutable source revision") or ""
        root = repository_root(folder) if SHA_RE.match(revision) else None
        if root is not None and "not ready" not in text.lower():
            held = _git(root, "cat-file", "-e", f"{revision}^{{commit}}")
            if held.returncode != 0:
                found(PACKAGE, "revision-not-found",
                      f"commit {revision} is not in this checkout; fetch the baseline tag, or bind the commit it names")
            else:
                for package in selected_packages(text):
                    path = f"features/{package}/acceptance.feature"
                    if _git(root, "diff", "--quiet", revision, "--", path).returncode != 0:
                        found(PACKAGE, "stale-baseline",
                              f"{path} has changed since {revision[:12]}; the package is not ready for "
                              "commitment until a new baseline tag is published and bound")

    # 11. A pilot agreement's success criteria are tied to a decision rule: each row names what it
    # settles, both thresholds and the action at each.
    if PILOT in docs:
        rows = [line.strip() for line in section(docs[PILOT], "Success criteria and decision rule")
                if line.strip().startswith("|")]
        header = [_cell(c) for c in rows[0].strip("|").split("|")] if rows else []
        criteria = [r for r in rows[1:] if not re.fullmatch(r"[|\s:-]+", r)]
        if not criteria:
            found(PILOT, "no-success-criteria", "the success criteria table has no criterion")
        for row in criteria:
            cells = dict(zip(header, (_cell(c) for c in row.strip("|").split("|"))))
            label = cells.get("#") or row[:30]
            for column in CRITERION_COLUMNS:
                if not cells.get(column):
                    rule = "criterion-not-tied" if column == "Settles" else "criterion-without-rule"
                    found(PILOT, rule, f'success criterion {label} has no "{column}"')

    # 12. The conformance check states Met or Not met, says Met only when nothing is open, and
    # records each sign-off with who, their role, the date and who stated it.
    if CONFORMANCE in docs:
        text = docs[CONFORMANCE]
        status = (binding(text, "Status") or "").lower()
        met = status.startswith("met")
        if not met and not status.startswith("not met"):
            found(CONFORMANCE, "status-not-stated", 'the "**Status:**" line does not start with Met or Not met')
        for cells in table_rows(section(text, "Sign-offs")):
            signed = cells[2] if len(cells) > 2 else ""
            if signed.startswith("Signed by") and not SIGNED_RE.match(signed):
                found(CONFORMANCE, "sign-off-incomplete",
                      f'"{signed}" is not "Signed by <person> (<role>) on <date>, as stated by <who>"')
            elif met and not signed.startswith("Signed by"):
                found(CONFORMANCE, "met-with-open-requirement",
                      f'the status is Met, but the sign-off for {cells[0]} is "{signed}"')
        if met:
            for cells in table_rows(section(text, "Result")):
                state = cells[1] if len(cells) > 1 else ""
                if not state.lower().startswith("yes"):
                    found(CONFORMANCE, "met-with-open-requirement",
                          f'the status is Met, but "{cells[0]}" is "{state}"')

    # 6. Every cited item is defined in the document that owns it.
    for name, text in docs.items():
        for letter, number in sorted(set(citations(text))):
            owner = ITEM_OWNER[letter]
            if owner in docs and (letter, number) in defined(docs[owner]):
                continue
            where = owner if owner in docs else f"{owner} (not present)"
            found(name, "undefined-item", f"{letter}{number} is cited but not defined in {where}")

    return findings


def main(argv):
    if len(argv) != 2 or not Path(argv[1]).is_dir():
        print(__doc__.strip().split("\n\n")[-2], file=sys.stderr)
        return 2
    findings = check(argv[1])
    for document, rule, message in findings:
        print(f"{document}: {rule}: {message}")
    if not findings:
        print("ok: the Validate documents follow the format")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
