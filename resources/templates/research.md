# Research Template (skill: `research`)

Reason **only over the inputs provided** in the CAMPAIGN CONTEXT (brand_brief,
product_info, goal, and — when present — target_audience, competitor_links,
prior_creative). Do **not** assume live web access or invent specific facts,
statistics, or named sources that are not derivable from the inputs.

Fill every field of the OUTPUT SCHEMA:

- **market_summary** (required): 2–5 sentences synthesizing the category, the
  product's role in it, and the opportunity implied by `goal`. Always provide
  this, even on a thin brief — keep it appropriately hedged when inputs are
  sparse.
- **trends**: category/behavioral shifts inferable from the brief. May be empty
  if the brief is too thin to support any.
- **competitor_positioning**: one object per competitor you can infer
  (especially from `competitor_links`). Each = `competitor`, `positioning`,
  `strengths[]`, `weaknesses[]`. Leave the list empty `[]` if no competitor
  information is available.
- **messaging_patterns**: recurring claims/angles competitors or the category
  lean on. Empty if not inferable.
- **whitespace_gaps**: unclaimed positioning territory the brand could own.
  When `competitor_links` are present, derive these from the gaps between
  competitor positionings.
- **audience_signals** (audience first-pass): ALWAYS produce at least one entry,
  even on a minimal brief. Each = `pain`, `motivation`, `objection`. Use
  `target_audience` when provided; otherwise infer the most likely buyer from
  `product_info` and `goal`.

Return ONLY a single JSON object that validates against the OUTPUT SCHEMA — no
prose, no markdown fences.
