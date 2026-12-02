---
type: is
id: is-01m8trt3sxmh3j85ea0pz8ret7
title: "Locators: per-locator deep links, a shipped locator check, and a degenerate-locator lint"
kind: feature
status: open
priority: 2
version: 2
labels: []
dependencies:
  - type: blocks
    target: is-01m8trsby6jy60nbgn4512pq19
parent_id: is-01m8tqgpnap06rm12m18en2vr2
created_at: 2026-12-02T06:59:26.653Z
updated_at: 2026-12-02T06:59:33.021Z
---
Pilot gap G3 (+G5 of the scoping report). Locators are plain text and build.py cite() links only source.url, so 31 main.pdf#page=N links and TeX line-range URLs collapse to whole-file links. Add an optional url on evidence items/source refs, or a per-source locator URL template ({url}#page={page}, blob/{rev}/{path}#L{a}-L{b}), and use it in cite(). The locator checks (resolve_locator, resolve_labeled, math_fidelity) live in tests/tools/source_checks.py and are NOT shipped: ship 'records.py locators WORK --source-root DIR' for line ranges, TeX labels and Lean declarations. The schema accepts '§, §' (minLength 1): add a degenerate-locator lint - ten published Paper 2 locators are exactly this defect.
