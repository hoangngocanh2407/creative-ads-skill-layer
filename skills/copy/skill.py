"""Copy skill (TIP-006) — 3 formats x 3 variants (MUST tier).

Formats (MUST only — no Google RSA / short-form social): Meta ad, Email,
Landing hero. Each variant is tagged with the source ``angle_id`` it derives
from. Model A: ``render()`` only assembles the prompt; the harness LLM runs it
and honors ``context.language``. Counts are enforced in-schema
(``minItems/maxItems = 3``); the server validates but never transforms output.
"""

from __future__ import annotations

from pathlib import Path
from typing import Mapping

from pydantic import BaseModel, Field

from schemas.common import get_field
from skills._base import PromptSkill

# repo root: skills/copy/skill.py -> parents[2]
_ROOT = Path(__file__).resolve().parents[2]
_RES = _ROOT / "resources"


# --- payload models (each variant tags its source angle_id) ------------------


class MetaAd(BaseModel):
    angle_id: str = Field(min_length=1)
    primary_text: str = Field(min_length=1)
    headline: str = Field(min_length=1)
    description: str = Field(min_length=1)


class Email(BaseModel):
    angle_id: str = Field(min_length=1)
    subject: str = Field(min_length=1)
    preview: str = Field(min_length=1)
    body: str = Field(min_length=1)


class LandingHero(BaseModel):
    angle_id: str = Field(min_length=1)
    headline: str = Field(min_length=1)
    subhead: str = Field(min_length=1)


class CopyOutput(BaseModel):
    """Exactly 3 variants for each of the 3 MUST formats."""

    meta_ads: list[MetaAd] = Field(min_length=3, max_length=3)
    emails: list[Email] = Field(min_length=3, max_length=3)
    landing_heroes: list[LandingHero] = Field(min_length=3, max_length=3)


# --- the skill ---------------------------------------------------------------


class CopySkill(PromptSkill):
    """Generate 3x3 ad copy from a scored angle set, tagged by angle_id."""

    skill_id = "copy"
    version = "0.1.0"
    description = (
        "Generate exactly 3 variants each for Meta ad, Email, and Landing hero, "
        "written from the selected (default top-ranked) angle and tagged with "
        "the source angle_id."
    )
    # CARRY-IN 1: needs a scored angle + the audience.
    required_fields = ("angles", "goal", "target_audience")
    output_schema = CopyOutput
    template_path = _RES / "templates" / "copy.md"
    few_shot_paths = (_RES / "few_shot" / "copy_01.md",)

    # -- angle selection (CARRY-IN 1: default to angles[0], the top-ranked) ----

    def _angle_selection(self, context) -> str:
        angles = get_field(context, "angles") or []
        ids: list[tuple[str, str]] = []
        for a in angles:
            if isinstance(a, Mapping):
                aid, name = a.get("angle_id"), a.get("name", "")
            else:
                aid, name = getattr(a, "angle_id", None), getattr(a, "name", "")
            if aid:
                ids.append((aid, name))
        if not ids:
            return ""
        selected = get_field(context, "selected_angle_id") or ids[0][0]
        listing = "\n".join(f"- {aid}: {name}" for aid, name in ids)
        if bool(get_field(context, "spread")):
            mode = (
                "MODE spread=True: distribute the 9 variants across the top "
                "angles for angle-resonance testing. Each variant tags its OWN "
                "source angle_id from the list below."
            )
        else:
            mode = (
                f'MODE spread=False (default): write ALL 9 variants from angle '
                f'"{selected}" (selected_angle_id, else top-ranked angles[0]). '
                f'Every variant tags angle_id "{selected}".'
            )
        return mode + "\nAvailable angle_ids:\n" + listing

    def build_user_sections(self, context) -> list[tuple[str, str]]:
        sections = super().build_user_sections(context)
        selection = self._angle_selection(context)
        if selection:
            insert_at = 1 if sections and sections[0][0] in ("RUBRIC", "TEMPLATE") else 0
            sections[insert_at:insert_at] = [("ANGLE SELECTION", selection)]
        return sections
