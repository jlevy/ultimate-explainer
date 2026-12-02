---
type: is
id: is-01m8trsadezsrqswxf1cryvgtk
title: "Pilot 3: convert the full legacy glossary to Glossary/v1 and record what is lost"
kind: task
status: in_progress
priority: 2
version: 4
delegate: claude-code@vm
labels: []
dependencies:
  - type: blocks
    target: is-01m8trsb2j1kx5vzdsdcz7y78p
  - type: blocks
    target: is-01m8trsbc8eqsdw0bmvm3t29zq
parent_id: is-01m8tqgpnap06rm12m18en2vr2
hold: null
hold_until: null
created_at: 2026-12-02T06:59:00.653Z
updated_at: 2026-12-02T06:59:52.247Z
started_at: 2026-12-02T06:59:52.246Z
---
One-way conversion of thinking's 93-term glossary.yaml to the skill's Glossary/v1 (a trial converter got 87/93 passing; the 6 joint entries - kernel-and-image, exact-and-coexact, lossiness-and-kernel-ambiguity, commitment-binding-and-hiding, residual-and-closest-point-gap, worst-case-and-average-case - fail expected_bold). Commit as work/glossary.yaml with temporary recorded exceptions on the 6 joint entries so all 49 explainer anchors survive. Map thinking's displayed 'aliases' to the skill's 'synonyms' (the skill's 'aliases' are hidden). Record every lost field (scope, see_in_paper, see_in_paper2, defined_terms, checked_on). Upgrade the 6 slice terms to TeX line-range locators and have a fresh-context reviewer read each definition with the heading hidden.
