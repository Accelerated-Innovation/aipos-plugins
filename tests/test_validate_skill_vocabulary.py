"""The Validate skills name the lifecycle in plain words and never number it.

The Validate phase is organised as phase, stage and activity, and every activity has an outline
identifier (09.01, 09.02 ... 12.07) listed in docs/lifecycle/validate.md. Those identifiers are
for maintainers. A skill that cites them teaches the model that the numbers matter: it repeats
them in its output, and from there they reach plans and code. The skills also no longer describe
this part of the lifecycle as a "pillar", and the flat step numbers (43 to 60) that the outline
replaced must not come back.

This test is a deliberate exception to the rule that tests assert behaviour, never instructional
wording. It does not check how any instruction is phrased, and it does not require any wording to
be present. It only checks that a short list of identifiers is absent from the text a model reads:
SKILL.md, README.md and references/. Evals are out of scope; they may cite fixture files by name.

The patterns are tested too, so a pattern that is too broad cannot fail ordinary text (a skill's
own "Step 3", a price such as $10.05) and one that is too narrow cannot pass a banned identifier.
"""

import re

import pytest

from skill_paths import skill_path

VALIDATE_SKILLS = (
    "aipos-rapid-validation",
    "aipos-feature-create",
    "aipos-feature-refine",
    "aipos-feature-slice",
    "aipos-ai-assurance",
)

BANNED = {
    "the word pillar (name the phase instead: the Validate phase, Development, Continuous Discovery)": re.compile(
        r"\bpillars?\b", re.IGNORECASE
    ),
    "an old lifecycle step number (43 to 60)": re.compile(
        r"\bsteps?\s+(?:4[3-9]|5[0-9]|60)\b", re.IGNORECASE
    ),
    "an outline activity identifier for a Validate stage (09.01 to 12.99)": re.compile(
        r"(?<![\w$.])(?:09|1[0-2])\.(?:0[1-9]|[1-9][0-9])(?!\w|\.\d)"
    ),
}


def _model_facing_text(skill_dir):
    for name in ("SKILL.md", "README.md"):
        path = skill_dir / name
        if path.is_file():
            yield path
    references = skill_dir / "references"
    if references.is_dir():
        yield from sorted(references.glob("*.md"))


def _violations(text):
    for line_number, line in enumerate(text.splitlines(), start=1):
        for reason, pattern in BANNED.items():
            for match in pattern.finditer(line):
                yield line_number, match.group(0), reason


@pytest.mark.parametrize("skill", VALIDATE_SKILLS)
def test_validate_skills_name_the_lifecycle_without_numbers_or_pillars(skill):
    skill_dir = skill_path(skill)
    files = list(_model_facing_text(skill_dir))
    assert files, f"{skill} has no SKILL.md, README.md or references to check"

    found = [
        f"{path.relative_to(skill_dir).as_posix()}:{line}: {text!r} is {reason}"
        for path in files
        for line, text, reason in _violations(path.read_text(encoding="utf-8"))
    ]
    assert not found, (
        f"{skill} must name stages and activities in plain words "
        "(see docs/lifecycle/validate.md):\n" + "\n".join(found)
    )


@pytest.mark.parametrize(
    "text",
    [
        "the end of Pillar 2",
        "the AIPOS pillar that retires risk",
        "PILLARS of the lifecycle",
        "as step 55 says",
        "Steps 43 to 60",
        "activity 12.03 has no skill",
        "(09.01)",
        "see 10.06.",
    ],
)
def test_banned_identifiers_are_caught(text):
    assert list(_violations(text)), f"expected {text!r} to be flagged"


@pytest.mark.parametrize(
    "text",
    [
        "### Step 3: Review scenario quality",
        "Steps 3 through 10 run internally",
        "a price of $10.05",
        "version 1.15.0",
        "release 2.10.05 of the engine",
        "version 10.05.1",
        "a full weekly cycle",
        "handles 30-60 open claims",
        "scores 10.5 out of 12",
        "the Validate phase and the validation gate",
    ],
)
def test_ordinary_text_is_not_flagged(text):
    assert not list(_violations(text)), f"did not expect {text!r} to be flagged"
