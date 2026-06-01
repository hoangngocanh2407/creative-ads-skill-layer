# Few-shot: A/B Test — headline framing (Aolu reusable bottle)

INPUT (CampaignContext excerpt):
- goal: "Drive first purchases from eco-conscious commuters aged 25–40."
- target_audience: "Urban commuters, 25–40, environmentally conscious."
- copy: Meta ads from ANG-01 (proof-led) and ANG-02 (benefit-led).

EXPECTED OUTPUT (validates `ABTestOutput`; one variable isolated, templated
hypothesis, quantitative decision_rule, numeric guardrail):
```json
{
  "hypothesis": "We believe a proof-led headline for eco-conscious commuters will increase first-purchase conversion versus a benefit-led headline, measured by purchase conversion rate.",
  "variable_under_test": "Meta ad headline framing (proof-led vs benefit-led)",
  "control": {
    "variant_id": "A-control",
    "description": "Benefit-led headline: 'Premium function, fair price' (everything else held constant)."
  },
  "variants": [
    {
      "variant_id": "B-proof",
      "description": "Proof-led headline: 'Recycled steel you can verify' (only the headline changes)."
    }
  ],
  "primary_metric": "Purchase conversion rate (CVR)",
  "secondary_metrics": ["Click-through rate (CTR)", "Cost per purchase (CPA)"],
  "guardrail": "Run until each variant reaches at least 8,000 impressions and 200 clicks, and run for a minimum of 7 days before concluding.",
  "decision_rule": "Ship the proof-led variant if its CVR beats the control by at least 10% (relative) at 95% confidence once guardrail volume is met; otherwise keep the control.",
  "launch_checklist": [
    "Confirm purchase tracking via pixel/CAPI is firing",
    "Split budget evenly across the two variants",
    "Use identical audience, placements, and schedule",
    "Change only the headline; hold all other elements constant"
  ]
}
```
