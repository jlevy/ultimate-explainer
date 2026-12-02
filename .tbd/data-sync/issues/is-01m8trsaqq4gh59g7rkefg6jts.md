---
type: is
id: is-01m8trsaqq4gh59g7rkefg6jts
title: "Pilot 3: slice crosswalk to TeX, Lean, and replay data"
kind: task
status: in_progress
priority: 2
version: 3
delegate: claude-code@vm
labels: []
dependencies:
  - type: blocks
    target: is-01m8trsb2j1kx5vzdsdcz7y78p
parent_id: is-01m8tqgpnap06rm12m18en2vr2
hold: null
hold_until: null
created_at: 2026-12-02T06:59:00.983Z
updated_at: 2026-12-02T07:34:30.225Z
started_at: 2026-12-02T07:34:30.225Z
---
Crosswalk links: TeX L584-L600 to NativeSignSampler.ciphertextDistribution_eq (explicit via Appendix L93, with recorded scope_difference); explainer #the-fresh-sign-family-is-a-one-time-pad to figures/data/paper1-checks.json scalar_box (reproduces); TeX to ciphertext_guess_probability. Run records.py check to exercise the imports-versus-proof-depends-on rules.
