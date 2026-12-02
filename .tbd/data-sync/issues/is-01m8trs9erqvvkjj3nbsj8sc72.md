---
type: is
id: is-01m8trs9erqvvkjj3nbsj8sc72
title: "Pilot 3 setup: local thinking clone, upstream pin, run manifest skeleton"
kind: task
status: closed
priority: 2
version: 5
delegate: claude-code@vm
labels: []
dependencies:
  - type: blocks
    target: is-01m8trs9sxcbcvt37q2ra0r172
  - type: blocks
    target: is-01m8trsadezsrqswxf1cryvgtk
parent_id: is-01m8tqgpnap06rm12m18en2vr2
hold: null
hold_until: null
review: null
created_at: 2026-12-02T06:58:59.672Z
updated_at: 2026-12-02T07:33:15.234Z
started_at: 2026-12-02T06:59:51.267Z
closed_at: 2026-12-02T07:33:15.234Z
close_reason: "Pilot P1 done: clone (push URL disabled), upstream pinned at eac922d4, gitignored attic, manifest with 35 fingerprinted inputs. Evidence: /home/user/ue-pilot/evidence/transcripts/p1-validate.txt. Exposed G-P1-1 and G-P1-2 (filed in ue-rfot)."
resolution: null
duplicate_of: null
---
First step of the live homotopical-encryption pilot (ue-yicw). Make a local, never-pushed clone of jlevy/thinking under /home/user/ue-pilot on branch ue-pilot/p1-fresh-sign; clone upstream what-social-construct/homotopical-encrypt pinned at eac922d4b54a6375f53bac0bb1522dec5c4dbd09; create the gitignored attic/he/{sources,check,out} for private work. Public records go in explorations/homotopical-encryption/work/ inside the clone. Write work/manifest.yaml: edition slug homotopical-encryption-paper1-explainer, version 0.1.4+ue-pilot.1, previous v0.1.4, source revision eac922d4, skill revision, Practical Prose guidance SHA, tools kpress 0.3.13 and softschema 0.11.0, and sha256 fingerprints of every input. Validate with 'uvx --from softschema==0.11.0 softschema validate ... --require structural' and records.py check. Never touch tests/fixtures/paper1-slice and never push.
