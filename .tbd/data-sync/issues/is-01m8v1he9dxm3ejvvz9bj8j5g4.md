---
type: is
id: is-01m8v1he9dxm3ejvvz9bj8j5g4
title: "N5: the promote exempt hook is unconstrained from Python"
kind: bug
status: open
priority: 3
version: 2
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T09:31:59.660Z
updated_at: 2026-12-02T10:13:10.038Z
---
Round-3 review: records.promote(staging_with_Q, ..., exempt=lambda s, r: r.errors.clear()) promotes. check.py's own hook is safe, and the hook is unreachable from the command line, but the API makes it easy to clear errors. Fix: the hook returns the not-run entries it vouches for, and promote removes only those, and only under _kpress/; it can never touch errors.

## Notes

Round-4 fix pushed: layer 2 b6bc2c3 (PR #2), layer 3 85ecdea (PR #4), merged up to 666b847 (PR #5); 326 passed, 2 skipped. Coordinator re-ran the reviewer's harness on the merged head: R1, P1, P2, P3, P4, SN1 and A are each refused, with the leaked text named in every published file (P1 including the PDF). False positives: demo, live pilot and committed public evidence all scan clean; the pilot register needed no quotes: entry. Round-4 security review in progress. Close when it confirms the fix and #2/#4 merge.
