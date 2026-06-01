"""Shared test support (TIP-010).

Includes the ONE cross-context id validator (CARRY-IN 6) reused by multiple
consumers — copy variant -> angle_id and performance attribution ->
angle_id/hook/audience. No per-consumer validators are written.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[1]
FEWSHOT = ROOT / "resources" / "few_shot"


def extract_golden(name: str) -> dict:
    """Pull the ```json block out of a few-shot markdown file."""
    text = (FEWSHOT / name).read_text(encoding="utf-8")
    return json.loads(re.search(r"```json\n(.*?)```", text, re.S).group(1))


def _collect(node: Any, parts: list[str]) -> list[Any]:
    """Walk a dotted path, iterating any list encountered."""
    if isinstance(node, list):
        out: list[Any] = []
        for item in node:
            out.extend(_collect(item, parts))
        return out
    if not parts:
        return [node]
    key, rest = parts[0], parts[1:]
    if isinstance(node, Mapping) and key in node:
        return _collect(node[key], rest)
    if hasattr(node, key):
        return _collect(getattr(node, key), rest)
    return []


def collect_valid_ids(context: Any, field_path: str) -> list[str]:
    """Collect the values at ``field_path`` (lists auto-traversed)."""
    return [str(v) for v in _collect(context, field_path.split(".")) if v is not None]


def validate_against_context(item_id: str, context: Any, field_path: str) -> bool:
    """True if ``item_id`` is among the valid ids found at ``field_path``.

    One helper, many consumers:
      - copy variant:           validate_against_context(v["angle_id"], ctx, "angles.angle_id")
      - performance attribution: validate_against_context(a["angle_id"], ctx, "angles.angle_id")
                                 validate_against_context(a["hook"], ctx, "performance.metrics_by_row.dimensions.hook")
    """
    return item_id in collect_valid_ids(context, field_path)
