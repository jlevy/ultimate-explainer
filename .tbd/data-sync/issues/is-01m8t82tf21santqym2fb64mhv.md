---
type: is
id: is-01m8t82tf21santqym2fb64mhv
title: Coordinate shared renderer gaps with the KPress v0.4.0 effort
kind: task
status: open
priority: 2
version: 2
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T02:07:06.210Z
updated_at: 2026-12-02T06:50:21.482Z
---
Reproduce any renderer gap found in Layer 3/4 against kpress 0.3.13, check open KPress PRs (#93, #96, #97) and the KPress v0.4.0 handoff, and file issues or message the KPress session. Do not make v0.1.0 depend on unreleased KPress features.

## Notes

Gap-list review 2026-12-02: PR #4 lists four KPress renderer gaps to route upstream, but no KPress issue or PR link is recorded anywhere, so this is claimed but unverified. Could not check directly - the jlevy/kpress API returned 403 for this session (repo not attached). Known v0.4.0-dependent items to record as explicit deferrals rather than build: glossary previews (gate 3), preview dismissal (gate 20), native glossary entries.
