"""Export the Pydantic schema models to JSON Schema files in ``schemas/json/``.

Run as a module to (re)generate the schema files::

    python -m schemas.export

The JSON Schema files are the contract format the harness consumes; the
authoritative definitions live in ``schemas/common.py`` (Pydantic v2).
"""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel

from schemas.common import CampaignContext, ErrorOutput, SkillOutput

# Each Pydantic model exported to schemas/json/<ModelName>.json
MODELS: list[type[BaseModel]] = [SkillOutput, ErrorOutput, CampaignContext]

JSON_DIR = Path(__file__).resolve().parent / "json"


def export_json_schemas(out_dir: Path = JSON_DIR) -> list[Path]:
    """Write one JSON Schema file per model. Returns the paths written."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for model in MODELS:
        schema = model.model_json_schema()
        path = out_dir / f"{model.__name__}.json"
        path.write_text(
            json.dumps(schema, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        written.append(path)
    return written


def main() -> None:
    for path in export_json_schemas():
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
