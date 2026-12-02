---
type: is
id: is-01m8v1hdnya14qekmq36nrpb4s
title: "N2: --no-register is checked only against scanned folders, and non-promoting scans with no register pass"
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T09:31:59.038Z
updated_at: 2026-12-02T09:31:59.038Z
---
Round-3 review. Case Z: register kept in private/, config 'records' holds none; 'check.py cfg staging --no-register --promote edition' promotes the register's question with exit 0. The missing-register error message itself offers --no-register as a way forward. Non-promoting scans: 'scan-private staging --work <empty>' and without --work both print '✔︎ 0 errors, 2 warnings', exit 0, with the question verbatim in staging; check.py without --promote on case E also exits 0. Fix: outside promotion, no register located means not run (exit 3); make 'no register' a declaration in edition.yaml, refused when any file with the register's name or contract header exists under the config root or beside the records folder.
