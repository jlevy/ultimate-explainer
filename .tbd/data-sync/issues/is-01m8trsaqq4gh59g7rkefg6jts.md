---
type: is
id: is-01m8trsaqq4gh59g7rkefg6jts
title: "Pilot 3: slice crosswalk to TeX, Lean, and replay data"
kind: task
status: closed
priority: 2
version: 4
delegate: claude-code@vm
labels: []
dependencies:
  - type: blocks
    target: is-01m8trsb2j1kx5vzdsdcz7y78p
parent_id: is-01m8tqgpnap06rm12m18en2vr2
hold: null
hold_until: null
review: null
created_at: 2026-12-02T06:59:00.983Z
updated_at: 2026-12-02T07:54:05.272Z
started_at: 2026-12-02T07:34:30.225Z
closed_at: 2026-12-02T07:54:05.272Z
close_reason: "Pilot P5 done: work/crosswalk.yaml, 17 links (sha256 1c40a933...), valid under softschema and both the pinned and fixed records.py. All 6 claims that cite Lean or replay evidence are linked; 3 claims that cite only TeX/PDF/Shannon are unlinked with stated reasons. Declined a tempting false proof dependency after grep showed the declaration is never named in the importing module. Deterministic-versus-randomized settled: randomized_guess_probability formalizes TeX L595-L597 in full; the deterministic theorem P1-N05 cites is a partial explicit link. Not done (outside the write set): the readable crosswalk table, which has no generator (ue-kyk4), and adding crosswalk.yaml to the manifest. Gaps filed as ue-qz42, ue-gibt, ue-kyk4."
resolution: null
duplicate_of: null
---
Crosswalk links: TeX L584-L600 to NativeSignSampler.ciphertextDistribution_eq (explicit via Appendix L93, with recorded scope_difference); explainer #the-fresh-sign-family-is-a-one-time-pad to figures/data/paper1-checks.json scalar_box (reproduces); TeX to ciphertext_guess_probability. Run records.py check to exercise the imports-versus-proof-depends-on rules.
