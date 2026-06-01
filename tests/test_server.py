"""Server registration tests (TIP-010).

Asserts PRESENCE of the MUST prompts + the performance tool on the real server
(``server.app.mcp``). Presence, not exclusivity — ``ping`` may coexist
(CARRY-IN 5).
"""

from __future__ import annotations

import asyncio

from server.app import mcp

MUST_PROMPTS = {"research", "strategy_angle", "copy", "ab_test", "performance_interpret"}
MUST_TOOLS = {"analyze_performance"}


def test_must_prompts_present():
    prompts = {p.name for p in asyncio.run(mcp.list_prompts())}
    assert MUST_PROMPTS <= prompts, MUST_PROMPTS - prompts


def test_performance_tool_present():
    tools = {t.name for t in asyncio.run(mcp.list_tools())}
    assert MUST_TOOLS <= tools, MUST_TOOLS - tools


def test_skill_resources_present():
    resources = {str(r.uri) for r in asyncio.run(mcp.list_resources())}
    # rubric (strategy_angle) + a template + few-shot should be registered
    assert any("strategy_angle/rubric" in u for u in resources)
    assert any("research/template" in u for u in resources)


def test_ping_may_coexist():
    prompts = {p.name for p in asyncio.run(mcp.list_prompts())}
    # presence-not-exclusivity: ping is allowed alongside the MUST skills
    assert MUST_PROMPTS <= prompts
