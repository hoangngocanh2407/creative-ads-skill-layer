# Install & Run (target: < 15 minutes on a clean machine)

## 1. Clone

```bash
git clone <repo-url>
cd creative-ads-skill-layer
```

## 2. Install (editable)

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -e ".[dev]"
```

`-e ".[dev]"` installs the package plus `pytest`. Runtime deps: `mcp`,
`pydantic>=2`, `pandas`.

## 3. Configure an MCP client (Claude Code / Desktop)

The installed console entry point is **`creative-ads-server`** (stdio):

```json
{
  "mcpServers": {
    "creative-ads": {
      "command": "creative-ads-server"
    }
  }
}
```

On connect, the client lists the `ping` prompt, the five MUST skill prompts
(`research`, `strategy_angle`, `copy`, `ab_test`, `performance_interpret`), and
the `analyze_performance` tool.

## 4. Run the example (full loop)

```bash
python examples/sample_campaign/run_walkthrough.py
```

This threads one brief through the entire loop and writes a validated
`CampaignContext` snapshot per step into `examples/sample_campaign/`.

## 5. Run the tests

```bash
pytest -q
```

## 6. (Optional) Regenerate JSON Schemas

The `schemas/json/` files are produced by **two** exporters — run **both**:

```bash
python -m schemas.export          # envelope + CampaignContext (common models)
python -m skills.export_schemas    # per-skill payload models (ResearchOutput, ...)
```

> Convenience one-liner:
> `python -m schemas.export && python -m skills.export_schemas`

No other manual steps are required.
