---
type: is
id: is-01m8ttqzxn6686c70x8bz1p52j
title: Manifest contract gaps exposed by a real run
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8tqgpnap06rm12m18en2vr2
created_at: 2026-12-02T07:33:14.293Z
updated_at: 2026-12-02T07:33:14.293Z
---
Pilot gaps found running the skill on real records:
- G-P1-1: records.py check on a work/ dir holding only manifest.yaml (the natural first state of a run, P1 skeleton) fails with 'no record files found' BEFORE check_manifest runs. Count manifest.yaml as a record file, or run check_manifest first.
- G-P2-1: a check-blocked clarification cannot name a manifest check (e.g. p1fs-chk-lean-build) - 'unknown record or gate' - because manifest IDs are outside the cross-record ID space. Exactly the case the clarification recipe is for (a blocked check). Resolve clarification refs against manifest check/artifact IDs too.
- G-P4-5: artifact 'public: true' means 'inside the edition bundle', so promote fails 7 artifacts that are publicly COMMITTED records (work/*.yaml in a public repo) rather than edition files. Add a published_in (edition|repository|none) field, or split the meaning.
- G-P1-2: manifest tools carry only name/version, so a pinned-but-unused tool (kpress, before any edition is built) is indistinguishable from a used one. Add used_by or a note.
Seeded tests for each.
