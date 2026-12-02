---
type: is
id: is-01m8trsbc8eqsdw0bmvm3t29zq
title: "Pilot 3: staged local edition from skill records, with edition checks"
kind: task
status: in_progress
priority: 2
version: 3
delegate: claude-code@vm
labels: []
dependencies:
  - type: blocks
    target: is-01m8trsbn7g7xbbms3w8f0bv33
parent_id: is-01m8tqgpnap06rm12m18en2vr2
hold: null
hold_until: null
created_at: 2026-12-02T06:59:01.640Z
updated_at: 2026-12-02T07:55:33.919Z
started_at: 2026-12-02T07:55:33.919Z
---
Write edition.yaml (FAQ on, base_path /thinking/explorations/, noindex false, both papers included so cross-paper links resolve, static: [figures, lean-crosswalk.html, reading-edition.css] as a workaround for unsupported companion views). Build with build.py --pdf, check with check.py --work --browser --sentinel, promote into the attic, run records.py invalidate. Add an explicit one-bit-example anchor before Figure 1 in the clone. Inspect by hand for the gaps check.py does not catch: duplicate IDs (ue-etet), wrong per-part PDF link, detached figure captions, URL preservation versus v0.1.4.
