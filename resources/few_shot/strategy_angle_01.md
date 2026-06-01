# Few-shot: Strategy & Angle — 5 ranked angles (Aolu reusable bottle)

INPUT (CampaignContext excerpt):
- goal: "Drive first purchases from eco-conscious commuters aged 25–40."
- target_audience: "Urban commuters, 25–40, environmentally conscious, mid-to-high income."
- research.competitor_positioning: HydroPure (premium/status, weak eco story), EcoFlask (budget, vague eco proof).
- research.whitespace_gaps: credible recycled-steel proof; premium function at a fairer price.

EXPECTED OUTPUT (validates `StrategyAngleOutput`; exactly 5 angles, sorted by
`weighted_score` descending):
```json
{
  "strategy": {
    "objective": "Convert first-time eco-conscious commuters by pairing credible sustainability proof with everyday function.",
    "funnel_stage": "Consideration to Conversion",
    "channels": ["Meta", "Instagram", "Email"]
  },
  "angles": [
    {
      "angle_id": "ANG-01",
      "name": "Proof Over Promises",
      "big_idea": "Earn trust by showing verifiable recycled-steel proof where rivals only say 'eco'.",
      "hook": "Not just 'eco' — recycled steel you can actually verify.",
      "proof_points": ["Body made from certified recycled stainless steel", "Published material sourcing"],
      "emotional_driver": "Trust",
      "target_segment": "Sceptical eco commuters who distrust vague green claims",
      "suggested_channel": "Meta",
      "cta": "See the proof",
      "scores": {"insight_depth": 5, "hook_strength": 5, "differentiation": 5, "audience_fit": 4, "proof": 4, "action_clarity": 4},
      "weighted_score": 4.65,
      "rationale": "Built on the real distrust insight and claims the recycled-proof whitespace neither competitor owns; strong hook and concrete proof, slightly broad audience."
    },
    {
      "angle_id": "ANG-02",
      "name": "Premium Function, Fair Price",
      "big_idea": "Premium thermal performance without the status-brand markup.",
      "hook": "All the performance of the status bottle. None of the status tax.",
      "proof_points": ["24h cold / 12h hot", "Lower price than premium incumbent"],
      "emotional_driver": "Smart pride",
      "target_segment": "Value-seeking professionals comparing to premium brands",
      "suggested_channel": "Meta",
      "cta": "Compare and save",
      "scores": {"insight_depth": 5, "hook_strength": 4, "differentiation": 5, "audience_fit": 4, "proof": 4, "action_clarity": 4},
      "weighted_score": 4.45,
      "rationale": "Directly attacks HydroPure's price weakness — a clear differentiation play; solid proof, hook is strong but slightly familiar."
    },
    {
      "angle_id": "ANG-03",
      "name": "All-Day Cold on the Commute",
      "big_idea": "Reliable temperature from first stop to last meeting.",
      "hook": "Still ice-cold when your commute isn't.",
      "proof_points": ["Double-wall insulation", "24-hour cold retention"],
      "emotional_driver": "Reliability",
      "target_segment": "Daily transit commuters",
      "suggested_channel": "Instagram",
      "cta": "Shop the commuter bottle",
      "scores": {"insight_depth": 4, "hook_strength": 5, "differentiation": 4, "audience_fit": 5, "proof": 3, "action_clarity": 4},
      "weighted_score": 4.25,
      "rationale": "Excellent scroll-stopping hook and perfect audience fit for commuters; function is table-stakes so differentiation and proof are moderate."
    },
    {
      "angle_id": "ANG-04",
      "name": "The Honest Eco Bottle",
      "big_idea": "Radical transparency as the antidote to greenwashing.",
      "hook": "We'll tell you exactly what it's made of.",
      "proof_points": ["Full material breakdown", "No vague eco badges"],
      "emotional_driver": "Integrity",
      "target_segment": "Highly sceptical sustainability buyers",
      "suggested_channel": "Email",
      "cta": "Read the breakdown",
      "scores": {"insight_depth": 4, "hook_strength": 4, "differentiation": 4, "audience_fit": 4, "proof": 4, "action_clarity": 3},
      "weighted_score": 3.9,
      "rationale": "Strong integrity angle aligned to the distrust insight; balanced across dimensions but the CTA is softer and less immediate."
    },
    {
      "angle_id": "ANG-05",
      "name": "Carry Less Guilt",
      "big_idea": "Make the sustainable choice feel effortless and good.",
      "hook": "Hydrate without the plastic guilt.",
      "proof_points": ["Reusable, recycled body", "Cuts single-use bottles"],
      "emotional_driver": "Relief",
      "target_segment": "Eco-aspirational commuters new to reusables",
      "suggested_channel": "Instagram",
      "cta": "Make the switch",
      "scores": {"insight_depth": 3, "hook_strength": 4, "differentiation": 3, "audience_fit": 4, "proof": 3, "action_clarity": 4},
      "weighted_score": 3.45,
      "rationale": "Emotionally resonant but a more familiar sustainability message, so insight and differentiation are lower than the leading angles."
    }
  ]
}
```
