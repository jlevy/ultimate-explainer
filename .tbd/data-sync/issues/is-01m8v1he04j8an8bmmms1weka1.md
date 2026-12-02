---
type: is
id: is-01m8v1he04j8an8bmmms1weka1
title: "N4 (regression): a snapshot is dropped when each of its words appears somewhere in the records"
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T09:31:59.363Z
updated_at: 2026-12-02T09:31:59.363Z
---
Round-3 review, case SN1: 'snapshot: API guide draft 2' with the explainer printing 'API guide draft 2' is promoted; ad9b3fc caught it. records.py:1028-1034 and 892-904 drop a snapshot when every word is found somewhere in the public text. Fix: keep the whole snapshot as a needle unless the ENTIRE string is an ID or revision (or a compound made only of IDs, SHAs and file locators). Use the per-word analysis only to ADD needles, never to drop one.
