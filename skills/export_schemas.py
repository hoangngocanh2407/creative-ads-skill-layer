"""Skill-side JSON Schema exporter (TIP-010, CARRY-IN 1).

Writes ``schemas/json/<ModelName>.json`` for each MUST skill's payload model.
This lives on the SKILLS side (skills -> schemas is allowed) so that the
``schemas`` package never imports ``skills`` — preserving the layering decided
in TIP-004. Run with::

    python -m skills.export_schemas
"""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel

from skills.ab_test import ABTestOutput
from skills.copy import CopyOutput
from skills.performance import PerformanceInterpretOutput, PerformanceMetrics
from skills.research import ResearchOutput
from skills.strategy_angle import StrategyAngleOutput

_ROOT = Path(__file__).resolve().parents[1]
JSON_DIR = _ROOT / "schemas" / "json"

# MUST skill payload models (+ the performance tool output model).
SKILL_OUTPUT_MODELS: dict[str, type[BaseModel]] = {
    "ResearchOutput": ResearchOutput,
    "StrategyAngleOutput": StrategyAngleOutput,
    "CopyOutput": CopyOutput,
    "ABTestOutput": ABTestOutput,
    "PerformanceMetrics": PerformanceMetrics,
    "PerformanceInterpretOutput": PerformanceInterpretOutput,
}


def export_skill_schemas(out_dir: Path = JSON_DIR) -> list[Path]:
    """Write one JSON Schema file per skill payload model. Returns paths."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for name, model in SKILL_OUTPUT_MODELS.items():
        path = out_dir / f"{name}.json"
        path.write_text(
            json.dumps(model.model_json_schema(), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        written.append(path)
    return written


def main() -> None:
    for path in export_skill_schemas():
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
