---
type: is
id: is-01m8w2b2rczqxttg4zzsgmfwyx
title: "Misnamed test: test_bad_url_target_id_in_citation_check seeds an unknown claim id"
kind: chore
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T19:05:14.252Z
updated_at: 2026-12-02T19:05:14.252Z
---
Found while writing the acceptance matrix. tests/test_records.py::test_bad_url_target_id_in_citation_check actually seeds an unknown CLAIM id, not a bad URL target id. The URL-target case is covered by tests/test_editions.py::test_broken_anchor_is_reported. Rename the test to what it checks (and update docs/acceptance-matrix.md, whose guard test will fail on the rename until the citation is updated, which is intended).
