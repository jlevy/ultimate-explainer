---
type: is
id: is-01m8tr2sgsxn8trxpwvgte1dcd
title: Nothing checks pilots/, so a stale recorded digest cannot be caught
kind: task
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82t76bnrn4ab9xrg8kbsg
created_at: 2026-12-02T06:46:42.457Z
updated_at: 2026-12-02T06:46:42.457Z
---
Review D (PR #5), finding D10. Independently verified: grep for 'pilots' across tests/, devtools/, .github/, Makefile, and lefthook.yml returns zero hits, and devtools/lint.py's DOC_PATHS excludes the directory. Nothing lints or tests the recorded pilot evidence.

A check comparing the digest recorded in pilots/host-checks/README.md against the digest of the bundle at HEAD would have caught ue-p8pu (the unreachable pin and digest mismatch) automatically. Add that check, and add pilots/ to the documentation lint paths so its Markdown and relative links are verified like the rest of the repo - which would also have caught the broken note.md links in ue-xxxx (codex/glossary-output.md).
