---
type: is
id: is-01m8v4hqpqxhszbfnj2n5r3pv5
title: "register: none misses registers in sibling trees, behind links, with CRLF headers, or with other suffixes"
kind: bug
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T10:24:35.030Z
updated_at: 2026-12-02T10:24:35.030Z
---
Round-4 review, F3 (records.py:1306-1345). With register: none declared, these registers were not detected and Q was promoted (warning 'only sentinels are scanned'): RN1, a sibling tree base/private/demo/ (the README's recommended place outside the repo); RN2, reached only through a linked folder (the search does not follow links); RN4, a renamed register whose header uses CRLF (pattern expects \n); RN5, clarifications.md.txt (only .md/.yaml/.yml checked). RN3, a renamed copy without a header, is undetectable by design. Also: the 3-level parent search found 32 unrelated registers in sibling scratch projects, which fails closed but is noisy and slow under a large parent. Fix: follow links with loop protection, accept \r?\n, check headers in any text file; bound the search sensibly.
