---
type: is
id: is-01m8w320mh3jb7370qt49wgevy
title: Revise the pinned plan's acceptance wording so manual quality review is not framed as seeded tests
kind: task
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T19:17:45.745Z
updated_at: 2026-12-02T19:17:45.745Z
---
Owner direction (2026-12-02): remove from the plan the concepts that describe quality evaluation as if it were fixtures, unit tests or regression tests ('Seed three independent failures in one draft', 'A seeded flat outline ... produce a located finding', 'Seed a correct worked example and an overbroad general claim', and similar). They cause confusion. The pinned plan lives in jlevy/thinking (docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md, Testing Strategy, L1028-L1053 at pin 72f1747). This session has READ-ONLY access there, so it needs the owner or push authorization. Rewrite each judgment-based gate as a manual review case evidenced by the runbook (ue-nikl). Keep deterministic gates as automated tests that are end to end, fast and crisp. Batch with ue-w7a8, ue-ug8s and ue-jbaj into one reviewed plan revision, then update the pin in tests/tools/reviewed_copy.py if any skill text changes.
