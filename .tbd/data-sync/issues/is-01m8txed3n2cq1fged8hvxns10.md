---
type: is
id: is-01m8txed3n2cq1fged8hvxns10
title: "S4: the scan trusts register structure; 'reader_note_approved: no' publishes an unapproved note"
kind: bug
status: closed
priority: 1
version: 4
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
review: null
created_at: 2026-12-02T08:20:25.845Z
updated_at: 2026-12-02T18:20:29.163Z
started_at: 2026-12-02T08:20:43.101Z
closed_at: 2026-12-02T18:20:29.163Z
close_reason: "Fixed in layer 2, merged to main as 6f4ff45 via #2. Seeded tests failed before the fix; confirmed by the round-4 security review and by coordinator probes with a valid register."
resolution: null
duplicate_of: null
---
Security review S4 (records.py:731-733, 59-67, 394), reproduced independently by the coordinator. (C) 'reader_note_approved: no' loads as the STRING 'no' under YAML 1.2, which is truthy, so the unapproved reader note is treated as approved, excluded from needles, and published (exit 0 in html, md and pdf). records.py check on that folder reports 0 errors; softschema validate DOES flag it ('not of type boolean'), but no edition tool runs it. (I) items written as a mapping keyed by ID: only the keys become needles. A misspelled top-level key ('item:' for 'items:') makes the scan find nothing. (J) free text inside 'blocks:' is treated as public. Fix: validate the register's structure before building needles (items must be a list of mappings with ids; unknown top-level keys are errors); a note is approved only when reader_note_approved is the boolean True; public-ID fields are accepted only when they hold known IDs or gates, otherwise treated as private.

## Notes

Fixed by the security-fix writer: layer 2 at 2afef41 (PR #2), layer 3 at ec8f26a (PR #4), merged up to 18c8ed9 (PR #5); 293 passed, 2 skipped. Coordinator verified with a VALID register: clean control promotes; S1a exits 2; S1N refused ('no register text was scanned for'); S2A excerpt, S2B changed punctuation, S3F bare email and S3K URL-in-link are each refused with the leaked text named; --no-register promotes with visible warnings; --no-register combined with an existing register is refused as a contradiction. Follow-up security review (round 3) in progress. Close when it confirms the fix and #2/#4 merge.
