"""Golden / sample-campaign tests (TIP-010).

Wires the sample-campaign walkthrough as the structural half of REQ-001
regression (CARRY-IN 7), and exercises the shared cross-context validator
(CARRY-IN 6) on the resulting snapshots. Structure only — no LLM quality.
"""

from __future__ import annotations

import json
import runpy

from schemas.common import CampaignContext
from tests.support import ROOT, validate_against_context

SAMPLE = ROOT / "examples" / "sample_campaign"
STEPS = [
    "00_brief",
    "01_research",
    "02_strategy_angles",
    "03_copy",
    "04_ab_test",
    "05_performance",
    "06_iteration",
]


def _load(step: str) -> dict:
    return json.loads((SAMPLE / f"{step}.json").read_text(encoding="utf-8"))


def test_walkthrough_runs_clean():
    """The walkthrough completes end-to-end (it self-asserts each step)."""
    runpy.run_path(str(SAMPLE / "run_walkthrough.py"), run_name="__main__")


def test_all_snapshots_exist_and_validate():
    for step in STEPS:
        assert (SAMPLE / f"{step}.json").exists(), f"missing snapshot {step}"
        CampaignContext(**_load(step))


def test_final_snapshot_threads_full_loop():
    final = _load("06_iteration")
    for key in ["research", "strategy", "angles", "copy", "test_plan", "performance", "iterations"]:
        assert final.get(key), f"final snapshot missing {key}"


def test_copy_variants_reference_valid_angle_ids():
    """CARRY-IN 6 consumer #1: copy variant -> angle_id."""
    ctx = _load("03_copy")
    for fmt in ("meta_ads", "emails", "landing_heroes"):
        for variant in ctx["copy"][fmt]:
            assert validate_against_context(variant["angle_id"], ctx, "angles.angle_id")


def test_performance_attribution_references_valid_dimensions():
    """CARRY-IN 6 consumer #2: performance attribution -> angle_id / hook / audience."""
    ctx = _load("06_iteration")
    for attr in ctx["iterations"][0]["attributions"]:
        if attr.get("angle_id"):
            assert validate_against_context(attr["angle_id"], ctx, "angles.angle_id")
        if attr.get("hook"):
            assert validate_against_context(
                attr["hook"], ctx, "performance.metrics_by_row.dimensions.hook"
            )
        if attr.get("audience"):
            assert validate_against_context(
                attr["audience"], ctx, "performance.metrics_by_row.dimensions.audience"
            )
