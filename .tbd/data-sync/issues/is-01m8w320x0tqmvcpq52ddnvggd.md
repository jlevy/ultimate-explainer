---
type: is
id: is-01m8w320x0tqmvcpq52ddnvggd
title: "Make the end-to-end test suite fast: five browser tests take 120 s of 159 s"
kind: task
status: open
priority: 2
version: 2
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T19:17:46.016Z
updated_at: 2026-12-02T19:49:02.120Z
---
Owner direction (2026-12-02): automated tests must be end to end, fast, and fail crisply. Measured at 972d6f6: the full suite takes 159 s; tests/test_editions.py takes 145 s, and five browser tests take about 24 s EACH (test_browser_catches_request_outside_base_path, test_browser_checks_at_project_base_path, test_browser_catches_an_anchor_that_fails_without_scripts, test_browser_catches_a_covered_deep_link_target, test_a_first_landing_that_misses_is_a_warning). 314 of 325 measured entries are under 0.5 s. Likely causes: a fresh Chromium launch per test, and check_browser's settle polling (bounded at 10 s) and retry running the full view by width by theme by script matrix every time. Fix without weakening any assertion: share one browser across tests, let tests target the single view/width they assert on, and make settle detection return as soon as the position is stable. Target: full suite well under 60 s. Every failure must name the exact page, anchor, width and condition.

## Notes

DONE on claude/awesome-lamport-tsr5cc (af0f512), draft PR jlevy/ultimate-explainer#7 to main. Suite 156 s to ~47 s (three runs 48.6/47.5/46.5; coordinator-verified 46.2 s; 326 passed, 2 skipped). Root cause: 32 sequential fixed 500 ms post-load waits in check_browser, which are load-bearing (CSS transitions still run at load in 8 of 32 settings), so they were OVERLAPPED (up to 4 pages load while earlier ones wait; each judged >= 499 ms after its own load), not removed. Tests share one Chromium and check only the asserted settings, with exact-message assertions; the full matrix is kept in the project-base-path test. Senior review in progress (focus: concurrency attribution of console errors and requests, the floor guarantee under CPU contention, vacuous narrowed tests). Merge needs owner confirmation.
