# Skill Reference

All skills are **MCP prompts** except `analyze_performance`, which is an **MCP
tool**. Prompt skills return a rendered prompt (system + user) embedding the
skill's `output_schema` (JSON Schema) for the harness's own model to run — the
server never calls an LLM. Each prompt is field-gated: if a required field is
absent/empty it returns an `ErrorOutput` listing `missing_fields` instead of a
prompt.

Output envelope (all skills): `{ skill_id, version, campaign_id, payload }`.
Error: `{ error_code, message, missing_fields[] }`. JSON Schemas for every model
live in `schemas/json/`.

---

## `research` (prompt) — v0.1.0
**Purpose:** Merged market + competitor + audience research (MUST tier), reasoning over provided inputs only (no live web).
**required_fields:** `brand_brief`, `product_info`, `goal`
**Optional-but-used:** `target_audience`, `competitor_links`
**Output payload (`ResearchOutput`):** `market_summary` (required) · `trends[]` · `competitor_positioning[]` (`competitor`, `positioning`, `strengths[]`, `weaknesses[]`) · `messaging_patterns[]` · `whitespace_gaps[]` · `audience_signals[]` (`pain`, `motivation`, `objection`)
**Example I/O:** `resources/few_shot/research_01.md` (full), `research_02.md` (thin brief)

## `strategy_angle` (prompt) — v0.1.0 · differentiator
**Purpose:** Generate exactly 5 ranked creative angles scored on a fixed 6-dimension weighted rubric.
**required_fields:** `research`, `goal`, `target_audience`
**Output payload (`StrategyAngleOutput`):** `strategy` (`objective`, `funnel_stage`, `channels[]`) + `angles[5]` — each `{angle_id, name, big_idea, hook, proof_points[], emotional_driver, target_segment, suggested_channel, cta, scores{6}, weighted_score, rationale}`, sorted by `weighted_score` desc.
**Rubric (`resources/rubrics/angle_scoring.md`):** Insight 25 / Hook 20 / Differentiation 20 / Audience fit 15 / Proof 10 / Action 10 (each 1–5). `weighted_score = sum(score*weight)/100`, 2 decimals.
**Example I/O:** `resources/few_shot/strategy_angle_01.md`

## `copy` (prompt) — v0.1.0
**Purpose:** Generate exactly 3 variants each for 3 MUST formats, tagged by source angle.
**required_fields:** `angles`, `goal`, `target_audience`
**Optional inputs:** `selected_angle_id` (default top-ranked `angles[0]`), `spread: bool = False`
 - `spread=False` (default): all 9 variants from the selected angle, tagging that one `angle_id`.
 - `spread=True`: distribute variants across top angles, each tagging its own `angle_id`.
**Output payload (`CopyOutput`):** `meta_ads[3]` (`angle_id`, `primary_text`, `headline`, `description`) · `emails[3]` (`angle_id`, `subject`, `preview`, `body`) · `landing_heroes[3]` (`angle_id`, `headline`, `subhead`)
**Example I/O:** `resources/few_shot/copy_01.md`

## `ab_test` (prompt) — v0.1.0
**Purpose:** Design one decision-ready A/B test that isolates exactly one variable.
**required_fields:** `copy`, `goal`, `target_audience`
**Output payload (`ABTestOutput`):** `hypothesis` ("We believe [X] for [audience] will [outcome], measured by [metric].") · `variable_under_test` (exactly one) · `control` + `variants[]` (`variant_id`, `description`) · `primary_metric` · `secondary_metrics[]` · `guardrail` (numeric min volume/duration) · `decision_rule` (quantitative) · `launch_checklist[]`
**Example I/O:** `resources/few_shot/ab_test_01.md`

## `performance_interpret` (prompt) — v0.1.0
**Purpose:** Turn computed performance metrics into patterns + iteration advice (ignores low-volume rows).
**required_fields:** `performance`
**Source:** the `analyze_performance` tool output, threaded into `CampaignContext.performance`.
**Optional-but-used:** `angles`, `copy` (for attribution naming)
**Output payload (`PerformanceInterpretOutput`):** `win_patterns[]` · `lose_patterns[]` · `attributions[]` (`pattern`, `angle_id?`, `hook?`, `audience?`, `evidence?`) · `iteration_recommendations[]` (≥1; `recommendation`, `rationale`, `target_angle_id?`, `expected_metric_impact?`)
**Example I/O:** `resources/few_shot/performance_interpret_01.md`

---

## `analyze_performance` (tool) — pandas, the only code the server runs
**Purpose:** Normalize a Meta Ads CSV (auto-detected) or a generic CSV (`column_map`) and compute metrics under a volume guardrail. Never calls an LLM; returns structured JSON (or `ErrorOutput` on empty/malformed input).
**Inputs:** `csv_path` **or** `csv_content`; optional `column_map` (field→column); `min_impressions` (default **1000**), `min_clicks` (default **20**), `rank_metric` (default auto: roas→cpa→ctr), `top_n` (default 3).
**Computes per row:** CTR, CPC, CPM, conversion_rate, CPA, and ROAS (only if revenue present).
**Volume guardrail:** rows below the threshold are flagged `low_volume` and **excluded** from top/bottom performers but **still reported** in `metrics_by_row`.
**Output payload (`PerformanceMetrics`):** `rows_normalized` (count) · `rank_metric` · `thresholds` · `metrics_by_row[]` · `top_performers[]` · `bottom_performers[]` · `low_volume_flagged[]`
**Scope:** deep support = Meta export + generic mapper only (Google/TikTok are STRETCH, not built).
**Sample data:** `examples/sample_meta_ads.csv`
