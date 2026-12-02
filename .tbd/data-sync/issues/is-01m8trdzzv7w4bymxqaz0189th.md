---
type: is
id: is-01m8trdzzv7w4bymxqaz0189th
title: "Edition build: static entries can overwrite generated views, and the register guard checks only the file name"
kind: bug
status: closed
priority: 2
version: 4
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82syqvv181ts4hqa7cq27
hold: null
hold_until: null
review: null
created_at: 2026-12-02T06:52:49.531Z
updated_at: 2026-12-02T18:26:23.252Z
started_at: 2026-12-02T06:59:50.309Z
closed_at: 2026-12-02T18:26:23.252Z
close_reason: "Fixed across layers 2 and 3, merged to main via #2 (6f4ff45) and #4 (9034fe5). Seeded tests failed before each fix; confirmed by the round-4 security review (YES-WITH-FOLLOWUPS) and by coordinator probes."
resolution: null
duplicate_of: null
---
Disposition audit: review C's finding C2 is INCOMPLETE (build.py:340,351-367,383-388). publish_as is now limited to a plain file name and the five names in GENERATED are protected, but:

- A static entry can still replace a generated view page (<stem>.html or <stem>.md), and check_static passes afterwards (probe E5: a static entry overwrote glossary.md and was accepted).
- The guard against publishing clarifications.md checks only the NAME. publish_as: notes.md gets the private register past it (probe E6). The build accepts it, and check.py without --work passes; only with --work does the content scan catch it (6 errors). Combined with ue-ryid, the default path publishes the register.

Fix: reject any static entry whose output path collides with a generated view, and identify the register by source path or content, not by output name.

## Notes

Fixed on claude/ue-editions (PR #4) by the layer-3 writer with a seeded test that failed before the fix; pushed as fast-forward 264b0e7, included in e6f4765. Full suite 233 passed, 2 skipped (both Lean). Close on merge of #4.
