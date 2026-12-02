---
type: is
id: is-01m8trdzdf33dtcn78bet8wn25
title: Cross-record reference checks skip silently when their index file is absent
kind: bug
status: in_progress
priority: 2
version: 2
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
created_at: 2026-12-02T06:52:48.942Z
updated_at: 2026-12-02T06:59:49.689Z
started_at: 2026-12-02T06:59:49.689Z
---
Disposition audit, finding E5 (records.py:278,314,323,327,336,399,402). Reference-integrity checks that pass vacuously:

- Every source_id check is skipped when sources.yaml is absent. Probe R1: claims and a citation check citing two unknown sources pass with exit 0.
- sources[].relationships[].source_id is never checked. Probe R2: superseded-by: s-GHOST passes.
- Glossary and FAQ 'group' are unchecked when no groups map exists. Probe R3: a group typo passes.
- recipes[].reused is never checked.

Gate 2 is the one acceptance gate marked fully satisfied, because each named defect is seeded and caught. But those seeds all assume the index files exist. A run that omits sources.yaml turns every source reference check into a no-op. Fix: a reference to an index that is absent is an error (or at minimum not_run), and check the two unchecked reference classes.
