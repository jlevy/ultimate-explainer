---
type: is
id: is-01m8tr2sv4dqn57xkhwp7141rb
title: Broken relative links and mangled math in codex/glossary-output.md
kind: bug
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82t76bnrn4ab9xrg8kbsg
created_at: 2026-12-02T06:46:42.788Z
updated_at: 2026-12-02T06:46:42.788Z
---
Review D (PR #5), findings D8 and D6. pilots/host-checks/codex/glossary-output.md links to note.md from ten places (lines 3,7,11,15,19,23,27,31,35,39) but the codex/ directory contains no note.md, so all ten links are broken. The Codex note's sha256 was computed during the run but the file was not kept, unlike claude-code/note.md which is present and whose digest matches its log.

The same file's math notation is mangled - '(k)', '(i>k)' where LaTeX was intended - and the recorded command log shows sed patching damaged LaTeX during the run. Either keep the Codex note alongside the output or drop the links, and fix or flag the notation. Fixing ue-xxxx (lint coverage for pilots/) would catch the link class automatically.
