---
type: is
id: is-01m8trsadezsrqswxf1cryvgtk
title: "Pilot 3: convert the full legacy glossary to Glossary/v1 and record what is lost"
kind: task
status: closed
priority: 2
version: 5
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
review: null
created_at: 2026-12-02T06:59:00.653Z
updated_at: 2026-12-02T07:33:16.091Z
started_at: 2026-12-02T06:59:52.246Z
closed_at: 2026-12-02T07:33:16.091Z
close_reason: "Pilot P4 done except one step: all 93 terms converted to Glossary/v1 with label/definition/detail/group/related/synonyms identical on 93/93; 6 joint entries carry temporary recorded exceptions (ue-216d); all 49 Paper 1 and 14 Paper 2 anchors survive; losses recorded in work/glossary-conversion-p1fs.md. The heading-hidden definition review was NOT run because it needs an independent fresh-context reviewer; it moves to P6 (ue-ur55), which runs the independent passes."
resolution: null
duplicate_of: null
---
One-way conversion of thinking's 93-term glossary.yaml to the skill's Glossary/v1 (a trial converter got 87/93 passing; the 6 joint entries - kernel-and-image, exact-and-coexact, lossiness-and-kernel-ambiguity, commitment-binding-and-hiding, residual-and-closest-point-gap, worst-case-and-average-case - fail expected_bold). Commit as work/glossary.yaml with temporary recorded exceptions on the 6 joint entries so all 49 explainer anchors survive. Map thinking's displayed 'aliases' to the skill's 'synonyms' (the skill's 'aliases' are hidden). Record every lost field (scope, see_in_paper, see_in_paper2, defined_terms, checked_on). Upgrade the 6 slice terms to TeX line-range locators and have a fresh-context reviewer read each definition with the heading hidden.
