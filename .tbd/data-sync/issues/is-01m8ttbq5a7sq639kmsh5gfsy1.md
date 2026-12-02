---
type: is
id: is-01m8ttbq5a7sq639kmsh5gfsy1
title: Fail-closed private scan blocks promotion of every real KPress edition (renderer fonts are not_run)
kind: bug
status: in_progress
priority: 1
version: 2
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
created_at: 2026-12-02T07:26:32.105Z
updated_at: 2026-12-02T07:34:30.859Z
started_at: 2026-12-02T07:34:30.859Z
---
Found by the layer-2 writer while implementing ue-ryid/ue-asuv. The fixed scan_private records every file it cannot read as UTF-8 text as not_run (contract point 7: no file may be skipped silently), and not_run blocks promotion in both records.promote and check.py --promote. A real KPress edition ships renderer assets under _kpress/, including ~23 fonts/*.woff2 that are binary. Built in scratch with the fixed records.py, the layer-3 demo edition produced errors [] (so no false positives) but 23 not_run entries, one per woff2 font. Result: whenever a clarification register or a sentinel exists, NO real edition can be promoted.

This was not caught because test_editions.py has no test that promotes a real edition successfully. Add one.

Exempting files from the private scan is a security-relevant choice that crosses layers 2 and 3, so the exemption must be narrow and verifiable. Candidate fixes: (a) exclude only _kpress/ files whose bytes hash-match the installed kpress package's own shipped assets, since those are renderer-owned and contain no run data; (b) exclude files build.py itself recorded in build.json as renderer assets; (c) treat known font formats, identified by magic bytes, as warnings rather than not_run. (a) is the strictest, because content the run produced can never match a hash of the renderer's files. The layer-3 writer has been asked to propose and justify one. Blocks merging #2/#4 in a usable state: a fail-closed scan that can never pass is not a fix.
