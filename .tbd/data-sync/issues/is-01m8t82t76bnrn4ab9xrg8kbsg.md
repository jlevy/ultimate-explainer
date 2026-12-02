---
type: is
id: is-01m8t82t76bnrn4ab9xrg8kbsg
title: "Layer 4: clean Codex and Claude Code installs, both pilots, acceptance matrix, v0.1.0 release notes"
kind: feature
status: in_progress
priority: 2
version: 15
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
child_order_hints:
  - is-01m8tr1m2ebjhr2dh4dhm6txd7
  - is-01m8tr1mbs8by60h2a0p9k7wqj
  - is-01m8tr1mn8fhzye066dkg1rg87
  - is-01m8tr249x6x4n1d6hd7cxfex5
  - is-01m8tr24msdgd8btejs40am2ze
  - is-01m8tr24xzxbxhh460y85s2jdb
  - is-01m8tr256x2m1438yzsq2y2ywt
  - is-01m8tr2sgsxn8trxpwvgte1dcd
  - is-01m8tr2sv4dqn57xkhwp7141rb
  - is-01m8tr2t5yzrbwjwtc1ssdncfk
  - is-01m8tr90b5dx7dey4q14mq25h0
hold: null
hold_until: null
created_at: 2026-12-02T02:07:05.958Z
updated_at: 2026-12-02T06:50:06.053Z
started_at: 2026-12-02T06:36:54.989Z
---
Install the exact commit into clean Codex and Claude Code projects outside the checkout; discover and invoke; narrow recipe without KPress; nearby request routed to a smaller skill. Pilot 1: complete Paper 1 rebuild. Pilot 2: PDF-first methods/engineering explainer from another domain. Record sources, commands, checks, limits, edition IDs, tested pins. Complete the plan's acceptance matrix. Prepare v0.1.0 notes; tag only with authorization.

## Notes

Branch claude/ue-release, PR jlevy/ultimate-explainer#5 (stack layer 4). CI green on 3.12/3.13 (not 3.11). Review D published 2026-12-02 at head 769885e: https://github.com/jlevy/ultimate-explainer/pull/5#pullrequestreview-6145986430 - verdict 'partially delivers'. 12 findings, 2 blockers. The PR delivers only the host-install subset; Pilot 1, Pilot 2, the acceptance matrix and the release notes are all absent, and the recorded host checks ran against unreachable commit e57871b whose bundle digest does not match the head. Findings tracked as: ue-p8pu (D1), ue-ckca (D4), ue-lnox (D3/D5/D6), ue-9tru (Pilot 1), ue-3dtu (Pilot 2), ue-l809 (acceptance matrix), ue-t0e5 (release notes), ue-jbaj (D7, deferred - needs upstream plan update), ue-aoy4 (D10), ue-sorb (D8), ue-iknz (D11). Dispositions still owed.
