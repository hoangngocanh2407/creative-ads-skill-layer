"""Schema-contract tests (TIP-010). Structure/contract only — never LLM quality."""

from __future__ import annotations

import json
import re
import subprocess
import sys

import pytest
from pydantic import BaseModel, ValidationError

from schemas.common import (
    CampaignContext,
    ErrorOutput,
    SkillOutput,
    validate_context,
    validate_output,
)
from skills.ab_test import ABTestOutput, ABTestSkill
from skills.copy import CopyOutput, CopySkill
from skills.export_schemas import SKILL_OUTPUT_MODELS, export_skill_schemas
from skills.performance import (
    PerformanceInterpretOutput,
    PerformanceInterpretSkill,
)
from skills.research import ResearchOutput, ResearchSkill
from skills.strategy_angle import (
    ANGLE_DIMENSION_WEIGHTS,
    StrategyAngleOutput,
    StrategyAngleSkill,
    compute_weighted_score,
)
from tests.support import ROOT, extract_golden

# golden file -> payload model
GOLDENS = [
    ("research_01.md", ResearchOutput),
    ("research_02.md", ResearchOutput),
    ("strategy_angle_01.md", StrategyAngleOutput),
    ("copy_01.md", CopyOutput),
    ("ab_test_01.md", ABTestOutput),
    ("performance_interpret_01.md", PerformanceInterpretOutput),
]

# skill -> a minimal non-gated context (so render() embeds the schema)
SKILL_CONTEXTS = [
    (ResearchSkill(), {"brand_brief": "b", "product_info": "p", "goal": "g"}),
    (StrategyAngleSkill(), {"research": {"market_summary": "m"}, "goal": "g", "target_audience": "ta"}),
    (CopySkill(), {"angles": [{"angle_id": "ANG-01", "name": "n"}], "goal": "g", "target_audience": "ta"}),
    (ABTestSkill(), {"copy": {"meta_ads": [{"angle_id": "ANG-01"}]}, "goal": "g", "target_audience": "ta"}),
    (PerformanceInterpretSkill(), {"performance": {"rows_normalized": 1}}),
]


@pytest.mark.parametrize("golden_file,model", GOLDENS)
def test_golden_output_validates(golden_file, model):
    """Every skill's golden output validates against its output_schema."""
    model(**extract_golden(golden_file))


@pytest.mark.parametrize("skill,ctx", SKILL_CONTEXTS)
def test_render_embeds_valid_schema(skill, ctx):
    """A non-gated render embeds the skill's output_schema JSON."""
    msgs = skill.render(ctx)
    assert isinstance(msgs, list), f"{skill.skill_id} unexpectedly gated"
    blob = "\n".join(m["content"] for m in msgs)
    assert "OUTPUT SCHEMA" in blob and '"properties"' in blob
    assert skill.output_schema_json() == skill.output_schema.model_json_schema()


def test_envelope_serializes():
    j = SkillOutput(skill_id="s", version="0.1.0", campaign_id="c", payload={"a": 1}).model_dump()
    assert set(j) == {"skill_id", "version", "campaign_id", "payload"}


def test_error_output_shape():
    e = ErrorOutput(error_code="x", message="m", missing_fields=["f"])
    assert e.missing_fields == ["f"]


def test_campaign_context_valid_and_rejects_bad():
    ok = validate_context({"brand_brief": "b", "product_info": "p", "goal": "g"})
    assert isinstance(ok, CampaignContext)
    bad = validate_context({"brand_brief": "b"})
    assert isinstance(bad, ErrorOutput)
    assert set(bad.missing_fields) == {"product_info", "goal"}


def test_validate_output_paths():
    class M(BaseModel):
        q: str

    assert isinstance(validate_output({"q": "x"}, M, skill_id="s"), SkillOutput)
    assert isinstance(validate_output({}, M), ErrorOutput)


def test_weighted_score_matches_formula_2dp():
    """weighted_score == sum(score*weight)/100 rounded to 2 decimals (every angle)."""
    out = StrategyAngleOutput(**extract_golden("strategy_angle_01.md"))
    for angle in out.angles:
        assert compute_weighted_score(angle.scores) == angle.weighted_score
        assert round(angle.weighted_score, 2) == angle.weighted_score


def test_weight_drift_guard():
    """angle_scoring.md weights table must equal ANGLE_DIMENSION_WEIGHTS."""
    text = (ROOT / "resources" / "rubrics" / "angle_scoring.md").read_text(encoding="utf-8")
    parsed = {k: int(v) for k, v in re.findall(r"`(\w+)`\s*\|\s*(\d+)%", text)}
    assert parsed == ANGLE_DIMENSION_WEIGHTS


def test_import_cleanliness_no_warning_and_copy_key():
    """Fresh import of schemas.common emits no UserWarning; model_dump shows 'copy'.

    Runs in a SUBPROCESS so a real fresh import is tested (under -W error any
    UserWarning aborts) without reloading/polluting the in-process module graph.
    """
    code = (
        "import schemas.common as c\n"
        "ctx = c.CampaignContext(brand_brief='b', product_info='p', goal='g')\n"
        "assert 'copy' in ctx.model_dump()\n"
        "print('ok')\n"
    )
    result = subprocess.run(
        [sys.executable, "-W", "error::UserWarning", "-c", code],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "ok" in result.stdout


def test_skill_schema_exporter(tmp_path):
    """Skill-side exporter writes a valid JSON Schema per MUST payload model."""
    written = export_skill_schemas(out_dir=tmp_path)
    assert len(written) == len(SKILL_OUTPUT_MODELS)
    for path in written:
        data = json.loads(path.read_text(encoding="utf-8"))
        assert "properties" in data or "type" in data


# --- AC2: deliberately malformed output must FAIL validation -----------------


def test_malformed_strategy_rejected():
    bad = extract_golden("strategy_angle_01.md")
    bad["angles"] = bad["angles"][:4]  # only 4 angles
    with pytest.raises(ValidationError):
        StrategyAngleOutput(**bad)


def test_malformed_copy_rejected():
    bad = extract_golden("copy_01.md")
    bad["meta_ads"] = bad["meta_ads"][:2]  # only 2 variants
    with pytest.raises(ValidationError):
        CopyOutput(**bad)


def test_malformed_research_rejected():
    with pytest.raises(ValidationError):
        ResearchOutput(trends=["x"])  # missing required market_summary


# --- additive evidence tests (TIP-012a) --------------------------------------

_SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


@pytest.mark.parametrize("skill,ctx", SKILL_CONTEXTS)
def test_skill_has_semver_version_embedded(skill, ctx):
    """REQ-006: each skill carries a semver version, embedded in its prompt."""
    assert _SEMVER.match(skill.version)
    msgs = skill.render(ctx)
    assert f"v{skill.version}" in msgs[0]["content"]


@pytest.mark.parametrize("skill,ctx", SKILL_CONTEXTS)
def test_render_language_directive_en_vi(skill, ctx):
    """REQ-012: render honors language (en default English, vi Vietnamese)."""
    en = skill.render({**ctx, "language": "en"})
    vi = skill.render({**ctx, "language": "vi"})
    assert "English" in en[0]["content"]
    assert "Vietnamese" in vi[0]["content"]


def test_field_gating_single_source_and_errors():
    """REQ-013: field-gating uses the shared helper and returns ErrorOutput."""
    import schemas.common as common
    import skills._base as base

    assert base.common_missing_fields is common.missing_fields
    r = StrategyAngleSkill().render({"research": {"x": 1}, "goal": "g"})  # no target_audience
    assert isinstance(r, ErrorOutput)
    assert r.missing_fields == ["target_audience"]
