# creative-ads-skill-layer

An MCP server that packages a full **creative campaign loop** —
research → strategy/angles → copy → A/B test → performance → iteration — as
plug-and-play **skills** any agent harness can call with a clear contract.

## What & why

Most "ad copy" tooling produces disconnected one-off prompts. This layer turns
that into a controllable loop with **contracts + a scoring rubric + iteration**:
every skill has a typed I/O schema, angles are ranked on a fixed 6-dimension
weighted rubric, and real performance data feeds iteration recommendations. The
differentiator is the loop and the scoring, not any single prompt.

## Architecture — Model A (Prompt-Recipe server)

The server is **stateless** and **never calls an LLM**. Each skill is an MCP
*prompt* that returns a rendered prompt plus its output JSON Schema, rubric, and
few-shot for the *harness* to run with its own model — so it is plug-and-play
with any harness, which brings its own model and holds the `CampaignContext`.
The single exception is `analyze_performance`, an MCP *tool* that computes
metrics with pandas (no LLM); the harness then runs the `performance_interpret`
prompt to reason over them.

## Quickstart

```bash
git clone <repo-url>
cd creative-ads-skill-layer
pip install -e ".[dev]"
python examples/sample_campaign/run_walkthrough.py   # run the full loop
pytest -q                                            # verify
```

Configure in an MCP client (Claude Code / Desktop) using the locked entry point:

```json
{
  "mcpServers": {
    "creative-ads": { "command": "creative-ads-server" }
  }
}
```

## Skills

| Skill | Type | Required inputs |
|-------|------|-----------------|
| `research` | prompt | `brand_brief, product_info, goal` |
| `strategy_angle` | prompt | `research, goal, target_audience` |
| `copy` | prompt | `angles, goal, target_audience` (+ optional `spread`) |
| `ab_test` | prompt | `copy, goal, target_audience` |
| `performance_interpret` | prompt | `performance` |
| `analyze_performance` | **tool** | a Meta/generic CSV (`csv_path`/`csv_content`) |

## Docs

- [docs/install.md](docs/install.md) — install, configure, run (< 15 min)
- [docs/skill-reference.md](docs/skill-reference.md) — per-skill inputs + output schemas
- [docs/workflows.md](docs/workflows.md) — loop order + field-gating
- [examples/sample_campaign/](examples/sample_campaign/) — a full worked loop

## License

[MIT](LICENSE)
