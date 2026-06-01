# Sample Campaign — Aolu (D2C, pilot-backup brief)

A full run of the creative loop on one real-shaped brief, threading a single
`CampaignContext` through every MUST skill. This doubles as the **integration
evidence for REQ-001** (the loop runs end-to-end) and as **pilot-backup
material** (the D2C of the two Week-1 briefs).

## The brief

**Aolu** — reusable insulated water bottles for sustainability-minded urban
commuters. Differentiator: *prove* eco credentials (certified recycled steel)
rather than just claim them. Goal: drive first purchases from eco-conscious
commuters aged 25–40. (Full brief is in `00_brief.json`.)

## The loop and its snapshots

Each step appends its output to the `CampaignContext`; the JSON snapshot is the
**full context after that step** (every file validates against
`schemas.common.CampaignContext`, and each skill's output validates against its
own Pydantic model):

| Step | Skill (type) | Snapshot | Adds to context |
|------|--------------|----------|-----------------|
| 0 | — (brief) | `00_brief.json` | inputs |
| 1 | `research` (prompt) | `01_research.json` | `research` |
| 2 | `strategy_angle` (prompt) | `02_strategy_angles.json` | `strategy`, `angles` (5 ranked) |
| 3 | `copy` (prompt) | `03_copy.json` | `copy` (3×3) |
| 4 | `ab_test` (prompt) | `04_ab_test.json` | `test_plan` |
| 5 | `analyze_performance` (**tool**) | `05_performance.json` | `performance` (metrics) |
| 6 | `performance_interpret` (prompt) | `06_iteration.json` | `iterations` (win/lose + recs) |

Step 5 runs the pandas tool on [`../sample_meta_ads.csv`](../sample_meta_ads.csv)
(the canonical sample export): 6 rows, 2 flagged `low_volume` and excluded from
top/bottom, ROAS-ranked. Step 6 turns those metrics into ≥1 iteration
recommendation.

## Model A reminder

The server never calls an LLM. In a live run, steps 1–4 and 6 return a rendered
prompt for the *harness* to execute; the snapshots here use the canonical
few-shot goldens (`resources/few_shot/`) as stand-ins for the harness outputs so
the artifacts stay in sync with the resources. Only step 5 (the tool) executes
code on the server.

## Regenerate

```bash
python examples/sample_campaign/run_walkthrough.py
```

The script validates every step's output against its model and asserts that
field-gating **passes** at each step (e.g. `strategy_angle` receives
`research` + `goal` + `target_audience`). If a step ever gated, the walkthrough
would be wrong — not the skill.
