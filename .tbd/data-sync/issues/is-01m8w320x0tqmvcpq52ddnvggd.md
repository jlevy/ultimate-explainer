---
type: is
id: is-01m8w320x0tqmvcpq52ddnvggd
title: "Make the end-to-end test suite fast: five browser tests take 120 s of 159 s"
kind: task
status: closed
priority: 2
version: 4
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
review: null
created_at: 2026-12-02T19:17:46.016Z
updated_at: 2026-12-02T20:53:07.079Z
closed_at: 2026-12-02T20:53:07.077Z
close_reason: "Merged to main as 122635f via jlevy/ultimate-explainer#7 (squash, pinned to bc3f99d, CI green on 3.12 and 3.13). Suite 156 s to 55-59 s. Review A (request-changes) fully disposed: judgment timing restored to about 500 ms per page, with a regression test (transient tabs at 800 ms) that fails on the first version; attribution, input validation, CLI full-matrix and shared-browser health are now tested."
resolution: null
duplicate_of: null
---
Owner direction (2026-12-02): automated tests must be end to end, fast, and fail crisply. Measured at 972d6f6: the full suite takes 159 s; tests/test_editions.py takes 145 s, and five browser tests take about 24 s EACH (test_browser_catches_request_outside_base_path, test_browser_checks_at_project_base_path, test_browser_catches_an_anchor_that_fails_without_scripts, test_browser_catches_a_covered_deep_link_target, test_a_first_landing_that_misses_is_a_warning). 314 of 325 measured entries are under 0.5 s. Likely causes: a fresh Chromium launch per test, and check_browser's settle polling (bounded at 10 s) and retry running the full view by width by theme by script matrix every time. Fix without weakening any assertion: share one browser across tests, let tests target the single view/width they assert on, and make settle detection return as soon as the position is stable. Target: full suite well under 60 s. Every failure must name the exact page, anchor, width and condition.

## Notes

PR #7 at bc3f99d: Review A (request-changes) fully disposed. A1 timing fixed: load-to-judgment back to 500/501/502/503 ms, matching the pre-speedup behavior; a regression test fails on af0f512 and the coordinator confirmed that by swapping the old check.py in. A2-A6 fixed. Suite 156 s to 55-59 s (coordinator: 339 passed, 2 skipped in 54.8 s). CI green on 3.12 and 3.13. The PR description's earlier false 'no weakening' claim is corrected. Awaiting owner confirmation to merge.
