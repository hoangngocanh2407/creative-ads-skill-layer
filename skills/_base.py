"""Reusable framework every prompt-skill follows (TIP-003).

Model A: the server NEVER calls an LLM. A ``PromptSkill`` only *assembles* a
prompt (system + user messages) that embeds the skill's rubric, few-shot
examples, and ``output_schema``, and instructs the harness LLM to return JSON
matching that schema in the requested language.

Field-gating (REQ-013): if required ``CampaignContext`` inputs are absent,
``render()`` returns an :class:`~schemas.common.ErrorOutput` listing the
``missing_fields`` instead of a prompt — skills are field-gated, never order-gated.

Skill modules stay uniform (same attributes + ``render`` contract) so they are
swappable, and :func:`register_skill` lets ``server/registry.py`` register each
one as an MCP prompt with its resources as MCP resources.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping, Optional, Sequence, Union

from pydantic import BaseModel

from schemas.common import ErrorOutput, get_field
from schemas.common import missing_fields as common_missing_fields

# Human-readable language names for the output-language instruction.
_LANGUAGE_NAMES = {"en": "English", "vi": "Vietnamese"}


# --- context access helpers (accept a CampaignContext or a plain dict) -------


def _context_to_dict(context: Any) -> dict:
    """Normalize a context (model or mapping) to a plain dict, dropping Nones."""
    if isinstance(context, BaseModel):
        data = context.model_dump()
    elif isinstance(context, Mapping):
        data = dict(context)
    else:
        data = {}
    return {k: v for k, v in data.items() if v is not None}


# --- the skill base ----------------------------------------------------------


class PromptSkill:
    """Base class for every prompt-skill.

    Subclasses set the class attributes and (optionally) override
    :meth:`build_user_sections`. They do NOT re-implement field-gating or the
    system instruction — those stay uniform across all skills.
    """

    skill_id: str = ""
    version: str = "0.1.0"
    description: str = ""

    # CampaignContext fields that MUST be present (inputs and/or prior outputs).
    required_fields: Sequence[str] = ()

    # Pydantic model describing the skill's output payload shape.
    output_schema: Optional[type[BaseModel]] = None

    # Resource file paths (may not exist yet — loading is tolerant).
    rubric_path: Optional[Path] = None
    template_path: Optional[Path] = None
    few_shot_paths: Sequence[Path] = ()

    # -- introspection --------------------------------------------------------

    def missing_fields(self, context: Any) -> list[str]:
        """Return the required fields that are absent/empty in ``context``.

        Delegates to :func:`schemas.common.missing_fields` so ``render()`` and
        the test suite share a single source of truth.
        """
        return common_missing_fields(context, self.required_fields)

    def output_schema_json(self) -> dict:
        """JSON Schema for the skill's output payload (``{}`` if unset)."""
        if self.output_schema is None:
            return {}
        return self.output_schema.model_json_schema()

    def resource_items(self) -> list[tuple[str, Path]]:
        """Yield (kind, path) for every declared resource, existing or not."""
        items: list[tuple[str, Path]] = []
        if self.rubric_path:
            items.append(("rubric", Path(self.rubric_path)))
        if self.template_path:
            items.append(("template", Path(self.template_path)))
        for i, p in enumerate(self.few_shot_paths):
            items.append((f"few_shot_{i}", Path(p)))
        return items

    # -- resource loading (tolerant) ------------------------------------------

    @staticmethod
    def _load_text(path: Optional[Path]) -> str:
        if not path:
            return ""
        path = Path(path)
        if not path.exists():
            return ""
        return path.read_text(encoding="utf-8")

    def _load_few_shot(self) -> str:
        chunks = []
        for i, p in enumerate(self.few_shot_paths, start=1):
            text = self._load_text(Path(p))
            if text.strip():
                chunks.append(f"### Example {i}\n{text.strip()}")
        return "\n\n".join(chunks)

    # -- prompt assembly ------------------------------------------------------

    def _system_message(self, language: str) -> str:
        lang_name = _LANGUAGE_NAMES.get(language, "English")
        return (
            f'You are executing the "{self.skill_id}" skill '
            f"(v{self.version}) of the creative-ads-skill-layer.\n"
            "Rules:\n"
            "1. Follow the provided rubric/template exactly.\n"
            "2. Return ONLY a single JSON object that validates against the "
            "provided output_schema (no prose, no markdown fences).\n"
            f"3. Write all natural-language output in {lang_name} "
            f'(language code "{language}").'
        )

    def build_user_sections(self, context: Any) -> list[tuple[str, str]]:
        """Return ordered (title, body) sections for the user message.

        Subclasses may override to add skill-specific sections; the default
        covers rubric, template, few-shot, context, and output_schema.
        """
        rubric = self._load_text(self.rubric_path)
        template = self._load_text(self.template_path)
        few_shot = self._load_few_shot()
        context_json = json.dumps(_context_to_dict(context), ensure_ascii=False, indent=2)
        schema_json = json.dumps(self.output_schema_json(), ensure_ascii=False, indent=2)

        sections: list[tuple[str, str]] = []
        if rubric.strip():
            sections.append(("RUBRIC", rubric.strip()))
        if template.strip():
            sections.append(("TEMPLATE", template.strip()))
        if few_shot.strip():
            sections.append(("FEW-SHOT EXAMPLES", few_shot.strip()))
        sections.append(("CAMPAIGN CONTEXT", context_json))
        sections.append(("OUTPUT SCHEMA (JSON Schema)", schema_json))
        return sections

    def _user_message(self, context: Any) -> str:
        parts = [f"## {title}\n{body}" for title, body in self.build_user_sections(context)]
        parts.append("Produce the JSON output now.")
        return "\n\n".join(parts)

    def render(self, context: Any) -> Union[list[dict], ErrorOutput]:
        """Assemble the prompt messages, or return ErrorOutput if field-gated.

        Returns a list of ``{"role", "content"}`` message dicts (system + user)
        on success, or an :class:`ErrorOutput` listing ``missing_fields``.
        """
        missing = self.missing_fields(context)
        if missing:
            return ErrorOutput(
                error_code="missing_required_fields",
                message=(
                    f"Skill '{self.skill_id}' requires field(s): " + ", ".join(missing)
                ),
                missing_fields=missing,
            )

        language = get_field(context, "language") or "en"
        return [
            {"role": "system", "content": self._system_message(language)},
            {"role": "user", "content": self._user_message(context)},
        ]


# --- MCP registration helpers ------------------------------------------------


def register_skill(mcp: Any, skill: PromptSkill) -> None:
    """Register ``skill`` on a FastMCP server as a prompt + its resources.

    The prompt accepts a single ``context`` argument: a JSON string of the
    CampaignContext fields the harness is threading through the loop. The server
    never calls an LLM — it returns the assembled messages (or the field-gating
    ErrorOutput as JSON) for the harness to run.
    """
    from mcp.server.fastmcp.prompts.base import UserMessage

    @mcp.prompt(name=skill.skill_id, description=skill.description or f"{skill.skill_id} skill")
    def _skill_prompt(context: str = "{}"):
        try:
            ctx = json.loads(context) if isinstance(context, str) else context
        except json.JSONDecodeError:
            ctx = {}
        result = skill.render(ctx)
        if isinstance(result, ErrorOutput):
            # Surface field-gating as a single user message carrying the error JSON.
            return [UserMessage(result.model_dump_json())]
        # MCP prompts have no system role; deliver each assembled message as user text.
        return [UserMessage(m["content"]) for m in result]

    register_skill_resources(mcp, skill)


def register_skill_resources(mcp: Any, skill: PromptSkill) -> None:
    """Register each existing resource file of ``skill`` as an MCP resource."""
    for kind, path in skill.resource_items():
        if not path.exists():
            continue

        def _make_reader(p: Path):
            def _read() -> str:
                return p.read_text(encoding="utf-8")

            return _read

        uri = f"resource://{skill.skill_id}/{kind}"
        mcp.resource(uri, name=f"{skill.skill_id}:{kind}")(_make_reader(path))
