---
type: is
id: is-01m8tr8zfynbvs7ksa5qjvcrfe
title: Gate 13 (transfer from the Squares cases) is entirely unbuilt
kind: feature
status: open
priority: 2
version: 2
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T06:50:05.182Z
updated_at: 2026-12-02T19:18:54.350Z
---
Gap-list review, gate 13. Nothing in this gate exists: greps for caption, multipart/recap and coverage-count terms find no hits in tests/ or skills/*/assets. Only manifest.reused_from requires a note (records.py:452).

The gate requires: on first landing a reader states the scoped result and reaches named broader context; moving substantial background to a supplement needs operator approval unless the brief authorizes it; in a multipart fixture a reader entering a later part finds a local recap and the full derivation; a caption using an unexplained symbol and a repeated figure value that drifts from its evidence are both detected; a retained-output join cannot be reported as a fresh rerun; and a finite check with the expected count but a missing case plus a duplicate fails coverage.

Worth prioritizing above the other absent gates because four of these are DETERMINISTIC and cheap to build with seeded fixtures: the finite-coverage count check (expected count, one missing case, one duplicate), the retained-join-as-fresh-rerun check, the unexplained-caption-symbol check, and figure-value drift. Build those as checkers; the reader-path parts belong with increment 3 (ue-rvzz).

## Notes

SPLIT per the owner's direction (2026-12-02): automated tests versus manual review. AUTOMATED (deterministic, end to end, fast, crisp): the finite-coverage count check (expected count, but one case missing and one duplicated, must fail and name both); a retained-output join reported as a fresh rerun must be refused; a caption using a symbol not explained in the caption or nearby text; a repeated figure value that drifts from its evidence record. These are mechanical and belong in pytest. MANUAL (runbook ue-nikl, a person judges): whether a first-landing reader can state the scoped result and reach broader context; whether background moved to a supplement had approval; whether a reader entering a later part finds a local recap. No agent-authored synthetic errors for the manual part.
