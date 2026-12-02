---
type: is
id: is-01m8txeccfy7d51yp6xt0fg6q8
title: "S2: needles match only whole fields or lines, so an excerpt, a punctuation change, or a table cell leaks"
kind: bug
status: in_progress
priority: 1
version: 2
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
created_at: 2026-12-02T08:20:25.102Z
updated_at: 2026-12-02T08:20:42.502Z
started_at: 2026-12-02T08:20:42.502Z
---
Security review S2 (records.py:682-699, 742-745, 848-850). Each needle is a whole field value or a whole body line, matched as an exact substring. All three were promoted with exit 0: (A) the source quotes only the register question's second sentence, leaked into html, md and pdf; (B) the whole question with '?' changed to '.'; (H) a single register table cell copied into a source table. Fix: compare on keys of letters and digits only; add a needle per sentence and per table cell with a floor of 20 alphanumerics (optionally 8-word shingles). The reviewer's prototype (/tmp/claude-0/secreview/probes/scripts/prototype_fix.py) catches A, B, D2, F, H and K with no false positives on the clean demo. FALSE-POSITIVE RISK to manage: a register often QUOTES public text from the paper; a sentence-level needle for a quoted public sentence would block every promotion. Test against the live pilot's real register.
