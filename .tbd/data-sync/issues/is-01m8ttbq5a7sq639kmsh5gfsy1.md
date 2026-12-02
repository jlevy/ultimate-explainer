---
type: is
id: is-01m8ttbq5a7sq639kmsh5gfsy1
title: Fail-closed private scan blocks promotion of every real KPress edition (renderer fonts are not_run)
kind: bug
status: closed
priority: 1
version: 4
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
review: null
created_at: 2026-12-02T07:26:32.105Z
updated_at: 2026-12-02T18:26:22.799Z
started_at: 2026-12-02T07:34:30.859Z
closed_at: 2026-12-02T18:26:22.799Z
close_reason: "Fixed across layers 2 and 3, merged to main via #2 (6f4ff45) and #4 (9034fe5). Seeded tests failed before each fix; confirmed by the round-4 security review (YES-WITH-FOLLOWUPS) and by coordinator probes."
resolution: null
duplicate_of: null
---
Found by the layer-2 writer while implementing ue-ryid/ue-asuv. The fixed scan_private records every file it cannot read as UTF-8 text as not_run (contract point 7: no file may be skipped silently), and not_run blocks promotion in both records.promote and check.py --promote. A real KPress edition ships renderer assets under _kpress/, including ~23 fonts/*.woff2 that are binary. Built in scratch with the fixed records.py, the layer-3 demo edition produced errors [] (so no false positives) but 23 not_run entries, one per woff2 font. Result: whenever a clarification register or a sentinel exists, NO real edition can be promoted.

This was not caught because test_editions.py has no test that promotes a real edition successfully. Add one.

Exempting files from the private scan is a security-relevant choice that crosses layers 2 and 3, so the exemption must be narrow and verifiable. Candidate fixes: (a) exclude only _kpress/ files whose bytes hash-match the installed kpress package's own shipped assets, since those are renderer-owned and contain no run data; (b) exclude files build.py itself recorded in build.json as renderer assets; (c) treat known font formats, identified by magic bytes, as warnings rather than not_run. (a) is the strictest, because content the run produced can never match a hash of the renderer's files. The layer-3 writer has been asked to propose and justify one. Blocks merging #2/#4 in a usable state: a fail-closed scan that can never pass is not a fix.

## Notes

FIXED on claude/ue-editions (PR #4): 3f32957 (exemption), 3250782 (docs), e6f4765 (promotion guidance). check.py exempts a _kpress/ file from not_run ONLY when it is unreadable as text, is not reached through a symlink, its sha256 equals a file the installed kpress distribution ships (from importlib.metadata RECORD, with the file's own bytes re-hashed against its RECORD entry), AND installed == build.json-recorded == pinned 0.3.13. Anything else stays not_run with the reason appended. Text files are always scanned. 13 seeded tests (altered font, foreign file, symlink, 4 version-mismatch modes, text leak under _kpress/, a real register edition promoting). The writer disabled each guard in turn and confirmed each breaks its test.
DESIGN DECISION ACCEPTED: check.py now calls records.promote(..., work=None), because records.promote's own rescan has no exemption and would block every real edition. Promotion is gated by check.py's scan in the same call, which is a superset (work + sentinels + exemption + PDF rule). Trade-off: no second scan right before the copy, which did not close the time-of-check gap anyway.
Coordinator-verified on the real demo built with --pdf and a register plus sentinel in scope: standalone records.py promote exits 1 and refuses (24 not-run lines); check.py --promote exits 0 and promotes. The docs pointed users to the standalone path, so e6f4765 redirects them. Close on merge of #4.
