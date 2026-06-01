"""Sample campaign walkthrough (TIP-009).

Threads ONE real brief (the D2C pilot-backup brand "Aolu") through the full
creative loop and saves the resulting CampaignContext as JSON at every step:

    brief -> research -> strategy_angle -> copy -> ab_test -> performance -> iteration

This script is BOTH the generator of the snapshot artifacts AND an integration
check: at each step it (1) validates the step's output against the real Pydantic
model, and (2) confirms the skill's field-gating PASSES on the accumulated
context (CARRY-IN 6 — if a step would gate, the walkthrough is wrong). The
skill outputs are taken from the canonical few-shot goldens so the artifacts
stay in sync with resources/.

Run from the repo root:  python examples/sample_campaign/run_walkthrough.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from schemas.common import CampaignContext
from skills._base import PromptSkill
from skills.ab_test import ABTestOutput, ABTestSkill
from skills.copy import CopyOutput, CopySkill
from skills.performance import (
    PerformanceInterpretOutput,
    PerformanceInterpretSkill,
    PerformanceMetrics,
    compute_performance,
)
from skills.research import ResearchOutput, ResearchSkill
from skills.strategy_angle import StrategyAngleOutput, StrategyAngleSkill

_ROOT = Path(__file__).resolve().parents[2]
_FEWSHOT = _ROOT / "resources" / "few_shot"
_CSV = _ROOT / "examples" / "sample_meta_ads.csv"
_OUT = Path(__file__).resolve().parent

# --- the sample brief (D2C pilot-backup brand) -------------------------------
BRIEF = {
    "brand_brief": (
        "Aolu — reusable insulated water bottles for urban commuters who care "
        "about sustainability. Mission: make the sustainable choice the obvious "
        "one by proving, not just claiming, eco credentials."
    ),
    "product_info": (
        "18oz double-wall stainless steel bottle; 24h cold / 12h hot; leak-proof "
        "cap; body made from certified recycled steel. Priced ~$35, below the "
        "premium incumbent."
    ),
    "goal": "Drive first purchases from eco-conscious commuters aged 25-40.",
    "target_audience": (
        "Urban commuters, 25-40, environmentally conscious, mid-to-high income, "
        "skeptical of vague 'green' claims."
    ),
    "constraints": (
        "Modest launch budget; Meta + email are primary channels; every "
        "sustainability claim must be substantiated."
    ),
    "competitor_links": ["https://hydropure.example", "https://ecoflask.example"],
    "language": "en",
}


def _extract_golden(name: str) -> dict:
    text = (_FEWSHOT / name).read_text(encoding="utf-8")
    return json.loads(re.search(r"```json\n(.*?)```", text, re.S).group(1))


def _assert_not_gated(skill: PromptSkill, ctx: dict) -> None:
    """CARRY-IN 6: the skill must NOT field-gate on this context."""
    result = skill.render(ctx)
    if not isinstance(result, list):
        raise AssertionError(
            f"{skill.skill_id} gated unexpectedly: {getattr(result, 'missing_fields', result)}"
        )


def _save(step: str, ctx: dict) -> None:
    CampaignContext(**ctx)  # full-context validity check at every step
    (_OUT / step).write_text(json.dumps(ctx, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"  saved {step}")


def main() -> None:
    ctx: dict = dict(BRIEF)
    print("step 0: brief")
    _save("00_brief.json", ctx)

    print("step 1: research")
    _assert_not_gated(ResearchSkill(), ctx)
    research = _extract_golden("research_01.md")
    ResearchOutput(**research)
    ctx["research"] = research
    _save("01_research.json", ctx)

    print("step 2: strategy_angle")
    _assert_not_gated(StrategyAngleSkill(), ctx)  # needs research + goal + target_audience
    sa = _extract_golden("strategy_angle_01.md")
    StrategyAngleOutput(**sa)
    ctx["strategy"] = sa["strategy"]
    ctx["angles"] = sa["angles"]
    _save("02_strategy_angles.json", ctx)

    print("step 3: copy")
    _assert_not_gated(CopySkill(), ctx)  # needs angles + goal + target_audience
    copy = _extract_golden("copy_01.md")
    CopyOutput(**copy)
    ctx["copy"] = copy
    _save("03_copy.json", ctx)

    print("step 4: ab_test")
    _assert_not_gated(ABTestSkill(), ctx)  # needs copy + goal + target_audience
    ab = _extract_golden("ab_test_01.md")
    ABTestOutput(**ab)
    ctx["test_plan"] = ab
    _save("04_ab_test.json", ctx)

    print("step 5: performance (analyze_performance tool on the sample CSV)")
    perf = compute_performance(csv_path=str(_CSV))
    if "error_code" in perf:
        raise AssertionError(f"performance tool errored: {perf}")
    PerformanceMetrics(**perf)
    ctx["performance"] = perf
    _save("05_performance.json", ctx)
    rec_count = len(perf["top_performers"])
    print(f"    metrics computed: {perf['rows_normalized']} rows, "
          f"{len(perf['low_volume_flagged'])} low-volume, {rec_count} top performers")

    print("step 6: performance_interpret")
    _assert_not_gated(PerformanceInterpretSkill(), ctx)  # needs performance
    interp = _extract_golden("performance_interpret_01.md")
    out = PerformanceInterpretOutput(**interp)
    assert len(out.iteration_recommendations) >= 1
    ctx["iterations"] = [interp]
    _save("06_iteration.json", ctx)

    CampaignContext(**ctx)  # final full context valid
    print("\nWALKTHROUGH OK — loop completed end-to-end; all snapshots saved & valid.")


if __name__ == "__main__":
    main()
