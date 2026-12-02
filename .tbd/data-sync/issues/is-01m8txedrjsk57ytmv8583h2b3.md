---
type: is
id: is-01m8txedrjsk57ytmv8583h2b3
title: "S6: an incomplete scan still exits 0 outside --promote, and unlistable folders are not reported"
kind: bug
status: closed
priority: 2
version: 4
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
review: null
created_at: 2026-12-02T08:20:26.513Z
updated_at: 2026-12-02T18:26:22.034Z
started_at: 2026-12-02T08:20:43.777Z
closed_at: 2026-12-02T18:26:22.034Z
close_reason: "Fixed across layers 2 and 3, merged to main via #2 (6f4ff45) and #4 (9034fe5). Seeded tests failed before each fix; confirmed by the round-4 security review (YES-WITH-FOLLOWUPS) and by coordinator probes."
resolution: null
duplicate_of: null
---
Security review S6. scan-private on a folder with data.json.gz prints a not-run line and then '✔︎ 0 errors', exit 0. check.py without --promote on an edition with a PNG exits 0. Run as non-root, a mode-000 folder holding private text gives '0 errors, 0 warnings' with NO not-run entry (promotion still fails at copytree). Fix: a distinct non-zero exit code whenever not_run is non-empty; report folders that cannot be listed as not run.

## Notes

Fixed by the security-fix writer: layer 2 at 2afef41 (PR #2), layer 3 at ec8f26a (PR #4), merged up to 18c8ed9 (PR #5); 293 passed, 2 skipped. Coordinator verified with a VALID register: clean control promotes; S1a exits 2; S1N refused ('no register text was scanned for'); S2A excerpt, S2B changed punctuation, S3F bare email and S3K URL-in-link are each refused with the leaked text named; --no-register promotes with visible warnings; --no-register combined with an existing register is refused as a contradiction. Follow-up security review (round 3) in progress. Close when it confirms the fix and #2/#4 merge.
