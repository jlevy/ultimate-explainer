---
type: is
id: is-01m8v4hrcq8ny1beb13preyksw
title: In-process exempt hook can vouch for any _kpress/ binary
kind: bug
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T10:24:35.735Z
updated_at: 2026-12-02T10:24:35.735Z
---
Round-4 review, F5 (API only). A hook that vouches for every entry let a gzip of private text under _kpress/ promote. check.py's own hook refuses the same file, the error-clearing attack now makes the hook fail (blocking promotion), and entries outside _kpress/ are never cleared. Fix: promote itself verifies that each vouched entry's bytes match the installed KPress RECORD, so a lax hook cannot widen the exemption.
