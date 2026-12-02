---
type: is
id: is-01m8txeefcq1ykd2jbw6tamvvt
title: "S8: any raster image blocks promotion when a register is in scope, with no content-bound approval"
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T08:20:27.244Z
updated_at: 2026-12-02T08:20:27.244Z
---
Security review S8 (records.py:799-815, check.py:217-266). While a register or sentinel is in scope, every PNG or JPEG is not run and blocks check.py --promote, yet visual-tools.md recommends raster assets. INFERRED risk: operators get pushed onto the fail-open paths in S1 and S6 to ship figures. Fix: per-file approvals in edition.yaml bound to a SHA-256, and scan image text metadata (PNG tEXt/iTXt/zTXt, JPEG COM/EXIF/XMP). The live pilot ships SVG figures, so this did not bite there yet.
