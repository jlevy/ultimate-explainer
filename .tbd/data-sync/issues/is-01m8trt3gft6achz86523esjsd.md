---
type: is
id: is-01m8trt3gft6achz86523esjsd
title: "Glossary/v1: joint entries, scope, rendered per-part teaching links, alias naming"
kind: feature
status: open
priority: 2
version: 2
labels: []
dependencies:
  - type: blocks
    target: is-01m8trsby6jy60nbgn4512pq19
parent_id: is-01m8tqgpnap06rm12m18en2vr2
created_at: 2026-12-02T06:59:26.351Z
updated_at: 2026-12-02T06:59:32.729Z
---
Pilot gap G2. Six real entries define two terms jointly (e.g. kernel-and-image) and fail expected_bold; the only escape is 'exception', which disables every style check. Add defined_terms (minItems 2) expecting one bold span per term. 41 of 93 real terms are paper-specific but there is no scope field: add a conventional/work-specific enum. first_use is one string and build.py never renders it: make it a list of {view or part, locator}, render 'See this in ...' links, and check they resolve. Document that an adopter's displayed 'aliases' are the skill's 'synonyms'. Seeded-defect tests for each.
