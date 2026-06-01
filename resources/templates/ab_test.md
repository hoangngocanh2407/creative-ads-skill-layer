# A/B Test Template (skill: `ab_test`)

Design **one** decision-ready A/B test. Output must validate against the OUTPUT
SCHEMA and satisfy all of the following:

- **variable_under_test**: isolate EXACTLY ONE variable. The `control` and every
  entry in `variants[]` must differ ONLY in that variable (no multivariate
  tests in this tier).
- **hypothesis**: follow this exact template —
  `"We believe [X] for [audience] will [outcome], measured by [metric]."`
- **control** / **variants[]**: each has a `variant_id` and a `description`. The
  control is the current/baseline; variants are the challengers.
- **primary_metric**: the single metric the decision hinges on.
- **secondary_metrics[]**: supporting metrics to watch.
- **guardrail**: a minimum volume (impressions/clicks) or duration (days) before
  any conclusion is drawn. Must include a number.
- **decision_rule**: quantitative — e.g. "ship the variant if `primary_metric`
  beats control by ≥ X% at guardrail volume; otherwise keep control."
- **launch_checklist[]**: concrete pre-launch checks (tracking, even split,
  identical targeting, hold-all-else-constant).

Return ONLY a single JSON object that validates against the OUTPUT SCHEMA — no
prose, no markdown fences. Write natural-language fields in the requested
language (`en` or `vi`).
