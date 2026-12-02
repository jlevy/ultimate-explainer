---
type: is
id: is-01m8v1henkf9jjfxn9ans8v2aa
title: "N6: the deep-link retry can accept a target that lands wrong only on a cold first load"
kind: bug
status: open
priority: 3
version: 2
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T09:32:00.050Z
updated_at: 2026-12-02T10:13:10.324Z
---
Round-3 review of G-P7-1 (ue-peg1): the retry cannot hide a broken anchor (missing, display:none and covered targets are all still reported), but because the second landing is a same-document scroll after fonts are ready, a cold-first-load-only failure passes silently. Fix: report a first-landing failure as a WARNING even when the retry succeeds.

## Notes

Round-4 fix pushed: layer 2 b6bc2c3 (PR #2), layer 3 85ecdea (PR #4), merged up to 666b847 (PR #5); 326 passed, 2 skipped. Coordinator re-ran the reviewer's harness on the merged head: R1, P1, P2, P3, P4, SN1 and A are each refused, with the leaked text named in every published file (P1 including the PDF). False positives: demo, live pilot and committed public evidence all scan clean; the pilot register needed no quotes: entry. Round-4 security review in progress. Close when it confirms the fix and #2/#4 merge.
