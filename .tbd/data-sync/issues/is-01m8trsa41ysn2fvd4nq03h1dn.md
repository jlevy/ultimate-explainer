---
type: is
id: is-01m8trsa41ysn2fvd4nq03h1dn
title: "Pilot 3: atomic claims, exact replay, and per-link citation checks for the slice"
kind: task
status: in_progress
priority: 2
version: 4
delegate: claude-code@vm
labels: []
dependencies:
  - type: blocks
    target: is-01m8trsaqq4gh59g7rkefg6jts
  - type: blocks
    target: is-01m8trsb2j1kx5vzdsdcz7y78p
parent_id: is-01m8tqgpnap06rm12m18en2vr2
hold: null
hold_until: null
created_at: 2026-12-02T06:59:00.352Z
updated_at: 2026-12-02T06:59:51.899Z
started_at: 2026-12-02T06:59:51.898Z
---
Split the bundled audit group into atomic claims with honest status: fresh-sign independence (source-reported, Lean as context); scalar box 7/9 (reproduced, limits 'bounded sampler only'); one-time-pad reading (interpretation, with warrant, depends on independence); guess rate 2^-n under uniform message. Replay with 'python3 -I figures/data/replay-paper1-checks.py' and compare sorted with the committed paper1-checks.json (expect 27 states, 21 optimal guesses). One citation check per evidence link and one navigation check per section link. Validate with softschema and records.py check. Record where the contracts force an overstatement (see G4).
