---
type: is
id: is-01m8tr24xzxbxhh460y85s2jdb
title: Complete the plan's 22-gate acceptance matrix
kind: task
status: in_progress
priority: 1
version: 3
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82t76bnrn4ab9xrg8kbsg
hold: null
hold_until: null
created_at: 2026-12-02T06:46:21.375Z
updated_at: 2026-12-02T19:05:14.756Z
started_at: 2026-12-02T18:38:15.298Z
---
Review D (PR #5) found no acceptance-matrix document anywhere in the repo. Of the gate names searched for, only 'Source fidelity' appears at all, in tests/test_fixtures.py. The matrix is specified at plan L1058-1083 (22 gates) in jlevy/thinking docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md.

Produce the matrix as a maintained document in the repo, each gate marked satisfied / partial / absent with the evidence path and the check that proves it. Per handoff L177-181 keep the evidence classes separate: deterministic checks, model runs, host discovery, and human review. A gate marked satisfied by a test that passes vacuously does not count.

## Notes

DELIVERED: docs/acceptance-matrix.md plus a 26-test guard (tests/test_acceptance_matrix.py) on claude/ue-release at 972d6f6 (PR #5). Assessed at d75f28c: 0 satisfied, 20 partial, 2 absent (13, 21), 0 deferred; v0.1.0 is not ready to tag by the plan's own rule. Gate 2 was downgraded from the earlier 'satisfied': an overstated formally-checked claim backed only by upstream CI passes the checker (ue-6gbf; the pilot reproduced it independently). Every gap has a bead (new: ue-f53v, ue-uepv, ue-dyer, ue-n6mq, ue-pqep). Note: plan lines cited at the PINNED 72f1747 (L1028-L1053); older beads use the local 31334f0 numbering (L1058-L1083); the text is identical. Close when #5 merges.
