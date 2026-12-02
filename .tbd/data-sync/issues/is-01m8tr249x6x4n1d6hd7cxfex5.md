---
type: is
id: is-01m8tr249x6x4n1d6hd7cxfex5
title: "Pilot 1: complete Paper 1 rebuild"
kind: feature
status: open
priority: 1
version: 2
labels: []
dependencies: []
parent_id: is-01m8t82t76bnrn4ab9xrg8kbsg
created_at: 2026-12-02T06:46:20.733Z
updated_at: 2026-12-02T08:47:06.127Z
---
Review D (PR #5) confirmed absent: git ls-files pilots/ lists only host-checks/, and the only Paper 1 material in the repo is layer 2's hermetic tests/fixtures/paper1-slice. The PR title claims both pilots were run; neither was.

Required by handoff and bead ue-vmnu: a complete Paper 1 rebuild through the skill, recording sources, commands, checks, limits, and edition IDs. The Paper 1 publication in jlevy/thinking is the intended adopter example. This overlaps with ue-yicw (the live homotopical-encryption pilot); decide whether Pilot 1 IS that live run or a separate frozen record before starting, so the work is not done twice.

## Notes

Progress: pilots/paper1-live/ (55361d5 on claude/ue-release) records a live VERTICAL SLICE of Paper 1 (the fresh-sign / one-time-pad claim group), P1-P7, end to end through records, independent reviews and a promoted edition. It is NOT the complete Paper 1 rebuild this bead requires; the README says so. Remaining: extend to all 20 Paper 1 claim groups (ue-cg8y), and ideally rerun with the fixed skill once the security fixes (ue-ps8n etc.) land.
