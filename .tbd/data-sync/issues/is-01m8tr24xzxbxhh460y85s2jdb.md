---
type: is
id: is-01m8tr24xzxbxhh460y85s2jdb
title: Complete the plan's 22-gate acceptance matrix
kind: task
status: open
priority: 1
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82t76bnrn4ab9xrg8kbsg
created_at: 2026-12-02T06:46:21.375Z
updated_at: 2026-12-02T06:46:21.375Z
---
Review D (PR #5) found no acceptance-matrix document anywhere in the repo. Of the gate names searched for, only 'Source fidelity' appears at all, in tests/test_fixtures.py. The matrix is specified at plan L1058-1083 (22 gates) in jlevy/thinking docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md.

Produce the matrix as a maintained document in the repo, each gate marked satisfied / partial / absent with the evidence path and the check that proves it. Per handoff L177-181 keep the evidence classes separate: deterministic checks, model runs, host discovery, and human review. A gate marked satisfied by a test that passes vacuously does not count.
