---
type: is
id: is-01m8trq1gescbdqbydg9chzpdg
title: Generated glossary and FAQ views emit duplicate anchor IDs
kind: bug
status: closed
priority: 1
version: 5
delegate: claude-code@vm
labels: []
dependencies:
  - type: blocks
    target: is-01m8trsbc8eqsdw0bmvm3t29zq
parent_id: is-01m8t82syqvv181ts4hqa7cq27
hold: null
hold_until: null
review: null
created_at: 2026-12-02T06:57:45.996Z
updated_at: 2026-12-02T18:26:23.014Z
started_at: 2026-12-02T06:59:50.007Z
closed_at: 2026-12-02T18:26:23.014Z
close_reason: "Fixed across layers 2 and 3, merged to main via #2 (6f4ff45) and #4 (9034fe5). Seeded tests failed before each fix; confirmed by the round-4 security review (YES-WITH-FOLLOWUPS) and by coordinator probes."
resolution: null
duplicate_of: null
---
Pilot scoping (ue-yicw), gap G1; confirmed independently. assets/editions/build.py glossary_markdown emits '<a id="{term id}"></a>' followed by '### {label}', and KPress slugs the heading to the same ID. faq_markdown does the same with '### {question}'. Result: duplicate id attributes. The skill's OWN edition demo, rebuilt at 769885e, has duplicate id="sort-key" and id="stable-sort" in glossary.html. On the real homotopical-encryption glossary the trial build had 91 duplicated IDs out of 214. check.py has no duplicate-ID check, so this passes every edition check.

Fix with KPress 0.3.13 (do not wait for v0.4.0 native glossary entries): emit a raw <h3 id="{id}">{label}</h3> heading instead of the anchor-plus-Markdown-heading pair (the approach the exploration's own builder uses, known to work under 0.3.13), for both glossary and FAQ. Add a duplicate-ID check to check.py's static checks, with a seeded test, so any view with a repeated id fails.

## Notes

Fixed on claude/ue-editions (PR #4) by the layer-3 writer with a seeded test that failed before the fix; pushed as fast-forward 264b0e7, included in e6f4765. Full suite 233 passed, 2 skipped (both Lean). Close on merge of #4.
