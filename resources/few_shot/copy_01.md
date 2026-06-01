# Few-shot: Copy — 3 formats x 3 variants

This golden shows the **default mode (`spread=False`)**: all 9 variants derive
from the single selected angle (here `ANG-01` "Proof Over Promises", the
top-ranked angle) and every variant tags that one `angle_id`; the three variants
per format differ in tone/emphasis, not in angle.

> With `spread=True`, the variants would instead be distributed across the top
> angles (e.g. ANG-01/ANG-02/ANG-03), each tagging its own source `angle_id`.
> The schema is identical in both modes.

INPUT (CampaignContext excerpt):
- goal: "Drive first purchases from eco-conscious commuters aged 25–40."
- target_audience: "Urban commuters, 25–40, environmentally conscious."
- angles: ANG-01 "Proof Over Promises" (top-ranked), ANG-02, ANG-03.
- spread: false

EXPECTED OUTPUT (validates `CopyOutput`; exactly 3 of each format, all tagged
`ANG-01`):
```json
{
  "meta_ads": [
    {
      "angle_id": "ANG-01",
      "primary_text": "Most 'eco' bottles ask you to take their word for it. Aolu doesn't — our body is certified recycled steel, and we publish the proof.",
      "headline": "Recycled steel you can verify",
      "description": "Sustainability you don't take on faith."
    },
    {
      "angle_id": "ANG-01",
      "primary_text": "What does 'recycled' actually mean? At Aolu, it means a published sourcing trail for every bottle. No vague badges.",
      "headline": "We show our sources",
      "description": "Proof, not promises."
    },
    {
      "angle_id": "ANG-01",
      "primary_text": "Tired of greenwashed claims? So were we. That's why every Aolu bottle comes with verifiable recycled-steel proof.",
      "headline": "The anti-greenwash bottle",
      "description": "Verifiable from the inside out."
    }
  ],
  "emails": [
    {
      "angle_id": "ANG-01",
      "subject": "We'll show you the proof",
      "preview": "What 'recycled' actually means at Aolu",
      "body": "Plenty of bottles say 'eco'. We publish exactly what ours is made of: certified recycled stainless steel. See the breakdown and decide for yourself."
    },
    {
      "angle_id": "ANG-01",
      "subject": "No badges. Just sourcing.",
      "preview": "The receipts behind our recycled steel",
      "body": "Instead of a vague green badge, we share the sourcing trail for our recycled steel body — so 'sustainable' actually means something."
    },
    {
      "angle_id": "ANG-01",
      "subject": "Greenwashing? Not here.",
      "preview": "Proof you can check yourself",
      "body": "We built Aolu for people who are done taking eco claims on faith. Every bottle's recycled-steel proof is published and verifiable."
    }
  ],
  "landing_heroes": [
    {
      "angle_id": "ANG-01",
      "headline": "Not just 'eco'. Proven.",
      "subhead": "Certified recycled steel, with the sourcing published."
    },
    {
      "angle_id": "ANG-01",
      "headline": "Proof, not promises",
      "subhead": "See exactly what your bottle is made of."
    },
    {
      "angle_id": "ANG-01",
      "headline": "The bottle that shows its receipts",
      "subhead": "Verifiable recycled steel — no greenwashing."
    }
  ]
}
```
