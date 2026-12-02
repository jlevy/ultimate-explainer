---
type: is
id: is-01m8txedrjsk57ytmv8583h2b3
title: "S6: an incomplete scan still exits 0 outside --promote, and unlistable folders are not reported"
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
created_at: 2026-12-02T08:20:26.513Z
updated_at: 2026-12-02T08:20:43.777Z
started_at: 2026-12-02T08:20:43.777Z
---
Security review S6. scan-private on a folder with data.json.gz prints a not-run line and then '✔︎ 0 errors', exit 0. check.py without --promote on an edition with a PNG exits 0. Run as non-root, a mode-000 folder holding private text gives '0 errors, 0 warnings' with NO not-run entry (promotion still fails at copytree). Fix: a distinct non-zero exit code whenever not_run is non-empty; report folders that cannot be listed as not run.
