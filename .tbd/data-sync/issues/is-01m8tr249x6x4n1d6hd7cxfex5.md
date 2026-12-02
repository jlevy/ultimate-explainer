---
type: is
id: is-01m8tr249x6x4n1d6hd7cxfex5
title: "Pilot 1: complete Paper 1 rebuild"
kind: feature
status: open
priority: 1
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82t76bnrn4ab9xrg8kbsg
created_at: 2026-12-02T06:46:20.733Z
updated_at: 2026-12-02T06:46:20.733Z
---
Review D (PR #5) confirmed absent: git ls-files pilots/ lists only host-checks/, and the only Paper 1 material in the repo is layer 2's hermetic tests/fixtures/paper1-slice. The PR title claims both pilots were run; neither was.

Required by handoff and bead ue-vmnu: a complete Paper 1 rebuild through the skill, recording sources, commands, checks, limits, and edition IDs. The Paper 1 publication in jlevy/thinking is the intended adopter example. This overlaps with ue-yicw (the live homotopical-encryption pilot); decide whether Pilot 1 IS that live run or a separate frozen record before starting, so the work is not done twice.
