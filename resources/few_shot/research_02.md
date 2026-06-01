# Few-shot: Research — thin/minimal brief (sparse but valid)

INPUT (CampaignContext excerpt — minimal, no competitors, no target_audience):
- brand_brief: "Small-batch cold brew coffee."
- product_info: "Bottled cold brew, unsweetened."
- goal: "Get trial."

EXPECTED OUTPUT (validates `ResearchOutput`; fields sparse but the audience
first-pass is still produced):
```json
{
  "market_summary": "Bottled cold brew sits in a growing ready-to-drink coffee niche. With only a minimal brief, the clearest opportunity is to drive trial among convenience-seeking coffee drinkers who value an unsweetened option.",
  "trends": [
    "Steady growth in ready-to-drink and unsweetened coffee"
  ],
  "competitor_positioning": [],
  "messaging_patterns": [],
  "whitespace_gaps": [],
  "audience_signals": [
    {
      "pain": "Wants quality coffee without prep time",
      "motivation": "Convenient caffeine that is not overly sweet",
      "objection": "Bottled coffee often tastes watered-down or sugary"
    }
  ]
}
```
