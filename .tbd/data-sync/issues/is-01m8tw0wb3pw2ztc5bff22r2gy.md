---
type: is
id: is-01m8tw0wb3pw2ztc5bff22r2gy
title: "Dedicated security review of the private-data protection path (#2, #4)"
kind: task
status: closed
priority: 1
version: 6
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
review: null
created_at: 2026-12-02T07:55:34.114Z
updated_at: 2026-12-02T18:26:24.049Z
started_at: 2026-12-02T07:55:34.493Z
closed_at: 2026-12-02T18:26:24.049Z
close_reason: "Dedicated security review complete: four rounds on the private-data protection path. Published as reviews F (#2) and G (#4) with complete disposition replies. Final verdict YES-WITH-FOLLOWUPS. Follow-ups tracked: ue-3mfo (S7 PDF layers), ue-uu00 (S8 raster approvals), ue-fabs (S10 encodings), ue-p2s9, ue-dev0, ue-g5jy, ue-i19t, ue-1t06 (round-4 residuals). #2 and #4 merged with user confirmation."
resolution: null
duplicate_of: null
---
Required by pr-review-requirements: standard before #2 and #4 can merge: they are the private-data protection path (clarification register text and IDs must never reach a public edition). Covers records.py scan_private/promote/swap_in and check.py private_scan/exempt_renderer_assets plus build.py's register and static guards, at layer-4 head ad9b3fc, which contains all fixes.

## Notes

Round 4 at 666b847: verdict YES-WITH-FOLLOWUPS. No blocker, no regression, no silent publication path without a deliberate operator act (except F4, a crash leftover with no warning). S1-S6, S9, N1-N5 fixed; S7, S8, S10 open as follow-ups; round-4 residuals filed as ue-p2s9, ue-dev0, ue-g5jy, ue-i19t, ue-1t06. Live pilot: 0 false positives; planted sentinel still caught in html, md and pdf.
