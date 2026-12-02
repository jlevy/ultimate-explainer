---
type: is
id: is-01m8tre09201f8rnyc2vkxxq53
title: Minor checker gaps and undisposed suggestions from rounds A-C
kind: task
status: in_progress
priority: 3
version: 3
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
created_at: 2026-12-02T06:52:49.825Z
updated_at: 2026-12-02T07:14:28.704Z
started_at: 2026-12-02T06:59:48.474Z
---
Disposition audit. Grouped low-severity items, all reproduced:

- E7 check_bundle.py:52: the link regex silently skips images, reference-style definitions, single-quoted titles, link text wrapped across lines, and <angle> destinations. All five missing targets were missed. The bundle's 37 current relative links match markdown-it exactly, so nothing is missed TODAY. Consider parsing with markdown-it.
- E8 check.py:192-198: the digest check covers only files listed in build.json; files added after the build pass.
- E9 check.py:240-246: truncation detection looks only at level-2 headings by substring; a PDF missing its last page's final paragraph passes. 1- and 2-page truncations ARE caught.
- E10 check_bundle.py:91-96: a block-scalar description ('description: >') reads as '>', so the 1024-char limit never applies. The reviewed-copy check would catch an edited SKILL.md anyway.
- E11 tests/tools/source_checks.py: math_fidelity returns [] for an out-of-range locator even with a seeded defect, ignores $...$ and equation environments; resolve_locator accepts '#L10-20'; resolve_labeled extracts 'hm:Main' from 'Thm:Main'. Current fixtures are unaffected.
- E12: check.py's docstring promises 'working anchors with scripts disabled' but check_browser does not test anchors. (Lean replay skips are tracked in ue-sf9i.)
- Test hygiene: run_ties (test_fixtures.py:115) writes __pycache__ into the fixture tree.

Undisposed review suggestions - the review-state contract requires a disposition for each, so reviews A, B and C are not formally addressed until these get one: A3 (check_bundle.py:52 comment), B3 (records.py:269 __contains__), B4 (records.py:572-576 trust comment), C3 (build.py:316 bare assert), C4 (check.py:298 lambda comment).

## Notes

Layer-1 items DONE and merged in #1: E7 (link forms, 6437fa1), E10 (block-scalar frontmatter, baf2157), A3 (disposed as fixed by 6437fa1). Remaining: E8, E9, E12, C3, C4 (layer 3 writer, in progress); E11, B3, B4, run_ties hygiene (layer 2 writer, in progress).
