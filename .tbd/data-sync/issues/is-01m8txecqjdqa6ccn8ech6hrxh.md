---
type: is
id: is-01m8txecqjdqa6ccn8ech6hrxh
title: "S3: needle and output normalization are asymmetric and lossy; emails, URLs and dashes leak"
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
created_at: 2026-12-02T08:20:25.458Z
updated_at: 2026-12-02T08:20:42.790Z
started_at: 2026-12-02T08:20:42.790Z
---
Security review S3 (records.py:635-669). Normalization deletes different things on each side: on needles, <...> spans and Markdown link targets; on scanned text, list and quote markers at line start and Markdown link targets. Promoted with exit 0: (F) request_ref 'Jane Doe <jane.doe@uni.example>' becomes the needle 'janedoe', so a source line with the bare email passes; (K) a private Google-Docs-style URL in the register, linked from the source, passes; a --sentinel inside a .md link target is missed (the same link in .html is caught); (D2) a register line containing '— see the email', with the source wrapped just before the dash, passes in .md and .html. Fix: strip markers and links from NEEDLES only, never from scanned text; add link targets, autolinks, and email and URL tokens as needles of their own; alphanumeric-only keys (S2) also neutralize dash variants.
