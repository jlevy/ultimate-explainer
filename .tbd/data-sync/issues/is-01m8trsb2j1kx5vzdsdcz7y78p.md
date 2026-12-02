---
type: is
id: is-01m8trsb2j1kx5vzdsdcz7y78p
title: "Pilot 3: adversarial review, findings, private clarifications, and FAQ for the slice"
kind: task
status: in_progress
priority: 2
version: 4
delegate: claude-code@vm
labels: []
dependencies:
  - type: blocks
    target: is-01m8trsbc8eqsdw0bmvm3t29zq
parent_id: is-01m8tqgpnap06rm12m18en2vr2
hold: null
hold_until: null
created_at: 2026-12-02T06:59:01.329Z
updated_at: 2026-12-02T07:42:03.103Z
started_at: 2026-12-02T07:34:30.524Z
---
Independent fresh-context newcomer pass and correctness pass over explainer lines 490-560, each given the claims and evidence BEFORE the writer's verdict; a citation audit over the slice's checks. work/findings.yaml (import the critical-review row 'One bare ciphertext leaves all messages equally likely' with pass: technical). Private attic/he/clarifications.md: the Lean-build check-blocked item, the ten 'Paper 2 §, §.' degenerate locators, and a sentinel. work/faq.yaml with 3-4 mixed-status entries (ciphertext-only leakage answered; key reuse answered from L582-L640; post-quantum security incomplete with outstanding). Assemble a combined check dir and run records.py check on it.

## Notes

Newcomer pass DONE: /home/user/ue-pilot/evidence/reviews/newcomer-p1fs.md. 17 findings N1-N17 on explainer L490-559: 1 blocks understanding (N13, the transport passage uses 'transport', 'special profile' and 'fresh target key', none defined), 10 slow, 6 minor. The section is not self-contained (it needs L263, 272-274, 312, 401-428 and 50-61) and never states its scoped result (N15). Paired-read answers: (i) worked example yes after importing M_B from L312, transport remark no; (ii) result versus assumptions only partly; (iii) the scoped result could be stated only by pulling limits from L1004. Glossary heading-hidden: fresh-sign-profile FAILS (lists ingredients, not the construction); the other 5 pass with precision notes. Skill findings filed separately. Waiting on: the correctness pass (running) and P5 crosswalk (running). Then write findings.yaml, private clarifications, and faq.yaml from both reviews.
