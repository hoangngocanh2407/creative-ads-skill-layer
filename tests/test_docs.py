"""Docs / structure / consistency tests (TIP-012a).

Includes the doc-drift guard (CARRY-IN 1): each skill's documented gate in
docs/skill-reference.md must equal the code's required_fields.
"""

from __future__ import annotations

import re
from pathlib import Path

from skills.ab_test import ABTestSkill
from skills.copy import CopySkill
from skills.performance import PerformanceInterpretSkill
from skills.research import ResearchSkill
from skills.strategy_angle import StrategyAngleSkill
from tests.support import ROOT

PROMPT_SKILLS = [
    ResearchSkill(),
    StrategyAngleSkill(),
    CopySkill(),
    ABTestSkill(),
    PerformanceInterpretSkill(),
]
SKILL_GATES = {s.skill_id: set(s.required_fields) for s in PROMPT_SKILLS}
SKILLREF = (ROOT / "docs" / "skill-reference.md").read_text(encoding="utf-8")


def _doc_gates() -> dict[str, set[str]]:
    gates: dict[str, set[str]] = {}
    for block in re.split(r"^## `", SKILLREF, flags=re.M)[1:]:
        sid = block.split("`", 1)[0]
        m = re.search(r"\*\*required_fields:\*\*\s*(.+)", block)
        if m:
            gates[sid] = set(re.findall(r"`([a-z_]+)`", m.group(1)))
    return gates


def test_doc_drift_guard_gates_match_code():
    """REQ-017 guard: documented gates == code required_fields for every skill."""
    documented = _doc_gates()
    for sid, code_gate in SKILL_GATES.items():
        assert sid in documented, f"{sid} has no documented required_fields"
        assert documented[sid] == code_gate, (sid, documented[sid], code_gate)


def test_docs_and_mit_license_present():
    for rel in ["docs/install.md", "docs/skill-reference.md", "docs/workflows.md", "README.md"]:
        assert (ROOT / rel).exists(), rel
    assert "MIT License" in (ROOT / "LICENSE").read_text(encoding="utf-8")


def test_resource_consistency_per_skill():
    """REQ-014: each MUST skill has rubric/template + >=1 few-shot."""
    for s in PROMPT_SKILLS:
        has_guide = (s.rubric_path and Path(s.rubric_path).exists()) or (
            s.template_path and Path(s.template_path).exists()
        )
        few_shot = [p for p in s.few_shot_paths if Path(p).exists()]
        assert has_guide and len(few_shot) >= 1, s.skill_id


def test_repo_structure_matches_blueprint():
    """REQ-018: key files/dirs from the Blueprint exist."""
    must = [
        "server/app.py", "server/registry.py", "schemas/common.py", "schemas/export.py",
        "skills/_base.py", "skills/research", "skills/strategy_angle", "skills/copy",
        "skills/ab_test", "skills/performance", "resources/rubrics", "resources/templates",
        "resources/few_shot", "examples/sample_meta_ads.csv", "examples/sample_campaign",
        "tests", "docs", "pyproject.toml", "LICENSE", "README.md",
    ]
    for rel in must:
        assert (ROOT / rel).exists(), rel
