---
type: is
id: is-01m8txeccfy7d51yp6xt0fg6q8
title: "S2: needles match only whole fields or lines, so an excerpt, a punctuation change, or a table cell leaks"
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
created_at: 2026-12-02T08:20:25.102Z
updated_at: 2026-12-02T18:20:28.581Z
started_at: 2026-12-02T08:20:42.502Z
closed_at: 2026-12-02T18:20:28.581Z
close_reason: "Fixed in layer 2, merged to main as 6f4ff45 via #2. Seeded tests failed before the fix; confirmed by the round-4 security review and by coordinator probes with a valid register."
resolution: null
duplicate_of: null
---
Security review S2 (records.py:682-699, 742-745, 848-850). Each needle is a whole field value or a whole body line, matched as an exact substring. All three were promoted with exit 0: (A) the source quotes only the register question's second sentence, leaked into html, md and pdf; (B) the whole question with '?' changed to '.'; (H) a single register table cell copied into a source table. Fix: compare on keys of letters and digits only; add a needle per sentence and per table cell with a floor of 20 alphanumerics (optionally 8-word shingles). The reviewer's prototype (/tmp/claude-0/secreview/probes/scripts/prototype_fix.py) catches A, B, D2, F, H and K with no false positives on the clean demo. FALSE-POSITIVE RISK to manage: a register often QUOTES public text from the paper; a sentence-level needle for a quoted public sentence would block every promotion. Test against the live pilot's real register.

## Notes

Fixed by the security-fix writer: layer 2 at 2afef41 (PR #2), layer 3 at ec8f26a (PR #4), merged up to 18c8ed9 (PR #5); 293 passed, 2 skipped. Coordinator verified with a VALID register: clean control promotes; S1a exits 2; S1N refused ('no register text was scanned for'); S2A excerpt, S2B changed punctuation, S3F bare email and S3K URL-in-link are each refused with the leaked text named; --no-register promotes with visible warnings; --no-register combined with an existing register is refused as a contradiction. Follow-up security review (round 3) in progress. Close when it confirms the fix and #2/#4 merge.
