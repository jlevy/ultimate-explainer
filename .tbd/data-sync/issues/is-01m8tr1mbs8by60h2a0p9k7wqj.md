---
type: is
id: is-01m8tr1mbs8by60h2a0p9k7wqj
title: Host-check evidence is summarized, not re-inspectable, and one claim is false
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82t76bnrn4ab9xrg8kbsg
created_at: 2026-12-02T06:46:04.409Z
updated_at: 2026-12-02T06:46:04.409Z
---
Review D (PR #5). The ten files under pilots/host-checks/ are summaries produced by an uncommitted harness rather than raw transcripts, and the scratch project /home/user/hosttest no longer exists, so no run can be re-inspected.

Missing from the record for all eight runs: the prompt text, the exact 'claude -p' and 'codex exec' invocations, the install commands as actually run, the output of check_bundle --installed, the model IDs, and any check that KPress or other optional commands were absent.

One claim is false: README.md:27 says 'the hosts' default models were used; the logs record them.' A case-insensitive grep for 'model' across all ten log files matches only README.md itself - no log records a model. Verified independently.

Two logs are truncated mid-text: codex/glossary.txt:3 cuts a command string at '...uses (n) for the sa', and claude-code/glossary.txt:24 ends mid-sentence at '<session-tmp>'.

Spec: handoff L104 (install and command availability are separate checks), L142 (retain the exact commands, checks, limits), L177-181 (keep deterministic checks, model runs, host discovery, and human review separate). Fix: capture raw transcripts and the full invocation set on the rerun, and either substantiate or drop the model claim.
