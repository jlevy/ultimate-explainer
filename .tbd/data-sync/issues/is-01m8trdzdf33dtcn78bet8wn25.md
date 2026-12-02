---
type: is
id: is-01m8trdzdf33dtcn78bet8wn25
title: Cross-record reference checks skip silently when their index file is absent
kind: bug
status: closed
priority: 2
version: 5
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
review: null
created_at: 2026-12-02T06:52:48.942Z
updated_at: 2026-12-02T18:20:28.350Z
started_at: 2026-12-02T06:59:49.689Z
closed_at: 2026-12-02T18:20:28.350Z
close_reason: "Fixed in layer 2, merged to main as 6f4ff45 via #2. Seeded tests failed before the fix; confirmed by the round-4 security review and by coordinator probes with a valid register."
resolution: null
duplicate_of: null
---
Disposition audit, finding E5 (records.py:278,314,323,327,336,399,402). Reference-integrity checks that pass vacuously:

- Every source_id check is skipped when sources.yaml is absent. Probe R1: claims and a citation check citing two unknown sources pass with exit 0.
- sources[].relationships[].source_id is never checked. Probe R2: superseded-by: s-GHOST passes.
- Glossary and FAQ 'group' are unchecked when no groups map exists. Probe R3: a group typo passes.
- recipes[].reused is never checked.

Gate 2 is the one acceptance gate marked fully satisfied, because each named defect is seeded and caught. But those seeds all assume the index files exist. A run that omits sources.yaml turns every source reference check into a no-op. Fix: a reference to an index that is absent is an error (or at minimum not_run), and check the two unchecked reference classes.

## Notes

Confirmed on REAL data, not just fixtures: on the live pilot's records, a same-work relationship to a nonexistent source passes the old checker (769885e, exit 0) and is rejected by the fixed checker (8ad7dbf, exit 1, 'unknown source p1fs-src-GHOST'). This was pilot gap G-P4-4; already fixed here. The fixed checker also raises 0 errors on the unmodified pilot records (47 sources, 11 claims, 93 glossary terms), so the stricter rules produce no false positives on genuine data.
