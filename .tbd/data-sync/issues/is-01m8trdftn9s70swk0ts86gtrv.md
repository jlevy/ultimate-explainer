---
type: is
id: is-01m8trdftn9s70swk0ts86gtrv
title: "records.py promote: empty checks pass, not_run does not block, and a cross-filesystem move empties the edition"
kind: bug
status: closed
priority: 2
version: 4
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
review: null
created_at: 2026-12-02T06:52:32.980Z
updated_at: 2026-12-02T18:20:28.140Z
started_at: 2026-12-02T06:59:49.398Z
closed_at: 2026-12-02T18:20:28.140Z
close_reason: "Fixed in layer 2, merged to main as 6f4ff45 via #2. Seeded tests failed before the fix; confirmed by the round-4 security review and by coordinator probes with a valid register."
resolution: null
duplicate_of: null
---
Disposition audit, finding E4 (records.py:506-537). Three defects in the standalone promote, which build.py:16 tells users to run:

1. checks: [] counts as 'every recorded check passed' - the 'bad' list is empty, so it promotes (probe R6). Verified in code.
2. not_run does not block. With pdftotext missing, an unscanned PDF was promoted with exit 0. check.py blocks this case; the standalone records.py promote does not, so the two promote paths disagree.
3. The edition is renamed to .previous BEFORE staging is moved into place. If staging is on another filesystem, the second rename fails with [Errno 18] EXDEV and the edition path is left EMPTY - directly contradicting the 'kept the last complete edition' guarantee that test_failed_rebuild_keeps_last_edition is meant to protect.

Fix: require a non-empty check list, block on not_run in promote itself (not only in check.py), and stage into a sibling of the edition path so the swap is a same-filesystem rename, or copy-then-swap with rollback on failure.

## Notes

Fixed on claude/ue-contracts, pushed as fast-forward b37b665..8ad7dbf (PR #2), each fix with a seeded test that failed before it. Coordinator re-ran all four CI gates on the pushed head (check_bundle 7/0, reviewed-copy 20/0, lint clean, pytest 176 passed 2 skipped) and independently probed the scan. Close on merge of #2.
