---
type: is
id: is-01m8txedeh7q9my9cfp5rc63kz
title: "S5: promotion copies symlinks and re-reads staging after the scan, so published bytes can differ from scanned bytes"
kind: bug
status: closed
priority: 2
version: 6
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
review: null
created_at: 2026-12-02T08:20:26.193Z
updated_at: 2026-12-02T18:26:22.311Z
started_at: 2026-12-02T08:20:43.436Z
closed_at: 2026-12-02T18:26:22.311Z
close_reason: "Fixed across layers 2 and 3, merged to main via #2 (6f4ff45) and #4 (9034fe5). Seeded tests failed before each fix; confirmed by the round-4 security review (YES-WITH-FOLLOWUPS) and by coordinator probes."
resolution: null
duplicate_of: null
---
Security review S5 (check.py:622-642, records.py:590). (symlink) staging/notes.txt links to ../shared/notes.txt, clean beside staging; beside the edition the same relative target holds private text. copytree(symlinks=True) copies the LINK, so the edition serves bytes that were never scanned: exit 0. (race) a file written into staging during check.py's ~7 s of browser checks, after the scan, is promoted unscanned. build.py refuses an existing output folder, so a parallel rebuild cannot race it; exposure needs a concurrent writer or a link. Fix: copy staging to .incoming with symlinks=False (dereference), then run the scan and digest checks ON THE COPY, then rename. This also resolves ue-ey5c (two diverging scan paths): records.promote takes a scan callback that check.py supplies with its renderer-asset exemption.

## Notes

N3 race fixed in round 4 (4e4287c, af071be): promote copies staging to .<edition>.incoming, then scans and verifies THAT copy (digests via check.py's verify hook), then renames. The writer's race probe (30,000 files, private file injected at 1.0 s and 2.0 s) is never published. This also closes ue-ey5c. Close when round 4 confirms.
