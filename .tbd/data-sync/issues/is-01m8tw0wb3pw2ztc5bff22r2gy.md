---
type: is
id: is-01m8tw0wb3pw2ztc5bff22r2gy
title: "Dedicated security review of the private-data protection path (#2, #4)"
kind: task
status: in_progress
priority: 1
version: 4
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
created_at: 2026-12-02T07:55:34.114Z
updated_at: 2026-12-02T09:32:00.821Z
started_at: 2026-12-02T07:55:34.493Z
---
Required by pr-review-requirements: standard before #2 and #4 can merge: they are the private-data protection path (clarification register text and IDs must never reach a public edition). Covers records.py scan_private/promote/swap_in and check.py private_scan/exempt_renderer_assets plus build.py's register and static guards, at layer-4 head ad9b3fc, which contains all fixes.

## Notes

Round 3 (follow-up) at 18c8ed9: verdict NO. N1 blocker regression from the S2 false-positive design (record files vouch for register text, including the published faq.yaml); reproduced by the coordinator. Fixed and confirmed: S3, S4, S9; S1 for promotion (N2 residual); S6 (N2 residual); S2 in the matcher, defeated by N1. Partial: S5 (N3 race), S10. Open as follow-ups: S7, S8. The KPress exemption and build-side guards are still sound. Round-4 fixes in progress.
