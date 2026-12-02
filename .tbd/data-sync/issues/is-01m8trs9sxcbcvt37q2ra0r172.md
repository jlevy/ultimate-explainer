---
type: is
id: is-01m8trs9sxcbcvt37q2ra0r172
title: "Pilot 3: sources and Lean source map for the fresh-sign slice"
kind: task
status: in_progress
priority: 2
version: 3
delegate: claude-code@vm
labels: []
dependencies:
  - type: blocks
    target: is-01m8trsa41ysn2fvd4nq03h1dn
parent_id: is-01m8tqgpnap06rm12m18en2vr2
hold: null
hold_until: null
created_at: 2026-12-02T06:59:00.029Z
updated_at: 2026-12-02T06:59:51.534Z
started_at: 2026-12-02T06:59:51.534Z
---
Slice = Paper 1 claim-audit group one-use-ciphertext (explainer section #the-fresh-sign-family-is-a-one-time-pad, lines 490-560; upstream papers/paper1/sections/03-coupled-encryption.tex L404-L640; appendices.tex L90-L95 naming three Lean declarations: NativeSignSampler.ciphertextDistribution_eq, NativeSignPrivacy.ciphertext_guess_probability, NativeRecovery.uniformSeed_recovery). Write work/sources.yaml with checksums (PDF, TeX section, three Lean files, CI run 46356695423, replay script, Shannon with both URLs linked same-work). Normalized excerpt to attic with source comments. Verify page locators with pdftotext (expect '7/9' and '21 of the 27'). Source map with fully qualified names, line checks (L383, L105, L217) and exact statements. Inspect the upstream CI run; do NOT build Lean - record chk-lean-build not-run and a private check-blocked clarification.
