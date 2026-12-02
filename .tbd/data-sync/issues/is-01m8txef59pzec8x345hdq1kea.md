---
type: is
id: is-01m8txef59pzec8x345hdq1kea
title: "S10: encoded leaks are missed (CSS and JS escapes, URL encoding, base64, UTF-16, CSV quoting, bidi characters, math)"
kind: bug
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T08:20:27.945Z
updated_at: 2026-12-02T08:20:27.945Z
---
Security review S10 and evasion table. Caught: HTML entities, soft hyphens/ZWSP/wbr, tags or newlines splitting text, smart quotes, NBSP/fullwidth, case, SVG tspan, alt/title, HTML comments, JSON \u escapes, hidden files, PDF ligatures, private IDs in id/href. MISSED: KaTeX/MathML rendering in HTML and PDF (caught only in .md); CSS content: with escapes; JS \x; URL-encoded hrefs; base64 (case M, promoted); UTF-16LE without BOM; CSV doubled quotes; U+2062 and U+2068/U+2069; MathML Unicode; footnote markers mid-sentence; text present only inside a slug id; a private ID present only in a file name (missed by scan-private, caught by check.py via build.json). Prioritize math and URL encoding, which real explainers produce routinely.
