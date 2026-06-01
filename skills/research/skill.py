"""Research skill (TIP-004) — merged market + competitor + audience (MUST tier).

Follows the ``_base`` :class:`~skills._base.PromptSkill` pattern. Model A: the
server never calls an LLM — ``render()`` only assembles the prompt and the
harness runs it. No live web access; the prompt instructs the model to reason
over the provided inputs only (TIP-004 constraint / CARRY-IN 4).

Gating (CARRY-IN 1): required = ``brand_brief, product_info, goal``. The skill
must run on a *minimal* brief and still PRODUCE an audience first-pass
(``audience_signals``). ``target_audience`` and ``competitor_links`` are
optional-but-used — embedded in the prompt when present, never gated.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field

from skills._base import PromptSkill

# repo root: skills/research/skill.py -> parents[2]
_ROOT = Path(__file__).resolve().parents[2]
_RES = _ROOT / "resources"


class AudienceSignal(BaseModel):
    """A first-pass audience signal (the 'audience first-pass')."""

    pain: str
    motivation: str
    objection: str


class CompetitorPositioning(BaseModel):
    """How one competitor is positioned, inferred from provided inputs."""

    competitor: str
    positioning: str
    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)


class ResearchOutput(BaseModel):
    """Output payload for the research skill.

    ``model_json_schema()`` of this model is what ``render()`` embeds (the
    TIP-002/003 contract), and the same model validates golden output later.
    ``market_summary`` is the only required field so a thin/empty brief still
    yields a sparse-but-valid result (AC3); list fields default to empty.
    """

    market_summary: str
    trends: list[str] = Field(default_factory=list)
    competitor_positioning: list[CompetitorPositioning] = Field(default_factory=list)
    messaging_patterns: list[str] = Field(default_factory=list)
    whitespace_gaps: list[str] = Field(default_factory=list)
    audience_signals: list[AudienceSignal] = Field(default_factory=list)


class ResearchSkill(PromptSkill):
    """MUST-tier research skill (market + competitor + audience merged)."""

    skill_id = "research"
    version = "0.1.0"
    description = (
        "Merged market + competitor + audience research. Produces a market "
        "summary, trends, competitor positioning, messaging patterns, "
        "whitespace gaps, and a first-pass audience signal set — reasoning over "
        "provided inputs only (no live web access)."
    )
    # CARRY-IN 1: gate on the minimal brief only.
    required_fields = ("brand_brief", "product_info", "goal")
    output_schema = ResearchOutput
    template_path = _RES / "templates" / "research.md"
    few_shot_paths = (
        _RES / "few_shot" / "research_01.md",
        _RES / "few_shot" / "research_02.md",
    )
