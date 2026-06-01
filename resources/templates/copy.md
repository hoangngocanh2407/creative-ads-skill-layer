# Copy Template (skill: `copy`)

Produce ad copy in **exactly 3 MUST formats**, **exactly 3 variants each**.
Do **not** add other formats (Google RSA / short-form social are out of scope).

Angle sourcing is controlled by the optional `spread` input (default `False`):

- **`spread = False` (DEFAULT):** write ALL 9 variants from the selected angle
  (`selected_angle_id`, else the top-ranked `angles[0]`). Every variant tags
  that one `angle_id`. Variants differ in tone/emphasis, not in angle.
- **`spread = True`:** distribute the 9 variants across the top angles for
  angle-resonance testing; each variant tags its own source `angle_id`.

In both modes, **every variant must tag the `angle_id` it derives from**, and
that id must be one of the angles provided in context.

## Formats and required sub-fields

- **meta_ads** (3): `angle_id`, `primary_text`, `headline`, `description`
- **emails** (3): `angle_id`, `subject`, `preview`, `body`
- **landing_heroes** (3): `angle_id`, `headline`, `subhead`

## Guidance

- Keep each variant on-message for its angle's `big_idea` and `hook`; vary tone
  and emphasis across the 3 variants so they are genuinely distinct.
- Reflect the campaign `goal` and the real `target_audience`.
- Meta `primary_text` is the scroll body; `headline` is short; `description` is
  the supporting line. Email `preview` is the inbox preview text. Landing
  `subhead` supports the hero `headline`.
- Write ALL natural-language copy in the requested language (`en` or `vi`).

Return ONLY a single JSON object that validates against the OUTPUT SCHEMA — no
prose, no markdown fences.
