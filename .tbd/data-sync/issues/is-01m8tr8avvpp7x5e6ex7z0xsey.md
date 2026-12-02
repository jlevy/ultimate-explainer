---
type: is
id: is-01m8tr8avvpp7x5e6ex7z0xsey
title: PDF private-data scan can silently no-op, and its test ignores that
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T06:49:44.059Z
updated_at: 2026-12-02T06:49:44.059Z
---
Gap-list review, gate 6 (clarification and release checks). The private-data scanner skips PDFs when pdftotext is absent, and test_editions.py::test_private_register_does_not_leak asserts only on .errors while ignoring not_run. So on a machine or CI image without pdftotext, the PDF leak scan does not run and the test still passes green.

This is the one hole in the leak-detection story that matters most: every other private-data check (sentinel in output, private ID and register file, search.json) is genuinely seeded and caught. Fix: make the test fail or explicitly skip when not_run is non-empty, and assert pdftotext availability wherever a PDF is in the selected editions.
