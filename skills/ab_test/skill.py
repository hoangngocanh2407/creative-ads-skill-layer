"""A/B Test Design skill (TIP-007) — a structured, decision-ready test object.

Model A: ``render()`` only assembles the prompt; the harness LLM runs it. The
output isolates EXACTLY ONE ``variable_under_test`` (no multivariate in the MUST
tier). Validators encode the acceptance criteria: the hypothesis follows the
required template, ``decision_rule`` is quantitative, and ``guardrail`` specifies
a minimum volume/duration. The server validates but never transforms output.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field, model_validator

from skills._base import PromptSkill

# repo root: skills/ab_test/skill.py -> parents[2]
_ROOT = Path(__file__).resolve().parents[2]
_RES = _ROOT / "resources"


# --- payload models ----------------------------------------------------------


class TestVariant(BaseModel):
    """The control or a challenger; differs only in the variable under test."""

    variant_id: str = Field(min_length=1)
    description: str = Field(min_length=1)


class ABTestOutput(BaseModel):
    """A single decision-ready A/B test (one variable isolated)."""

    hypothesis: str = Field(min_length=1)
    variable_under_test: str = Field(min_length=1)  # exactly ONE
    control: TestVariant
    variants: list[TestVariant] = Field(min_length=1)
    primary_metric: str = Field(min_length=1)
    secondary_metrics: list[str] = Field(default_factory=list)
    guardrail: str = Field(min_length=1)
    decision_rule: str = Field(min_length=1)
    launch_checklist: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _enforce_acceptance_criteria(self) -> "ABTestOutput":
        h = self.hypothesis.lower()
        if "we believe" not in h or "measured by" not in h:
            raise ValueError(
                "hypothesis must follow the template: "
                "'We believe [X] for [audience] will [outcome], measured by [metric].'"
            )
        if not any(c.isdigit() for c in self.decision_rule):
            raise ValueError(
                "decision_rule must be quantitative (include a numeric threshold)"
            )
        if not any(c.isdigit() for c in self.guardrail):
            raise ValueError(
                "guardrail must specify a minimum volume or duration (numeric)"
            )
        return self


# --- the skill ---------------------------------------------------------------


class ABTestSkill(PromptSkill):
    """Design one decision-ready A/B test from the campaign copy + goal."""

    skill_id = "ab_test"
    version = "0.1.0"
    description = (
        "Design a single, decision-ready A/B test that isolates exactly one "
        "variable, with a templated hypothesis, a quantitative decision rule, "
        "and a volume/duration guardrail."
    )
    required_fields = ("copy", "goal", "target_audience")
    output_schema = ABTestOutput
    template_path = _RES / "templates" / "ab_test.md"
    few_shot_paths = (_RES / "few_shot" / "ab_test_01.md",)

    def _ab_instructions(self) -> str:
        return (
            "Design ONE decision-ready A/B test:\n"
            "- Isolate EXACTLY ONE variable_under_test; the control and every "
            "variant differ ONLY in that variable (no multivariate).\n"
            "- hypothesis MUST follow: \"We believe [X] for [audience] will "
            "[outcome], measured by [metric].\"\n"
            "- decision_rule MUST be quantitative: a numeric threshold, e.g. "
            "ship the variant if the primary_metric beats control by >= X% once "
            "guardrail volume is reached.\n"
            "- guardrail MUST specify a minimum volume (impressions/clicks) or "
            "duration (days).\n"
            "- Ground the test in the provided copy variants and, when present, "
            "the target_audience."
        )

    def build_user_sections(self, context) -> list[tuple[str, str]]:
        sections = super().build_user_sections(context)
        extra = [("A/B TEST INSTRUCTIONS", self._ab_instructions())]
        insert_at = 1 if sections and sections[0][0] in ("RUBRIC", "TEMPLATE") else 0
        sections[insert_at:insert_at] = extra
        return sections
