---
type: is
id: is-01m8v1he04j8an8bmmms1weka1
title: "N4 (regression): a snapshot is dropped when each of its words appears somewhere in the records"
kind: bug
status: closed
priority: 2
version: 3
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
review: null
created_at: 2026-12-02T09:31:59.363Z
updated_at: 2026-12-02T18:20:29.689Z
closed_at: 2026-12-02T18:20:29.689Z
close_reason: "Fixed in layer 2, merged to main as 6f4ff45 via #2. Seeded tests failed before the fix; confirmed by the round-4 security review and by coordinator probes with a valid register."
resolution: null
duplicate_of: null
---
Round-3 review, case SN1: 'snapshot: API guide draft 2' with the explainer printing 'API guide draft 2' is promoted; ad9b3fc caught it. records.py:1028-1034 and 892-904 drop a snapshot when every word is found somewhere in the public text. Fix: keep the whole snapshot as a needle unless the ENTIRE string is an ID or revision (or a compound made only of IDs, SHAs and file locators). Use the per-word analysis only to ADD needles, never to drop one.

## Notes

Round-4 fix pushed: layer 2 b6bc2c3 (PR #2), layer 3 85ecdea (PR #4), merged up to 666b847 (PR #5); 326 passed, 2 skipped. Coordinator re-ran the reviewer's harness on the merged head: R1, P1, P2, P3, P4, SN1 and A are each refused, with the leaked text named in every published file (P1 including the PDF). False positives: demo, live pilot and committed public evidence all scan clean; the pilot register needed no quotes: entry. Round-4 security review in progress. Close when it confirms the fix and #2/#4 merge.
