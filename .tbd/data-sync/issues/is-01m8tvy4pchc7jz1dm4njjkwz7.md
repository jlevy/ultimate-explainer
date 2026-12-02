---
type: is
id: is-01m8tvy4pchc7jz1dm4njjkwz7
title: "No crosswalk view: build.py generates glossary and FAQ views but not the crosswalk the design says is generated"
kind: feature
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T07:54:04.364Z
updated_at: 2026-12-02T07:54:04.364Z
---
Pilot gap G-P5-9. build.py has glossary_markdown and faq_markdown generators but nothing for crosswalk.yaml, although docs/ultimate-explainer-skill-design.md (L189-L190) says views are generated from records. The recipe's step 3 (a readable crosswalk table) therefore has no tool, and the pilot left it undone. The adopter's existing exploration ships a 73 KB interactive lean-crosswalk.html, which the skill cannot produce (see also ue-xr9t, companion views). Add a crosswalk view generator with stable per-link anchors, linked from the claim and source locators.
