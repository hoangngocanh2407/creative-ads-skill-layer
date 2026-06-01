"""Performance tool + interpret tests (TIP-012a evidence for REQ-011).

Promotes the TIP-008 checks into the suite: metric compute, volume guardrail
flag+exclude, generic mapper, empty/malformed handling, configurable threshold,
and the interpret >=1 recommendation. Structure only — no LLM quality.
"""

from __future__ import annotations

from skills.performance import (
    PerformanceInterpretOutput,
    PerformanceMetrics,
    compute_performance,
)
from tests.support import ROOT, extract_golden

CSV = str(ROOT / "examples" / "sample_meta_ads.csv")


def test_metrics_computed_on_sample():
    pm = PerformanceMetrics(**compute_performance(csv_path=CSV))
    r0 = pm.metrics_by_row[0]
    assert r0.ctr is not None and r0.cpc is not None
    assert r0.cpm is not None and r0.cpa is not None


def test_volume_guardrail_flags_and_excludes():
    pm = PerformanceMetrics(**compute_performance(csv_path=CSV))
    flagged = set(pm.low_volume_flagged)
    assert flagged == {"Low spend test", "Few clicks test"}
    ranked = {x.id for x in pm.top_performers} | {x.id for x in pm.bottom_performers}
    assert flagged.isdisjoint(ranked)  # excluded from conclusions
    assert flagged <= {r.id for r in pm.metrics_by_row}  # still reported


def test_generic_mapper_normalizes_non_meta_csv():
    csv = "name,impr,clk,cost,conv\nAdX,20000,500,250,40\nAdY,18000,300,300,15"
    pm = PerformanceMetrics(
        **compute_performance(
            csv_content=csv,
            column_map={"id": "name", "impressions": "impr", "clicks": "clk", "spend": "cost", "conversions": "conv"},
        )
    )
    assert pm.rows_normalized == 2 and pm.metrics_by_row[0].id == "AdX"


def test_missing_columns_without_map_returns_error():
    res = compute_performance(csv_content="name,impr,clk\nAdX,1,1")
    assert res["error_code"] == "missing_columns"
    assert "impressions" in res["missing_fields"]


def test_empty_and_malformed_return_error():
    assert compute_performance(csv_content="").get("error_code") == "no_input"
    assert compute_performance(csv_content="c1,c2\n").get("error_code") == "empty_csv"
    assert compute_performance(csv_path="does_not_exist.csv").get("error_code") == "file_not_found"


def test_threshold_is_configurable():
    base = PerformanceMetrics(**compute_performance(csv_path=CSV))
    hi = PerformanceMetrics(**compute_performance(csv_path=CSV, min_impressions=40000, min_clicks=0))
    assert len(hi.low_volume_flagged) > len(base.low_volume_flagged)


def test_interpret_yields_at_least_one_recommendation():
    out = PerformanceInterpretOutput(**extract_golden("performance_interpret_01.md"))
    assert len(out.iteration_recommendations) >= 1
