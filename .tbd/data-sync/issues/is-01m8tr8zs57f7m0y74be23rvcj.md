---
type: is
id: is-01m8tr8zs57f7m0y74be23rvcj
title: No end-to-end revision run, and build.py never writes the run manifest
kind: feature
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T06:50:05.477Z
updated_at: 2026-12-02T06:50:05.477Z
---
Gap-list review, gate 17 (revision) plus the FAQ half of gate 9 and the README's rerun example. Invalidation is tested only over a hand-written manifest graph: test_guidance_change_invalidates_only_its_consumers, test_source_change_invalidates_transitively, test_invalidate_compares_previous_manifest and test_failed_rebuild_keeps_last_edition all pass, and failed-rebuild safety is genuinely solid. But no real rerun has ever been done, and three of the four required source-revision changes are untested: a moved citation, a renamed term and a removed claim. Only the Lean assumption/declaration change is covered. Nothing verifies that publishable views carry no stale support.

Underlying defect: build.py writes build.json but NEVER writes the run manifest. manifest.yaml exists only as a hand-written template, so the thing invalidation depends on is not produced by the tool that should produce it.

To close: add a v1 to v2 source fixture carrying a moved citation, changed assumption, renamed term, removed claim and an FAQ status change on the same anchor, plus a guidance-only change at the same revision. Rebuild through build.py and check.py --promote, and assert only affected outputs change. Make build.py write or update the run manifest.
