---
type: is
id: is-01m8txec1yg7r48gw6xetckanw
title: "S1 BLOCKER: a missing or misplaced register makes the private scan vacuous, and promotion publishes private text silently"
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
created_at: 2026-12-02T08:20:24.765Z
updated_at: 2026-12-02T08:20:42.189Z
started_at: 2026-12-02T08:20:42.188Z
---
Security review (ue-j0pa), finding S1, reproduced independently by the coordinator at ad9b3fc. If the private register is not where the scan looks, the scan has nothing to search for and reads no file, yet promotion proceeds. promote() drops the scan's warnings, so it is completely silent: '✔︎ promote: 0 errors, 0 warnings', exit 0, private question published.
Repros: (a) records.py promote staging edition --manifest m.yaml WITHOUT --work while the register exists in ./work; (N) --work points at an existing folder with no clarifications.md (it also overrides a correct config 'records'); (E) a config with no 'records' key and no --work.
ROOT CAUSE is contract point 4, written by the coordinator: 'a work dir with no register means nothing is private (no error, no not_run)'. It treats an operator error as a legitimate empty case. This is the E1 class of failure surviving the E1 fix.
Fix: at PROMOTION, no register found is an ERROR unless the operator explicitly opts out (--no-register); require --work or --no-register for standalone records.py promote; promote() refuses an empty needle set unless its caller vouches for it; pass scan warnings through; when --work and the config's records differ, scan both. Probe harness: /tmp/claude-0/secreview/probes/scripts/e2e_cases.py (cases N, E).
