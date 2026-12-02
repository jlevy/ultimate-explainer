---
type: is
id: is-01m8tw0wb3pw2ztc5bff22r2gy
title: "Dedicated security review of the private-data protection path (#2, #4)"
kind: task
status: in_progress
priority: 1
version: 3
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
created_at: 2026-12-02T07:55:34.114Z
updated_at: 2026-12-02T08:20:28.407Z
started_at: 2026-12-02T07:55:34.493Z
---
Required by pr-review-requirements: standard before #2 and #4 can merge: they are the private-data protection path (clarification register text and IDs must never reach a public edition). Covers records.py scan_private/promote/swap_in and check.py private_scan/exempt_renderer_assets plus build.py's register and static guards, at layer-4 head ad9b3fc, which contains all fixes.

## Notes

Security review DONE at ad9b3fc. Verdict NO: a documented command silently promotes completely unscanned output (S1, the E1 class). Reviewer: YES-WITH-FOLLOWUPS after S1. COORDINATOR DECISION: S1 through S4 must be fixed before #2/#4 merge, because each is a demonstrated leak of private text with exit 0. S5-S10 are follow-ups. Confirmed complete: C2, ue-lfr0 (linked _kpress, shipped bytes outside _kpress, and _KPRESS case tricks all stay not run), E4 for promotion. Probe harness preserved at /tmp/claude-0/secreview/ (scratchpad; may be cleared).
