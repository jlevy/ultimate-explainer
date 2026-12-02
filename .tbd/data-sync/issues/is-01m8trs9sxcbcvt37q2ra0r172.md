---
type: is
id: is-01m8trs9sxcbcvt37q2ra0r172
title: "Pilot 3: sources and Lean source map for the fresh-sign slice"
kind: task
status: closed
priority: 2
version: 4
delegate: claude-code@vm
labels: []
dependencies:
  - type: blocks
    target: is-01m8trsa41ysn2fvd4nq03h1dn
parent_id: is-01m8tqgpnap06rm12m18en2vr2
hold: null
hold_until: null
review: null
created_at: 2026-12-02T06:59:00.029Z
updated_at: 2026-12-02T07:33:15.525Z
started_at: 2026-12-02T06:59:51.534Z
closed_at: 2026-12-02T07:33:15.525Z
close_reason: "Pilot P2 done: 17 sources with checksums, Lean source map with fully qualified names and exact statements, CI run 46356695423 confirmed at eac922d4, Lean build recorded not-run with a private check-blocked clarification. Corrected the scoping pass's locators (3.8 is L581-L656; P1-N05 is L89-95; 7/9 is on p.15 not p.14). Exposed G-P2-1 and G-P2-3."
resolution: null
duplicate_of: null
---
Slice = Paper 1 claim-audit group one-use-ciphertext (explainer section #the-fresh-sign-family-is-a-one-time-pad, lines 490-560; upstream papers/paper1/sections/03-coupled-encryption.tex L404-L640; appendices.tex L90-L95 naming three Lean declarations: NativeSignSampler.ciphertextDistribution_eq, NativeSignPrivacy.ciphertext_guess_probability, NativeRecovery.uniformSeed_recovery). Write work/sources.yaml with checksums (PDF, TeX section, three Lean files, CI run 46356695423, replay script, Shannon with both URLs linked same-work). Normalized excerpt to attic with source comments. Verify page locators with pdftotext (expect '7/9' and '21 of the 27'). Source map with fully qualified names, line checks (L383, L105, L217) and exact statements. Inspect the upstream CI run; do NOT build Lean - record chk-lean-build not-run and a private check-blocked clarification.
