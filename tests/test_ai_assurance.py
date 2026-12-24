"""The ai-assurance skill's worked example stays a draft GovKit accepts.

`references/eval-run.md` shows the evaluation the skill writes for a High-tier product. A model
copies an example's shape, so an example the pinned validator rejects would teach a broken draft.
"""

import re
import subprocess
import sys
from pathlib import Path

import yaml

from skill_paths import skill_path

CONTRACT = Path(__file__).resolve().parents[1] / "plugins" / "aipos" / "references" / "evaluation-v2"
REFERENCE = skill_path("aipos-ai-assurance") / "references" / "eval-run.md"


def _example():
    blocks = re.findall(r"```yaml\n(.*?)```", REFERENCE.read_text(encoding="utf-8"), flags=re.S)
    assert len(blocks) == 1, "eval-run.md should hold exactly one YAML example"
    return blocks[0]


def test_the_example_is_a_draft_the_pinned_validator_accepts(tmp_path):
    path = tmp_path / "validation" / "claims-triage" / "eval_criteria.yaml"
    path.parent.mkdir(parents=True)
    path.write_text(_example(), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(CONTRACT / "validate.py"), "--allow-draft", str(path)],
        cwd=path.parent, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_the_example_follows_the_high_tier():
    doc = yaml.safe_load(_example())
    assert doc["status"] == "draft"
    gates = {c["name"]: c["gate"] for c in doc["criteria"]}
    for name in ("red-team", "fairness-by-claimant-group", "human-review-control", "expert-evaluation"):
        assert gates[name] == "blocking", name
    assert gates["handler-trust"] == "advisory"
    missing = {c["name"] for c in doc["criteria"] if "target" not in c}
    asked = {q.get("name") for q in doc["open_questions"]}
    assert "fairness-by-claimant-group" in missing & asked, "a missing target is an open question"
