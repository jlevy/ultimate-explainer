---
type: is
id: is-01m8t82syqvv181ts4hqa7cq27
title: "Layer 3: local editions with KPress 0.3.13, edition checks, Pages staging"
kind: feature
status: closed
priority: 2
version: 6
labels: []
dependencies:
  - type: blocks
    target: is-01m8t82t76bnrn4ab9xrg8kbsg
parent_id: is-01m8t82s6ae31303jnrxfazfb7
child_order_hints:
  - is-01m8trdzzv7w4bymxqaz0189th
  - is-01m8trq1gescbdqbydg9chzpdg
review: null
created_at: 2026-12-02T02:07:05.687Z
updated_at: 2026-12-02T18:26:20.577Z
closed_at: 2026-12-02T18:26:20.577Z
close_reason: Layer 3 merged to main as 9034fe5 via jlevy/ultimate-explainer#4 (squash, async, pinned to f4207c8). Reviews C (senior) and G (security, four rounds; YES-WITH-FOLLOWUPS) carry complete dispositions. f4207c8 had no CI run because GitHub's server-side restack does not trigger workflows; its tree is byte-identical to 85ecdea (CI green on 3.12 and 3.13), and the new base's tree is identical to the base CI saw, so the merge result is exactly what CI tested.
resolution: null
duplicate_of: null
---
Build tabbed HTML, Markdown, PDF, approved data from the same inputs with kpress==0.3.13. Check deep links, PDF link annotations, phone/wide layouts, themes, static fallbacks, private-data absence, FAQ opt-out. Stage the optional Pages path locally at a project base path. Route shared renderer gaps to KPress.

## Notes

Branch claude/ue-editions, PR jlevy/ultimate-explainer#4 (stack #3, layer 3). Close on merge.
