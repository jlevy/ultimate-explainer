---
type: is
id: is-01m8txedeh7q9my9cfp5rc63kz
title: "S5: promotion copies symlinks and re-reads staging after the scan, so published bytes can differ from scanned bytes"
kind: bug
status: in_progress
priority: 2
version: 3
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
created_at: 2026-12-02T08:20:26.193Z
updated_at: 2026-12-02T09:17:24.040Z
started_at: 2026-12-02T08:20:43.436Z
---
Security review S5 (check.py:622-642, records.py:590). (symlink) staging/notes.txt links to ../shared/notes.txt, clean beside staging; beside the edition the same relative target holds private text. copytree(symlinks=True) copies the LINK, so the edition serves bytes that were never scanned: exit 0. (race) a file written into staging during check.py's ~7 s of browser checks, after the scan, is promoted unscanned. build.py refuses an existing output folder, so a parallel rebuild cannot race it; exposure needs a concurrent writer or a link. Fix: copy staging to .incoming with symlinks=False (dereference), then run the scan and digest checks ON THE COPY, then rename. This also resolves ue-ey5c (two diverging scan paths): records.promote takes a scan callback that check.py supplies with its renderer-asset exemption.

## Notes

Symlink part fixed (ed21554 on layer 2): promotion copies with symlinks=False, and the scan judges a link by its target. The concurrent-writer race is NOT fixed; it is documented in the assets README. Keep open for the race; it folds into ue-ey5c (scan the copy being promoted).
