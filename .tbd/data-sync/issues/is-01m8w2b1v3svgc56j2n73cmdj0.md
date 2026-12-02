---
type: is
id: is-01m8w2b1v3svgc56j2n73cmdj0
title: "Gate 6: clarification flow never run, and no leak test seeds private text in a resolution"
kind: task
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T19:05:13.313Z
updated_at: 2026-12-02T19:05:13.313Z
---
Acceptance matrix (docs/acceptance-matrix.md, gate 6). The leak scan is well tested across HTML, Markdown, PDF, search data and downloads, but four clauses of gate 6 have no evidence: (1) the ask / continue-on-optional-item / resume-without-repeating clarification flow has never been exercised by any run; (2) nothing checks that an approved reader note sits beside the claim it qualifies; (3) no test covers 'a run with no public gap adds no assets or requests'; (4) no leak test seeds private text in a clarification's REPLY (the resolution field). The rebuilt scan treats resolution text as private, but nothing proves it. (4) is security-relevant and cheap: add it first.
