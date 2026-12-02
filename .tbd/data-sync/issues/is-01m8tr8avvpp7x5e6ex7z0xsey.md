---
type: is
id: is-01m8tr8avvpp7x5e6ex7z0xsey
title: PDF private-data scan can silently no-op, and its test ignores that
kind: bug
status: in_progress
priority: 2
version: 3
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
created_at: 2026-12-02T06:49:44.059Z
updated_at: 2026-12-02T07:51:29.744Z
started_at: 2026-12-02T06:59:50.606Z
---
Gap-list review, gate 6 (clarification and release checks). The private-data scanner skips PDFs when pdftotext is absent, and test_editions.py::test_private_register_does_not_leak asserts only on .errors while ignoring not_run. So on a machine or CI image without pdftotext, the PDF leak scan does not run and the test still passes green.

This is the one hole in the leak-detection story that matters most: every other private-data check (sentinel in output, private ID and register file, search.json) is genuinely seeded and caught. Fix: make the test fail or explicitly skip when not_run is non-empty, and assert pdftotext availability wherever a PDF is in the selected editions.

## Notes

Fixed on claude/ue-editions (PR #4) by the layer-3 writer with a seeded test that failed before the fix; pushed as fast-forward 264b0e7, included in e6f4765. Full suite 233 passed, 2 skipped (both Lean). Close on merge of #4.
