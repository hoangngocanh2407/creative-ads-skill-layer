"""Performance INTERPRET prompt skill (TIP-008, component b).

Takes the ``analyze_performance`` tool output (``performance_metrics``) and has
the harness LLM reason it into win/lose patterns, attributions, and iteration
recommendations. Model A: ``render()`` only assembles the prompt — the server
never calls an LLM here.

Gating: required = ``performance`` only (the tool output the harness appends to
``CampaignContext.performance``). ``angles``/``copy`` are optional-but-used for
attribution and are NOT gated. Cross-context id references (pattern ->
angle_id/hook/audience) reuse the SAME pattern noted for the TIP-010 shared util
— no second validator is invented here (CARRY-IN 7).
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field

from skills._base import PromptSkill

# repo root: skills/performance/interpret.py -> parents[2]
_ROOT = Path(__file__).resolve().parents[2]
_RES = _ROOT / "resources"


# --- output models -----------------------------------------------------------


class Attribution(BaseModel):
    """Attributes an observed pattern to angle/hook/audience dimensions."""

    pattern: str = Field(min_length=1)
    angle_id: Optional[str] = None
    hook: Optional[str] = None
    audience: Optional[str] = None
    evidence: Optional[str] = None


class IterationRecommendation(BaseModel):
    recommendation: str = Field(min_length=1)
    rationale: str = Field(min_length=1)
    target_angle_id: Optional[str] = None
    expected_metric_impact: Optional[str] = None


class PerformanceInterpretOutput(BaseModel):
    win_patterns: list[str] = Field(default_factory=list)
    lose_patterns: list[str] = Field(default_factory=list)
    attributions: list[Attribution] = Field(default_factory=list)
    # AC4: at least one iteration recommendation.
    iteration_recommendations: list[IterationRecommendation] = Field(min_length=1)


# --- the skill ---------------------------------------------------------------


class PerformanceInterpretSkill(PromptSkill):
    """Interpret computed performance metrics into patterns + iteration advice."""

    skill_id = "performance_interpret"
    version = "0.1.0"
    description = (
        "Interpret computed performance metrics into win/lose patterns, "
        "attributions to angle/hook/audience, and at least one iteration "
        "recommendation. Conclusions ignore low_volume rows."
    )
    required_fields = ("performance",)
    output_schema = PerformanceInterpretOutput
    template_path = _RES / "templates" / "performance_interpret.md"
    few_shot_paths = (_RES / "few_shot" / "performance_interpret_01.md",)

    def _interpret_instructions(self) -> str:
        return (
            "Interpret the provided performance metrics (context.performance):\n"
            "- Derive win_patterns from top_performers and lose_patterns from "
            "bottom_performers. IGNORE low_volume_flagged rows — they are "
            "inconclusive (volume guardrail).\n"
            "- For attributions, link each pattern to the angle_id / hook / "
            "audience from the row dimensions, using the provided angles/copy "
            "when present to add context.\n"
            "- Produce AT LEAST ONE iteration_recommendation grounded in the "
            "metrics (what to scale, cut, or re-test, and why)."
        )

    def build_user_sections(self, context) -> list[tuple[str, str]]:
        sections = super().build_user_sections(context)
        extra = [("INTERPRET INSTRUCTIONS", self._interpret_instructions())]
        insert_at = 1 if sections and sections[0][0] in ("RUBRIC", "TEMPLATE") else 0
        sections[insert_at:insert_at] = extra
        return sections
