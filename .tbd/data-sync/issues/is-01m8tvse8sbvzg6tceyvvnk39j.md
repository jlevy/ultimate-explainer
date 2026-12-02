---
type: is
id: is-01m8tvse8sbvzg6tceyvvnk39j
title: "Two private-scan code paths diverge: records.py has no renderer-asset exemption"
kind: task
status: closed
priority: 3
version: 3
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
review: null
created_at: 2026-12-02T07:51:30.328Z
updated_at: 2026-12-02T18:26:22.514Z
closed_at: 2026-12-02T18:26:22.513Z
close_reason: "Fixed across layers 2 and 3, merged to main via #2 (6f4ff45) and #4 (9034fe5). Seeded tests failed before each fix; confirmed by the round-4 security review (YES-WITH-FOLLOWUPS) and by coordinator probes."
resolution: null
duplicate_of: null
---
Follow-up from ue-lfr0. The renderer-asset exemption lives only in check.py, and records.promote no longer rescans with the work directory when called from check.py. So there are now two promotion paths with different scan behavior: check.py --promote (gated, exempts verified KPress files) and standalone records.py promote (fails closed on any KPress edition with a register in scope). The docs now direct users to check.py (e6f4765), but two scan implementations that can drift are a maintenance risk in security-relevant code. Long-term fix: one scan with an exemption hook in records.scan_private, which check.py supplies; or have records.py promote refuse outright, with a message naming check.py, when the staging dir contains _kpress/. Not urgent: both paths fail closed today.

## Notes

Resolved by the round-4 N3/N5 redesign: check.py now promotes through records.promote, with a constrained exempt hook (vouches only for _kpress/ not-run entries) and a verify hook, so there is one scan path, run on the copy being published. Close when round 4 confirms.
