---
type: is
id: is-01m8v1henkf9jjfxn9ans8v2aa
title: "N6: the deep-link retry can accept a target that lands wrong only on a cold first load"
kind: bug
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T09:32:00.050Z
updated_at: 2026-12-02T09:32:00.050Z
---
Round-3 review of G-P7-1 (ue-peg1): the retry cannot hide a broken anchor (missing, display:none and covered targets are all still reported), but because the second landing is a same-document scroll after fonts are ready, a cold-first-load-only failure passes silently. Fix: report a first-landing failure as a WARNING even when the retry succeeds.
