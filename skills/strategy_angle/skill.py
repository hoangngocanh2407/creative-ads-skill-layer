"""Strategy & Angle skill (TIP-005) — the core differentiator.

Returns EXACTLY 5 ranked creative angles, each scored on a fixed 6-dimension
weighted rubric. Model A: ``render()`` only assembles the prompt (rubric +
scoring instructions + differentiation context + embedded ``output_schema``);
the harness LLM runs it.

Single source of truth for the weights lives here in
:data:`ANGLE_DIMENSION_WEIGHTS` (machine-readable, referenced by tests) and is
mirrored by the harness-facing rubric ``resources/rubrics/angle_scoring.md``.
``compute_weighted_score`` and the injected prompt text are both derived from
that one dict, so they cannot drift (CARRY-IN 3).
"""

from __future__ import annotations

from pathlib import Path
from typing import Mapping

from pydantic import BaseModel, Field, model_validator

from schemas.common import get_field
from skills._base import PromptSkill

# repo root: skills/strategy_angle/skill.py -> parents[2]
_ROOT = Path(__file__).resolve().parents[2]
_RES = _ROOT / "resources"

# --- SINGLE SOURCE OF TRUTH for the rubric weights (sum must be 100) ----------
ANGLE_DIMENSION_WEIGHTS: dict[str, int] = {
    "insight_depth": 25,
    "hook_strength": 20,
    "differentiation": 20,
    "audience_fit": 15,
    "proof": 10,
    "action_clarity": 10,
}
assert sum(ANGLE_DIMENSION_WEIGHTS.values()) == 100, "rubric weights must sum to 100"


def compute_weighted_score(scores: "AngleScores | Mapping[str, int]") -> float:
    """weighted_score = sum(score*weight)/100, rounded to 2 decimals.

    Accepts an :class:`AngleScores` model or a plain mapping of the 6 dimension
    scores. This is the formula TIP-010 references to verify golden output.
    """
    data = scores.model_dump() if isinstance(scores, BaseModel) else dict(scores)
    total = sum(data[dim] * weight for dim, weight in ANGLE_DIMENSION_WEIGHTS.items())
    return round(total / 100, 2)


# --- payload models ----------------------------------------------------------


class AngleScores(BaseModel):
    """The 6 rubric dimensions, each scored as an integer 1-5."""

    insight_depth: int = Field(ge=1, le=5)
    hook_strength: int = Field(ge=1, le=5)
    differentiation: int = Field(ge=1, le=5)
    audience_fit: int = Field(ge=1, le=5)
    proof: int = Field(ge=1, le=5)
    action_clarity: int = Field(ge=1, le=5)


class Angle(BaseModel):
    """A single creative angle (Blueprint D10)."""

    angle_id: str
    name: str
    big_idea: str
    hook: str
    proof_points: list[str] = Field(default_factory=list)
    emotional_driver: str
    target_segment: str
    suggested_channel: str
    cta: str
    scores: AngleScores
    weighted_score: float = Field(ge=1, le=5)
    rationale: str = Field(min_length=1)  # non-empty required


class Strategy(BaseModel):
    """Campaign strategy framing the angles."""

    objective: str
    funnel_stage: str
    channels: list[str] = Field(default_factory=list)


class StrategyAngleOutput(BaseModel):
    """Output payload: a strategy plus EXACTLY 5 ranked angles."""

    strategy: Strategy
    angles: list[Angle] = Field(min_length=5, max_length=5)

    @model_validator(mode="after")
    def _angles_sorted_descending(self) -> "StrategyAngleOutput":
        scores = [a.weighted_score for a in self.angles]
        if any(scores[i] < scores[i + 1] for i in range(len(scores) - 1)):
            raise ValueError("angles must be sorted by weighted_score descending")
        return self


# --- the skill ---------------------------------------------------------------


class StrategyAngleSkill(PromptSkill):
    """Generate 5 ranked, rubric-scored angles from research + goal + audience."""

    skill_id = "strategy_angle"
    version = "0.1.0"
    description = (
        "Generate exactly 5 creative angles ranked by a 6-dimension weighted "
        "score (Insight 25 / Hook 20 / Differentiation 20 / Audience fit 15 / "
        "Proof 10 / Action 10). The scoring rubric is the project's core "
        "differentiator."
    )
    # CARRY-IN 1: gate on real audience by scoring time (unlike Research).
    required_fields = ("research", "goal", "target_audience")
    output_schema = StrategyAngleOutput
    rubric_path = _RES / "rubrics" / "angle_scoring.md"
    few_shot_paths = (_RES / "few_shot" / "strategy_angle_01.md",)

    # -- prompt assembly (CARRY-IN 6: inject rubric via the hook) -------------

    def _scoring_instructions(self) -> str:
        dim_lines = "\n".join(
            f"- {dim} (weight {w})" for dim, w in ANGLE_DIMENSION_WEIGHTS.items()
        )
        formula = " + ".join(f"{dim}*{w}" for dim, w in ANGLE_DIMENSION_WEIGHTS.items())
        return (
            "Generate EXACTLY 5 distinct angles. Score EVERY angle on all 6 "
            "rubric dimensions (each an integer 1-5):\n"
            f"{dim_lines}\n"
            f"Compute weighted_score = ({formula}) / 100, rounded to 2 decimals "
            "(range 1.00-5.00).\n"
            "Sort the 5 angles by weighted_score DESCENDING. Every angle MUST "
            "include a non-empty rationale justifying its scores and fit."
        )

    def _differentiation_context(self, context) -> str:
        """Summarize research.competitor_positioning to drive Differentiation."""
        research = get_field(context, "research")
        if research is None:
            return ""
        if isinstance(research, Mapping):
            comp = research.get("competitor_positioning")
        else:
            comp = getattr(research, "competitor_positioning", None)
        if not comp:
            return ""
        lines = []
        for c in comp:
            if isinstance(c, Mapping):
                name, pos, weak = c.get("competitor", ""), c.get("positioning", ""), c.get("weaknesses", [])
            else:
                name = getattr(c, "competitor", "")
                pos = getattr(c, "positioning", "")
                weak = getattr(c, "weaknesses", [])
            line = f"- {name}: {pos}"
            if weak:
                line += f" (weaknesses: {', '.join(weak)})"
            lines.append(line)
        if not lines:
            return ""
        return (
            "Use these competitor positionings to score and justify the "
            "Differentiation dimension; aim angles at the unclaimed whitespace:\n"
            + "\n".join(lines)
        )

    def build_user_sections(self, context) -> list[tuple[str, str]]:
        sections = super().build_user_sections(context)
        extra: list[tuple[str, str]] = [("SCORING INSTRUCTIONS", self._scoring_instructions())]
        diff = self._differentiation_context(context)
        if diff:
            extra.append(("DIFFERENTIATION CONTEXT (from research.competitor_positioning)", diff))
        # Insert right after the RUBRIC section so the rubric stays primary.
        insert_at = 1 if sections and sections[0][0] == "RUBRIC" else 0
        sections[insert_at:insert_at] = extra
        return sections
