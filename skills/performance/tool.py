"""Performance TOOL (TIP-008, component a) — the ONE place the server runs code.

``analyze_performance`` ingests a Meta Ads CSV (auto-detected) or a generic CSV
(via ``column_map``), normalizes it with pandas, computes per-row metrics, and
ranks top/bottom performers under a configurable volume guardrail. It returns
STRUCTURED metrics JSON (never prose) and NEVER calls an LLM — reasoning happens
in the ``performance_interpret`` prompt, run by the harness.

Deep support: Meta Ads export + generic mapper ONLY. Google/TikTok are STRETCH.
Empty/malformed input returns the shared ErrorOutput schema (no crash).
"""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd
from pydantic import BaseModel, Field

from schemas.common import ErrorOutput

# --- configurable volume guardrail defaults (documented) ---------------------
DEFAULT_MIN_IMPRESSIONS = 1000
DEFAULT_MIN_CLICKS = 20
DEFAULT_TOP_N = 3

# Meta Ads export column aliases (case-insensitive) -> normalized field.
META_ALIASES: dict[str, list[str]] = {
    "id": ["ad name", "ad", "ad set name", "campaign name", "name"],
    "impressions": ["impressions", "impr."],
    "clicks": ["link clicks", "clicks (all)", "clicks", "unique link clicks"],
    "spend": ["amount spent (usd)", "amount spent", "spend", "cost"],
    "conversions": ["results", "purchases", "website purchases", "conversions", "leads"],
    "revenue": [
        "purchases conversion value",
        "website purchases conversion value",
        "conversion value",
        "revenue",
        "purchase value",
    ],
    "angle_id": ["angle_id", "angle"],
    "hook": ["hook"],
    "audience": ["audience"],
}
REQUIRED_FIELDS = ("impressions", "clicks", "spend")
DIMENSIONS = ("angle_id", "hook", "audience")
_HIGHER_BETTER = {"ctr", "conversion_rate", "roas"}


# --- output models -----------------------------------------------------------


class RowMetrics(BaseModel):
    id: str
    dimensions: Dict[str, Optional[str]] = Field(default_factory=dict)
    impressions: float
    clicks: float
    spend: float
    conversions: Optional[float] = None
    revenue: Optional[float] = None
    ctr: Optional[float] = None
    cpc: Optional[float] = None
    cpm: Optional[float] = None
    conversion_rate: Optional[float] = None
    cpa: Optional[float] = None
    roas: Optional[float] = None
    low_volume: bool = False


class Ranked(BaseModel):
    id: str
    metric: str
    value: Optional[float] = None


class PerformanceMetrics(BaseModel):
    rows_normalized: int  # COUNT of normalized rows (detail in metrics_by_row)
    rank_metric: str
    thresholds: Dict[str, int]
    metrics_by_row: list[RowMetrics]
    top_performers: list[Ranked]
    bottom_performers: list[Ranked]
    low_volume_flagged: list[str]


# --- helpers -----------------------------------------------------------------


def _err(code: str, msg: str, missing: Optional[list[str]] = None) -> dict:
    return ErrorOutput(error_code=code, message=msg, missing_fields=missing or []).model_dump()


def _div(num: Optional[float], den: Optional[float], ndigits: int) -> Optional[float]:
    if num is None or den is None or den == 0:
        return None
    return round(num / den, ndigits)


def _resolve_columns(columns: list[str], column_map: Optional[dict]) -> dict[str, str]:
    """Map normalized field -> actual CSV column (explicit map wins, else Meta aliases)."""
    lower = {str(c).lower().strip(): c for c in columns}
    column_map = column_map or {}
    resolved: dict[str, str] = {}
    fields = ["id", "impressions", "clicks", "spend", "conversions", "revenue", *DIMENSIONS]
    for field in fields:
        mapped = column_map.get(field)
        if mapped and mapped in columns:
            resolved[field] = mapped
            continue
        for alias in META_ALIASES.get(field, [field]):
            if alias in lower:
                resolved[field] = lower[alias]
                break
    return resolved


def _auto_rank_metric(has_revenue: bool, has_conversions: bool) -> str:
    if has_revenue:
        return "roas"
    if has_conversions:
        return "cpa"
    return "ctr"


def _cell(series: Optional[pd.Series], i: int) -> Optional[float]:
    if series is None:
        return None
    val = series.iloc[i]
    return float(val) if pd.notna(val) else None


def compute_performance(
    csv_path: str = "",
    csv_content: str = "",
    column_map: Optional[Dict[str, str]] = None,
    min_impressions: int = DEFAULT_MIN_IMPRESSIONS,
    min_clicks: int = DEFAULT_MIN_CLICKS,
    rank_metric: str = "",
    top_n: int = DEFAULT_TOP_N,
) -> dict:
    """Normalize a CSV and compute metrics. Returns PerformanceMetrics or ErrorOutput (as dict)."""
    # 1. load
    try:
        if csv_content and csv_content.strip():
            df = pd.read_csv(io.StringIO(csv_content))
        elif csv_path:
            df = pd.read_csv(csv_path)
        else:
            return _err("no_input", "Provide csv_path or csv_content.")
    except FileNotFoundError:
        return _err("file_not_found", f"CSV not found: {csv_path}")
    except pd.errors.EmptyDataError:
        return _err("empty_csv", "CSV has no parseable content.")
    except Exception as exc:  # malformed
        return _err("malformed_csv", f"Could not parse CSV: {exc}")

    if df is None or df.shape[0] == 0:
        return _err("empty_csv", "CSV has no data rows.")

    # 2. resolve columns
    cols = _resolve_columns(list(df.columns), column_map)
    missing = [f for f in REQUIRED_FIELDS if f not in cols]
    if missing:
        return _err(
            "missing_columns",
            "Could not resolve required columns (impressions/clicks/spend); "
            "supply a column_map for non-Meta CSVs.",
            missing=missing,
        )

    # 3. coerce numeric series
    num = lambda c: pd.to_numeric(df[cols[c]], errors="coerce") if c in cols else None
    impr, clk, spend = num("impressions"), num("clicks"), num("spend")
    conv, rev = num("conversions"), num("revenue")
    has_conv, has_rev = "conversions" in cols, "revenue" in cols

    # 4. per-row metrics
    rows: list[RowMetrics] = []
    for i in range(len(df)):
        imp_i = _cell(impr, i) or 0.0
        clk_i = _cell(clk, i) or 0.0
        sp_i = _cell(spend, i) or 0.0
        cv_i = _cell(conv, i) if has_conv else None
        rv_i = _cell(rev, i) if has_rev else None
        rid = str(df[cols["id"]].iloc[i]) if "id" in cols else f"row_{i + 1}"
        dims = {
            d: (str(df[cols[d]].iloc[i]) if d in cols and pd.notna(df[cols[d]].iloc[i]) else None)
            for d in DIMENSIONS
        }
        rows.append(
            RowMetrics(
                id=rid,
                dimensions=dims,
                impressions=imp_i,
                clicks=clk_i,
                spend=sp_i,
                conversions=cv_i,
                revenue=rv_i,
                ctr=_div(clk_i, imp_i, 4),
                cpc=_div(sp_i, clk_i, 2),
                cpm=_div(sp_i * 1000, imp_i, 2),
                conversion_rate=_div(cv_i, clk_i, 4) if cv_i is not None else None,
                cpa=_div(sp_i, cv_i, 2) if cv_i is not None else None,
                roas=_div(rv_i, sp_i, 2) if rv_i is not None else None,
                # VOLUME GUARDRAIL: flag (do not drop)
                low_volume=(imp_i < min_impressions) or (clk_i < min_clicks),
            )
        )

    # 5. rank — exclude low_volume from conclusions
    metric = rank_metric or _auto_rank_metric(has_rev, has_conv)
    higher_better = metric in _HIGHER_BETTER
    eligible = [r for r in rows if not r.low_volume and getattr(r, metric, None) is not None]
    eligible.sort(key=lambda r: getattr(r, metric), reverse=higher_better)
    top = eligible[:top_n]
    bottom = list(reversed(eligible))[:top_n]

    result = PerformanceMetrics(
        rows_normalized=len(rows),
        rank_metric=metric,
        thresholds={"min_impressions": min_impressions, "min_clicks": min_clicks},
        metrics_by_row=rows,
        top_performers=[Ranked(id=r.id, metric=metric, value=getattr(r, metric)) for r in top],
        bottom_performers=[Ranked(id=r.id, metric=metric, value=getattr(r, metric)) for r in bottom],
        low_volume_flagged=[r.id for r in rows if r.low_volume],
    )
    return result.model_dump()


# --- MCP tool registration (component a) -------------------------------------


def register_performance_tool(mcp: Any) -> None:
    """Register ``analyze_performance`` as an MCP tool returning structured JSON."""

    @mcp.tool(
        name="analyze_performance",
        description=(
            "Compute ad performance metrics (CTR, CPC, CPM, conversion rate, CPA, "
            "ROAS if revenue present) from a Meta Ads CSV or a generic CSV with a "
            f"column_map. Rows below the volume guardrail (default "
            f"{DEFAULT_MIN_IMPRESSIONS} impressions / {DEFAULT_MIN_CLICKS} clicks) "
            "are flagged low_volume and excluded from top/bottom performers. "
            "Returns structured JSON; never calls an LLM."
        ),
    )
    def analyze_performance(
        csv_path: str = "",
        csv_content: str = "",
        column_map: Optional[Dict[str, str]] = None,
        min_impressions: int = DEFAULT_MIN_IMPRESSIONS,
        min_clicks: int = DEFAULT_MIN_CLICKS,
        rank_metric: str = "",
        top_n: int = DEFAULT_TOP_N,
    ) -> dict:
        return compute_performance(
            csv_path=csv_path,
            csv_content=csv_content,
            column_map=column_map,
            min_impressions=min_impressions,
            min_clicks=min_clicks,
            rank_metric=rank_metric,
            top_n=top_n,
        )
