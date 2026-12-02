---
type: is
id: is-01m8trsbc8eqsdw0bmvm3t29zq
title: "Pilot 3: staged local edition from skill records, with edition checks"
kind: task
status: closed
priority: 2
version: 4
delegate: claude-code@vm
labels: []
dependencies:
  - type: blocks
    target: is-01m8trsbn7g7xbbms3w8f0bv33
parent_id: is-01m8tqgpnap06rm12m18en2vr2
hold: null
hold_until: null
review: null
created_at: 2026-12-02T06:59:01.640Z
updated_at: 2026-12-02T08:23:17.458Z
started_at: 2026-12-02T07:55:33.919Z
closed_at: 2026-12-02T08:23:17.458Z
close_reason: "Pilot P7 done, with one deviation: promoted WITHOUT --browser, because every --browser run failed only on the deep-link timing regression (ue-peg1). Real edition (Paper 1 + Paper 2, 117 files) built with the fixed skill at ad9b3fc, check.py 0 errors, 43 KPress fonts exempted by digest, promoted. LEAK TEST on a real edition: clean edition 0 hits for the sentinel and all 23 register needles across 117 files and 2 PDF texts; planted sentinel REFUSED (3 errors: html, md, pdf); planted register text REFUSED. Duplicate IDs 0 in every page (old skill: 91 of 214 in the glossary). Invalidation lists 16 stale artifacts and 15 checks for a TeX change. Confirmed ue-xr9t and ue-xv9c on real output. New gaps: ue-peg1 (P1 regression), ue-20nd, ue-3r2s, ue-g68k."
resolution: null
duplicate_of: null
---
Write edition.yaml (FAQ on, base_path /thinking/explorations/, noindex false, both papers included so cross-paper links resolve, static: [figures, lean-crosswalk.html, reading-edition.css] as a workaround for unsupported companion views). Build with build.py --pdf, check with check.py --work --browser --sentinel, promote into the attic, run records.py invalidate. Add an explicit one-bit-example anchor before Figure 1 in the clone. Inspect by hand for the gaps check.py does not catch: duplicate IDs (ue-etet), wrong per-part PDF link, detached figure captions, URL preservation versus v0.1.4.
