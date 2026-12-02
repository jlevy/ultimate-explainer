---
type: is
id: is-01m8t82se83xd97rtp4gwz3fhz
title: "Layer 1: exact 20-file bundle, LICENSE split, README, AGENTS.md, design doc, package checks"
kind: feature
status: closed
priority: 2
version: 8
delegate: claude-code@vm
labels: []
dependencies:
  - type: blocks
    target: is-01m8t82spsjgy59r4ftzh6dck6
parent_id: is-01m8t82s6ae31303jnrxfazfb7
child_order_hints:
  - is-01m8trdzpt5y002hns80y5g9r4
hold: null
hold_until: null
review: null
created_at: 2026-12-02T02:07:05.160Z
updated_at: 2026-12-02T07:14:28.451Z
started_at: 2026-12-02T02:07:09.573Z
closed_at: 2026-12-02T07:14:28.451Z
close_reason: Layer 1 merged to main as 4d59c12 via jlevy/ultimate-explainer#1 (squash, async merge pinned to verified head baf2157). Review A fully disposed (A1 fixed, A2 rebutted, A3 fixed) plus follow-up-audit findings E6, E7, E10 fixed with seeded tests; CI green on 3.11 and 3.13.
resolution: null
duplicate_of: null
---
Copy the 20 reviewed blocks exactly from plan@72f1747 into skills/ultimate-explainer/. MIT + CC BY 4.0 split matching practical-prose@ec876e5 LICENSE; license and provenance discoverable from the installed bundle without editing SKILL.md. README (deliverable, tested install, full example, glossary-only, rerun, optional tools by recipe, installed revision, upgrade). docs/ultimate-explainer-skill-design.md. tests/: structure, frontmatter, links/anchors, exact-copy parity, expected file set, missing-reference rejection, license/provenance, formatting. CI.

## Notes

Branch claude/vigilant-dirac-jv4eij, PR jlevy/ultimate-explainer#1 (stack #3, layer 1). CI green. Close on merge.
