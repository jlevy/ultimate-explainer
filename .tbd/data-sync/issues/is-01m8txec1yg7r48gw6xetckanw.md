---
type: is
id: is-01m8txec1yg7r48gw6xetckanw
title: "S1 BLOCKER: a missing or misplaced register makes the private scan vacuous, and promotion publishes private text silently"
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
created_at: 2026-12-02T08:20:24.765Z
updated_at: 2026-12-02T18:26:20.978Z
started_at: 2026-12-02T08:20:42.188Z
closed_at: 2026-12-02T18:26:20.977Z
close_reason: "Fixed across layers 2 and 3, merged to main via #2 (6f4ff45) and #4 (9034fe5). Seeded tests failed before each fix; confirmed by the round-4 security review (YES-WITH-FOLLOWUPS) and by coordinator probes."
resolution: null
duplicate_of: null
---
Security review (ue-j0pa), finding S1, reproduced independently by the coordinator at ad9b3fc. If the private register is not where the scan looks, the scan has nothing to search for and reads no file, yet promotion proceeds. promote() drops the scan's warnings, so it is completely silent: '✔︎ promote: 0 errors, 0 warnings', exit 0, private question published.
Repros: (a) records.py promote staging edition --manifest m.yaml WITHOUT --work while the register exists in ./work; (N) --work points at an existing folder with no clarifications.md (it also overrides a correct config 'records'); (E) a config with no 'records' key and no --work.
ROOT CAUSE is contract point 4, written by the coordinator: 'a work dir with no register means nothing is private (no error, no not_run)'. It treats an operator error as a legitimate empty case. This is the E1 class of failure surviving the E1 fix.
Fix: at PROMOTION, no register found is an ERROR unless the operator explicitly opts out (--no-register); require --work or --no-register for standalone records.py promote; promote() refuses an empty needle set unless its caller vouches for it; pass scan warnings through; when --work and the config's records differ, scan both. Probe harness: /tmp/claude-0/secreview/probes/scripts/e2e_cases.py (cases N, E).

## Notes

Fixed by the security-fix writer: layer 2 at 2afef41 (PR #2), layer 3 at ec8f26a (PR #4), merged up to 18c8ed9 (PR #5); 293 passed, 2 skipped. Coordinator verified with a VALID register: clean control promotes; S1a exits 2; S1N refused ('no register text was scanned for'); S2A excerpt, S2B changed punctuation, S3F bare email and S3K URL-in-link are each refused with the leaked text named; --no-register promotes with visible warnings; --no-register combined with an existing register is refused as a contradiction. Follow-up security review (round 3) in progress. Close when it confirms the fix and #2/#4 merge.
