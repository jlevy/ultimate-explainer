---
type: is
id: is-01m8txecqjdqa6ccn8ech6hrxh
title: "S3: needle and output normalization are asymmetric and lossy; emails, URLs and dashes leak"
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
created_at: 2026-12-02T08:20:25.458Z
updated_at: 2026-12-02T18:20:28.873Z
started_at: 2026-12-02T08:20:42.790Z
closed_at: 2026-12-02T18:20:28.872Z
close_reason: "Fixed in layer 2, merged to main as 6f4ff45 via #2. Seeded tests failed before the fix; confirmed by the round-4 security review and by coordinator probes with a valid register."
resolution: null
duplicate_of: null
---
Security review S3 (records.py:635-669). Normalization deletes different things on each side: on needles, <...> spans and Markdown link targets; on scanned text, list and quote markers at line start and Markdown link targets. Promoted with exit 0: (F) request_ref 'Jane Doe <jane.doe@uni.example>' becomes the needle 'janedoe', so a source line with the bare email passes; (K) a private Google-Docs-style URL in the register, linked from the source, passes; a --sentinel inside a .md link target is missed (the same link in .html is caught); (D2) a register line containing '— see the email', with the source wrapped just before the dash, passes in .md and .html. Fix: strip markers and links from NEEDLES only, never from scanned text; add link targets, autolinks, and email and URL tokens as needles of their own; alphanumeric-only keys (S2) also neutralize dash variants.

## Notes

Fixed by the security-fix writer: layer 2 at 2afef41 (PR #2), layer 3 at ec8f26a (PR #4), merged up to 18c8ed9 (PR #5); 293 passed, 2 skipped. Coordinator verified with a VALID register: clean control promotes; S1a exits 2; S1N refused ('no register text was scanned for'); S2A excerpt, S2B changed punctuation, S3F bare email and S3K URL-in-link are each refused with the leaked text named; --no-register promotes with visible warnings; --no-register combined with an existing register is refused as a contradiction. Follow-up security review (round 3) in progress. Close when it confirms the fix and #2/#4 merge.
