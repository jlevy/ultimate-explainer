---
type: is
id: is-01m8tre09201f8rnyc2vkxxq53
title: Minor checker gaps and undisposed suggestions from rounds A-C
kind: task
status: closed
priority: 3
version: 5
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
review: null
created_at: 2026-12-02T06:52:49.825Z
updated_at: 2026-12-02T18:26:23.847Z
started_at: 2026-12-02T06:59:48.474Z
closed_at: 2026-12-02T18:26:23.847Z
close_reason: "Fixed across layers 2 and 3, merged to main via #2 (6f4ff45) and #4 (9034fe5). Seeded tests failed before each fix; confirmed by the round-4 security review (YES-WITH-FOLLOWUPS) and by coordinator probes."
resolution: null
duplicate_of: null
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

ALL ITEMS FIXED. Layer 1, merged in #1 (4d59c12): E7 (6437fa1), E10 (baf2157), A3. Layer 2, PR #2 at 8ad7dbf: E11 (b99d64a), B3 (9d12274), B4 (847f2d3), run_ties hygiene (02c5dc5). Layer 3, PR #4 at e6f4765: E8 (853a5ff), E9 (bfed023), E12 (39696b8: anchor check added rather than docstring corrected), C3 (8ac87f4), C4 (072ae87). Disposition replies with tbd:dispositions markers posted for reviews A (#1), B (#2) and C (#4), each listing every finding. Close when #2 and #4 merge.
