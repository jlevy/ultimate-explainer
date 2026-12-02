---
type: is
id: is-01m8tr9eqv48bavrx7nn80rncq
title: Source fidelity lacks inventory completeness, table/figure/citation checks, and PDF extraction (gate 1)
kind: task
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T06:50:20.795Z
updated_at: 2026-12-02T06:50:20.795Z
---
Gap-list review, gate 1. Done: the seeded OCR/equation defect is located at #L31, and line and labeled locators resolve (test_seeded_ocr_equation_defect_is_located, test_paper1_line_locators_resolve, test_paper1_labeled_locators_contain_their_labels, test_paper1_normalized_math_matches_source; code in tests/tools/source_checks.py).

Missing: no test checks that the inventory accounts for every supplied item; there is no table, figure or citation fidelity check; and there is no PDF extraction at all - the paper1-slice source is TeX only. The gate explicitly names tables, figures and citations alongside equations. Pilot 2 (ue-3dtu) is PDF-first, so it will hit the missing PDF extraction path directly.
