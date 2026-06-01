# Few-shot: Performance Interpret (from analyze_performance output)

INPUT (CampaignContext excerpt):
- performance: output of `analyze_performance` on the sample Meta CSV (threaded into context.performance).
  - rank_metric: "roas"
  - top_performers: ANG-03 "Cold all day" (ROAS 7.0), ANG-01 "Proof - Verify steel" (ROAS 6.67)
  - bottom_performers: ANG-01 "Anti-greenwash" (ROAS 1.09), ANG-02 "Fair price" (ROAS 4.17)
  - low_volume_flagged: ["Low spend test", "Few clicks test"]  (excluded)
- angles: ANG-01/02/03 (for naming context).

EXPECTED OUTPUT (validates `PerformanceInterpretOutput`; >=1 iteration rec):
```json
{
  "win_patterns": [
    "Urgency/function framing ('still ice-cold at 5pm', ANG-03) delivered the highest ROAS at full volume.",
    "Proof-led messaging ('recycled steel you can verify', ANG-01) drove strong ROAS and conversion efficiency for eco commuters."
  ],
  "lose_patterns": [
    "Abstract 'anti-greenwash' framing (ANG-01, skeptics) returned the lowest ROAS despite the proof theme.",
    "Plain 'fair price' benefit framing (ANG-02) trailed the function and proof angles on ROAS."
  ],
  "attributions": [
    {
      "pattern": "Highest ROAS",
      "angle_id": "ANG-03",
      "hook": "Still ice-cold at 5pm",
      "audience": "commuters",
      "evidence": "Top performer at ROAS 7.0 with sufficient volume"
    },
    {
      "pattern": "Strong efficiency",
      "angle_id": "ANG-01",
      "hook": "Recycled steel you can verify",
      "audience": "eco commuters",
      "evidence": "ROAS 6.67 and high purchase volume"
    },
    {
      "pattern": "Weak ROAS",
      "angle_id": "ANG-01",
      "hook": "The anti-greenwash bottle",
      "audience": "skeptics",
      "evidence": "Bottom performer at ROAS 1.09"
    }
  ],
  "iteration_recommendations": [
    {
      "recommendation": "Scale ANG-03 and the proof variant of ANG-01; reallocate budget away from the 'fair price' (ANG-02) creative.",
      "rationale": "Both produced the highest ROAS at guardrail volume while ANG-02 lagged.",
      "target_angle_id": "ANG-03",
      "expected_metric_impact": "Higher blended ROAS"
    },
    {
      "recommendation": "Re-test the 'anti-greenwash' execution with a concrete proof hook before cutting the proof angle entirely.",
      "rationale": "Its weak ROAS appears tied to abstract framing, not the proof theme, which performed well elsewhere.",
      "target_angle_id": "ANG-01",
      "expected_metric_impact": "Recover ROAS on the skeptics segment"
    }
  ]
}
```
