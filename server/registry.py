"""Skill registration wiring (uses the TIP-003 helpers).

``register_all`` registers every MUST skill as an MCP prompt and the
``analyze_performance`` MCP tool, plus each skill's resources. The server still
NEVER calls an LLM — prompt skills only return assembled prompts; the tool is
the single place that computes.
"""

from __future__ import annotations

from typing import Any

from skills._base import register_skill
from skills.ab_test import ABTestSkill
from skills.copy import CopySkill
from skills.performance import PerformanceInterpretSkill, register_performance_tool
from skills.research import ResearchSkill
from skills.strategy_angle import StrategyAngleSkill

# The 5 MUST prompt skills, in recommended loop order.
MUST_SKILLS = [
    ResearchSkill,
    StrategyAngleSkill,
    CopySkill,
    ABTestSkill,
    PerformanceInterpretSkill,
]


def register_all(mcp: Any) -> None:
    """Register all MUST skills (prompts + resources) and the performance tool."""
    for skill_cls in MUST_SKILLS:
        register_skill(mcp, skill_cls())
    register_performance_tool(mcp)
