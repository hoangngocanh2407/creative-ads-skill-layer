# Final Report — creative-ads-skill-layer (TIP-012a, Builder/structural half)

**Build-side verification only.** The four live checks (live REQ-001 harness
run, REQ-016 install timing, REQ-019 marketer rating, REQ-020 pilot) are
executed by the Homeowner per the **12b runbook** and are marked
`DEFERRED-TO-LIVE` here. Structural evidence is not a live pass.

## Test baseline
- `pytest -W error::UserWarning` → **53 passed, 0 warnings**.
- Per module: `test_schemas.py` 33 · `test_performance.py` 7 · `test_golden.py` 5 · `test_docs.py` 4 · `test_server.py` 4.
- `schemas/json/`: **9 files** (3 common + 6 payload), regenerated via both exporters, idempotent (no diff).

## Requirement matrix (20)

| REQ | What | Status | Evidence / 12b pointer |
|-----|------|--------|------------------------|
| REQ-001 | Server runs + harness drives loop | **PARTIAL** | Structural PASS: 7 snapshots (`test_golden.py::test_all_snapshots_exist_and_validate`, `::test_walkthrough_runs_clean`), registry wired (`server/registry.py`, `server/app.py::register_all`), `test_server.py::test_must_prompts_present`. LIVE half → **12b step 1** (connect a real client, drive the loop) |
| REQ-002 | Stateless + CampaignContext per call | PASS | `schemas/common.py::CampaignContext`; `test_schemas.py::test_campaign_context_valid_and_rejects_bad`; `PromptSkill.render(context)` takes context each call (no server state) |
| REQ-003 | Skill=prompt, performance=tool, registered | PASS | `server/registry.py::register_all`; `test_server.py::test_must_prompts_present`, `::test_performance_tool_present` |
| REQ-004 | JSON Schema + envelope | PASS | `SkillOutput`/`ErrorOutput`; `test_schemas.py::test_envelope_serializes`, `::test_error_output_shape`; `schemas/json/*.json` |
| REQ-005 | CampaignContext schema | PASS | `test_schemas.py::test_campaign_context_valid_and_rejects_bad`; `schemas/json/CampaignContext.json` |
| REQ-006 | Per-skill semver in output | PASS | `test_schemas.py::test_skill_has_semver_version_embedded`; `SkillOutput.version` field |
| REQ-007 | Research skill | PASS | `test_schemas.py::test_golden_output_validates[research_01.md, research_02.md]` |
| REQ-008 | 5 ranked angles + 6-dim weighted score | PASS | `test_schemas.py::test_weighted_score_matches_formula_2dp`, `::test_weight_drift_guard`, `::test_malformed_strategy_rejected` |
| REQ-009 | Copy 3×3 | PASS | `test_schemas.py::test_golden_output_validates[copy_01.md]`, `::test_malformed_copy_rejected`; `test_golden.py::test_copy_variants_reference_valid_angle_ids` |
| REQ-010 | A/B test object | PASS | `test_schemas.py::test_golden_output_validates[ab_test_01.md]`; `skills/ab_test` validators (hypothesis template, quantitative rule, numeric guardrail) |
| REQ-011 | Performance Meta CSV + mapper + guardrail + iteration | PASS | `test_performance.py` (metrics, guardrail flag+exclude, generic mapper, missing-cols/empty/malformed errors, configurable threshold, interpret ≥1 rec) |
| REQ-012 | Output EN + VN | PASS | `test_schemas.py::test_render_language_directive_en_vi` |
| REQ-013 | Field-gated, not order-enforced | PASS | `test_schemas.py::test_field_gating_single_source_and_errors` (shared `schemas.common.missing_fields`); `docs/workflows.md` field-gating note |
| REQ-014 | Resources + sample campaign + sample CSV | PASS | `test_docs.py::test_resource_consistency_per_skill`; `test_golden.py` snapshots; `examples/sample_meta_ads.csv` |
| REQ-015 | pytest suite | PASS | 53 passed, 0 warnings (this run) |
| REQ-016 | Clean-machine install < 15 min | **DEFERRED-TO-LIVE** | **12b step 2** (time the install+example on a clean machine). Aid: `docs/install.md` copy-paste block |
| REQ-017 | Docs + MIT | PASS | `test_docs.py::test_docs_and_mit_license_present`, `::test_doc_drift_guard_gates_match_code` |
| REQ-018 | Repo structure | PASS | `test_docs.py::test_repo_structure_matches_blueprint` |
| REQ-019 | Quality ≥4/5 + scored angles + iteration rec from REAL CSV | **DEFERRED-TO-LIVE** | **12b step 4** (marketer rating + iteration rec on a real CSV). Structural halves PASS: scored angles (`test_weighted_score_matches_formula_2dp`), iteration rec (`test_performance.py::test_interpret_yields_at_least_one_recommendation`) |
| REQ-020 | Pilot (real or synthetic) | **DEFERRED-TO-LIVE** | **12b step 5** (run pilot). Backup material: `examples/sample_campaign/` (D2C brief) ready; B2B SaaS brief still to be added |

## Summary
- **16 PASS** (structural) · **1 PARTIAL** (REQ-001) · **3 DEFERRED-TO-LIVE** (REQ-016/019/020).
- Everything provable in the sandbox is green; the remaining items require the Homeowner's live 12b runbook.

## Notes for the Homeowner
- `<repo-url>` placeholder remains in `README.md` / `docs/install.md` — replace once the public repo exists (Homeowner step).
- The four DEFERRED-TO-LIVE checks must not be marked PASS until executed live.
