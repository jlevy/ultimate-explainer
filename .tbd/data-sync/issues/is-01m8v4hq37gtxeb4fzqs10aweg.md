---
type: is
id: is-01m8v4hq37gtxeb4fzqs10aweg
title: Declared quotes are verified against the very sources that contain the leak
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T10:24:34.407Z
updated_at: 2026-12-02T10:24:34.407Z
---
Round-4 security review, F1 (records.py:1209-1223, check.py:295). A declared register quote is accepted if it appears in the edition's own VIEW SOURCES or in any unpublished public record, so the source that leaks the text, or a working record that copied it, approves the quote. The check cannot fail in the case it exists for. Q1: quotes: [whole question] with the explainer printing it promotes, exit 0, with 3 'declared quote' warnings. A short quote does NOT cover a longer sentence (Q2 blocked), and a quote held only by faq.yaml is refused (Q4). Needs a deliberate operator declaration. Fix: each quote names its public origin (from: <record id> plus field) and is checked against exactly that field; never accept view sources or working records as an origin.
