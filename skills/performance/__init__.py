"""Performance skill package (TIP-008): a pandas TOOL + an interpret PROMPT.

Two registration paths:
- ``register_performance_tool(mcp)`` registers the ``analyze_performance`` MCP tool.
- ``PerformanceInterpretSkill`` is registered like any prompt skill via
  ``skills._base.register_skill``.
"""

from skills.performance.interpret import (
    Attribution,
    IterationRecommendation,
    PerformanceInterpretOutput,
    PerformanceInterpretSkill,
)
from skills.performance.tool import (
    DEFAULT_MIN_CLICKS,
    DEFAULT_MIN_IMPRESSIONS,
    PerformanceMetrics,
    Ranked,
    RowMetrics,
    compute_performance,
    register_performance_tool,
)

__all__ = [
    # tool
    "compute_performance",
    "register_performance_tool",
    "PerformanceMetrics",
    "RowMetrics",
    "Ranked",
    "DEFAULT_MIN_IMPRESSIONS",
    "DEFAULT_MIN_CLICKS",
    # interpret
    "PerformanceInterpretSkill",
    "PerformanceInterpretOutput",
    "Attribution",
    "IterationRecommendation",
]
