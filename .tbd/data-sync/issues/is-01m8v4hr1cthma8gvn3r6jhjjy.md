---
type: is
id: is-01m8v4hr1cthma8gvn3r6jhjjy
title: Unscanned .incoming copy sits world-readable beside the edition, and survives a crash
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T10:24:35.372Z
updated_at: 2026-12-02T10:24:35.372Z
---
Round-4 review, F4 (records.py:697). N3's fix copies staging to .<edition>.incoming BEFORE the scan. The copy is drwxr-xr-x in the edition's parent folder. INC5: SIGKILL promote after the copy and .edition.incoming/zz-private.html remains holding the private question until the next promote removes it. Earlier rounds copied only after a clean scan. INFERRED exposure: a web server or deploy step covering the parent folder could serve it during the scan or after a crash. This is the only round-4 residual with NO warning. Fix: create the copy with mode 0700 (and a umask that keeps files private) until it passes, and remove leftovers at the start of every check.py and records.py promote run.
