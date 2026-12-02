---
type: is
id: is-01m8txeetvhaz94nv16mb4eakn
title: "S9: promoting edition.previous as a rollback deletes the edition it replaces"
kind: bug
status: closed
priority: 3
version: 4
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
review: null
created_at: 2026-12-02T08:20:27.611Z
updated_at: 2026-12-02T18:20:29.392Z
started_at: 2026-12-02T08:20:44.130Z
closed_at: 2026-12-02T18:20:29.392Z
close_reason: "Fixed in layer 2, merged to main as 6f4ff45 via #2. Seeded tests failed before the fix; confirmed by the round-4 security review and by coordinator probes with a valid register."
resolution: null
duplicate_of: null
---
Security review S9 (records.py:574-616). 'records.py promote edition.previous edition ...' exits 0; the edition becomes the old version and edition.previous is gone, with a false 'prior edition kept' message. Fix: refuse a staging folder that is, or sits inside, .previous, .incoming or .outgoing. INFERRED: .previous sits beside the edition, so promoting into a published tree leaves the old edition published too.

## Notes

Fixed by the security-fix writer: layer 2 at 2afef41 (PR #2), layer 3 at ec8f26a (PR #4), merged up to 18c8ed9 (PR #5); 293 passed, 2 skipped. Coordinator verified with a VALID register: clean control promotes; S1a exits 2; S1N refused ('no register text was scanned for'); S2A excerpt, S2B changed punctuation, S3F bare email and S3K URL-in-link are each refused with the leaked text named; --no-register promotes with visible warnings; --no-register combined with an existing register is refused as a contradiction. Follow-up security review (round 3) in progress. Close when it confirms the fix and #2/#4 merge.
