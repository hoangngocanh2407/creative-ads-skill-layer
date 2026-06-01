# Angle Scoring Rubric (skill: `strategy_angle`)

This rubric is the **single source of truth** for how every creative angle is
scored. It is the project's core differentiator. Score **each angle** on all six
dimensions below using an integer **1–5**, and provide a rationale.

## Dimensions & weights

| Dimension | Score key | Weight |
|-----------|-----------|--------|
| Insight depth | `insight_depth` | 25% |
| Hook strength | `hook_strength` | 20% |
| Differentiation | `differentiation` | 20% |
| Audience fit | `audience_fit` | 15% |
| Proof / credibility | `proof` | 10% |
| Action clarity | `action_clarity` | 10% |

Weights sum to **100%**. Do **not** invent new dimensions or change weights.

## Scoring scale (per dimension, 1–5)

- **5** — Exceptional: sharp, specific, clearly best-in-class on this dimension.
- **4** — Strong: clearly above average, minor room to improve.
- **3** — Adequate: competent but unremarkable.
- **2** — Weak: vague or generic; underdelivers.
- **1** — Poor: missing or counterproductive on this dimension.

## Dimension guidance

- **Insight depth** — Is the angle built on a real, non-obvious audience truth?
- **Hook strength** — Would the opening line/visual stop the scroll?
- **Differentiation** — Does it claim territory competitors do **not** own? Use
  the provided competitor positionings and whitespace gaps to judge this.
- **Audience fit** — Does it match the real `target_audience` (not a guess)?
- **Proof / credibility** — Are the `proof_points` concrete and believable?
- **Action clarity** — Is the `cta` and next step unambiguous?

## Weighted score

```
weighted_score = (
    insight_depth*25 + hook_strength*20 + differentiation*20 +
    audience_fit*15 + proof*10 + action_clarity*10
) / 100
```

Round to 2 decimals (range 1.00–5.00). Return **exactly 5 angles**, sorted by
`weighted_score` **descending**, each with a non-empty `rationale`.
