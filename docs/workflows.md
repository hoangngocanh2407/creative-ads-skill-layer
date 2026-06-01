# Workflows

## Recommended loop order

```
research ─▶ strategy_angle ─▶ copy ─▶ ab_test ─▶ analyze_performance (tool) ─▶ performance_interpret
                                                                                      │
                                                                                      ▼
                                                              iteration recommendations feed the next loop
```

1. **research** — market + competitor + audience from the brief.
2. **strategy_angle** — 5 ranked, rubric-scored angles (the differentiator).
3. **copy** — 3 formats × 3 variants from the top angle (or `spread` across angles).
4. **ab_test** — one decision-ready test isolating a single variable.
5. **analyze_performance** (tool) — compute metrics from a Meta/generic CSV.
6. **performance_interpret** — win/lose patterns + ≥1 iteration recommendation.

The harness owns the `CampaignContext` and appends each step's output to it
(`research`, `strategy`/`angles`, `copy`, `test_plan`, `performance`,
`iterations`). The server is stateless.

## Field-gated, not order-enforced

This order is a **recommendation, not a constraint**. Skills are **field-gated**:
a skill runs as soon as its `required_fields` are present and non-empty,
regardless of how you got there. If they're missing, the skill returns an
`ErrorOutput` listing `missing_fields` instead of a prompt — it never silently
proceeds and never enforces a fixed sequence.

Practical consequences:
- You can re-run any single skill (e.g. regenerate `copy`) without replaying the
  whole loop, as long as its inputs exist in the context.
- You can branch: run `copy` with `spread=True` for angle-resonance testing, or
  feed a `selected_angle_id` to focus a single angle.
- `performance_interpret` only needs `performance`; `angles`/`copy` are used for
  richer attribution when present but are not required.

## Language

Every prompt honors `context.language` (`en` or `vi`); natural-language output
is produced in that language. Default is `en`.
