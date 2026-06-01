# Few-shot: Research — full brief with competitors

INPUT (CampaignContext excerpt):
- brand_brief: "Aolu — reusable insulated water bottles for urban commuters who care about sustainability."
- product_info: "18oz double-wall stainless steel bottle, 24h cold / 12h hot, leak-proof cap, recycled steel body."
- goal: "Drive first purchases from eco-conscious commuters aged 25–40."
- target_audience: "Urban commuters, 25–40, environmentally conscious, mid-to-high income."
- competitor_links: ["https://hydropure.example", "https://ecoflask.example"]

EXPECTED OUTPUT (validates `ResearchOutput`):
```json
{
  "market_summary": "The reusable bottle category is crowded but polarized between premium lifestyle brands and budget eco options. Aolu's recycled-steel body plus strong thermal performance positions it to win sustainability-minded commuters who still expect premium function. The goal of driving first purchases favors messaging that pairs credible eco proof with everyday commuter utility.",
  "trends": [
    "Shift from single-use to reusable driven by workplace and transit norms",
    "Buyers increasingly scrutinize 'recycled' claims and want specifics",
    "Thermal performance has become table-stakes, not a differentiator"
  ],
  "competitor_positioning": [
    {
      "competitor": "HydroPure",
      "positioning": "Premium lifestyle hydration brand leaning on design and status",
      "strengths": ["Strong brand recognition", "Premium retail presence"],
      "weaknesses": ["High price", "Thin sustainability story"]
    },
    {
      "competitor": "EcoFlask",
      "positioning": "Budget eco-friendly option competing on price and green claims",
      "strengths": ["Low price", "Broad availability"],
      "weaknesses": ["Perceived lower durability", "Vague eco proof"]
    }
  ],
  "messaging_patterns": [
    "'Keeps drinks cold for 24 hours' repeated as a hero claim",
    "Generic 'eco-friendly' badges without material specifics"
  ],
  "whitespace_gaps": [
    "Credible, specific recycled-material proof (recycled steel) the premium player lacks",
    "Premium function at a fairer price than the status brand"
  ],
  "audience_signals": [
    {
      "pain": "Wants to cut single-use plastic but distrusts vague green claims",
      "motivation": "Feel responsible without sacrificing everyday function",
      "objection": "Is 'recycled' real or just marketing?"
    },
    {
      "pain": "Commute leaves drinks warm by mid-morning",
      "motivation": "Reliable all-day temperature on the move",
      "objection": "Premium bottles feel overpriced for what they do"
    }
  ]
}
```
