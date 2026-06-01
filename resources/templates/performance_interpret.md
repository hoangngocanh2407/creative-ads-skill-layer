# Performance Interpret Template (skill: `performance_interpret`)

You are given `performance` (the structured output of the `analyze_performance`
tool, threaded into the CampaignContext). Reason over those numbers only — do
not recompute or invent metrics.

Produce output that validates against the OUTPUT SCHEMA:

- **win_patterns[]**: what the `top_performers` have in common (angle, hook,
  audience, format). Base these on rows that are NOT `low_volume`.
- **lose_patterns[]**: what the `bottom_performers` share. Again, ignore
  `low_volume_flagged` rows — they are inconclusive under the volume guardrail.
- **attributions[]**: map each pattern to its `angle_id` / `hook` / `audience`
  (from the row `dimensions`), with short `evidence` (the metric that supports
  it). Use the provided `angles` / `copy` for naming context when present.
- **iteration_recommendations[]**: AT LEAST ONE concrete next step — what to
  scale, cut, or re-test, with a `rationale` tied to the metrics. Reference a
  `target_angle_id` where relevant.

Do not draw win/lose conclusions from `low_volume_flagged` rows. Return ONLY a
single JSON object that validates against the OUTPUT SCHEMA, in the requested
language (`en` or `vi`).
