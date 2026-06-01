"""Shared schema contract for creative-ads-skill-layer (TIP-002).

These are pure data contracts plus validation helpers — Model A: no LLM calls.
Validation is performed with **Pydantic v2** (per Blueprint: "validate bằng
Pydantic"). JSON Schema is only an *export* format for harness consumption and
is produced separately by ``schemas/export.py``.

The output envelope stays generic: ``payload`` is an opaque dict so that no
skill-specific fields are ever hard-coded into the envelope.
"""

from __future__ import annotations

import warnings
from typing import Any, Iterable, Literal, Mapping, Optional, Union

from pydantic import BaseModel, Field, ValidationError


# --- Output envelopes (generic; no skill-specific fields) --------------------


class SkillOutput(BaseModel):
    """Standard success envelope returned for every skill output."""

    skill_id: str
    version: str  # semver, e.g. "0.1.0"
    campaign_id: str
    payload: dict[str, Any] = Field(default_factory=dict)


class ErrorOutput(BaseModel):
    """Standard error envelope (e.g. when required inputs are missing)."""

    error_code: str
    message: str
    missing_fields: list[str] = Field(default_factory=list)


# --- CampaignContext ---------------------------------------------------------


# CampaignContext intentionally defines a field named ``copy`` (a loop output),
# which shadows the deprecated ``BaseModel.copy()`` method and makes Pydantic
# emit a UserWarning at class-creation time. The field name is part of the
# contract (serialized key must stay ``copy``), so we scope-suppress ONLY that
# specific warning here — a fresh import stays clean while the field is unchanged.
with warnings.catch_warnings():
    warnings.filterwarnings(
        "ignore",
        message=r'Field name "copy" .*shadows an attribute in parent "BaseModel"',
        category=UserWarning,
    )

    class CampaignContext(BaseModel):
        """The campaign state the harness owns and threads through the loop.

        Inputs are supplied by the harness; accumulated outputs are appended as
        the loop runs and are therefore all optional. The server is stateless —
        this model only describes/validates the shape, it never stores state.
        """

        # Required inputs (the minimal brief)
        brand_brief: str
        product_info: str
        goal: str

        # Optional / defaulted inputs (per-skill field-gating decides if needed)
        target_audience: str = ""
        constraints: str = ""
        competitor_links: list = Field(default_factory=list)
        prior_creative: list = Field(default_factory=list)
        language: Literal["en", "vi"] = "en"

        # Accumulated outputs (filled across the loop) — all optional
        research: Optional[Any] = None
        audience_profile: Optional[Any] = None
        strategy: Optional[Any] = None
        angles: Optional[Any] = None
        copy: Optional[Any] = None
        test_plan: Optional[Any] = None
        performance: Optional[Any] = None
        iterations: list = Field(default_factory=list)


# --- Field-presence helpers (single source of truth for field-gating) --------


def get_field(context: Any, name: str) -> Any:
    """Read a field from either a Pydantic model or a mapping."""
    if isinstance(context, Mapping):
        return context.get(name)
    return getattr(context, name, None)


def is_present(value: Any) -> bool:
    """A required field counts as present only if it is non-empty."""
    if value is None:
        return False
    if isinstance(value, str) and not value.strip():
        return False
    if isinstance(value, (list, tuple, dict, set)) and len(value) == 0:
        return False
    return True


def missing_fields(context: Any, required_fields: Iterable[str]) -> list[str]:
    """Single source of truth for field-gating (REQ-013).

    Returns the names in ``required_fields`` that are absent or empty in
    ``context`` (a ``CampaignContext`` model or a plain mapping). Both
    ``skills._base.PromptSkill.render`` and the test suite call this function.
    """
    return [name for name in required_fields if not is_present(get_field(context, name))]


# --- Validation helpers ------------------------------------------------------


def _missing_required_fields(exc: ValidationError) -> list[str]:
    """Extract top-level field names flagged as ``missing`` by Pydantic."""
    missing: list[str] = []
    for err in exc.errors():
        if err.get("type") == "missing":
            loc = err.get("loc") or ()
            if loc:
                missing.append(str(loc[0]))
    return missing


def validate_context(data: dict) -> Union[CampaignContext, ErrorOutput]:
    """Build a ``CampaignContext`` from a dict.

    Returns the validated context on success, or an ``ErrorOutput`` listing any
    missing required input fields (and a generic error for other validation
    failures such as wrong types).
    """
    try:
        return CampaignContext(**data)
    except ValidationError as exc:
        missing = _missing_required_fields(exc)
        if missing:
            return ErrorOutput(
                error_code="missing_required_fields",
                message=(
                    "CampaignContext is missing required input field(s): "
                    + ", ".join(missing)
                ),
                missing_fields=missing,
            )
        return ErrorOutput(
            error_code="invalid_context",
            message=str(exc),
            missing_fields=[],
        )


def validate_output(
    payload: dict,
    schema: type[BaseModel],
    *,
    skill_id: str = "",
    version: str = "",
    campaign_id: str = "",
) -> Union[SkillOutput, ErrorOutput]:
    """Validate a skill ``payload`` dict against its Pydantic ``schema`` model.

    On success, returns a ``SkillOutput`` envelope wrapping the model-normalized
    payload. On a missing/invalid field, returns an ``ErrorOutput`` listing the
    offending fields. ``schema`` describes only the payload shape — the envelope
    itself stays generic.
    """
    try:
        validated = schema(**payload)
    except ValidationError as exc:
        return ErrorOutput(
            error_code="schema_validation_error",
            message=str(exc),
            missing_fields=_missing_required_fields(exc),
        )
    return SkillOutput(
        skill_id=skill_id,
        version=version,
        campaign_id=campaign_id,
        payload=validated.model_dump(),
    )
