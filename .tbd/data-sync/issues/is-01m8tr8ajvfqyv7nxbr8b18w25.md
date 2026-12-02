---
type: is
id: is-01m8tr8ajvfqyv7nxbr8b18w25
title: Lean replay tests always skip in CI, so gate 5 evidence is never checked
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T06:49:43.771Z
updated_at: 2026-12-02T06:49:43.771Z
---
Gap-list review, gate 5 (Lean verification and correspondence). test_default_target_hides_the_sorry and test_axiom_report_matches_record skip when elan is absent - and CI installs no Lean, so they skip on every run. The full suite reports 118 passed, 2 skipped, and these are the 2.

Consequence: in CI the transitive sorryAx, the custom axiom and the native-evaluation evidence rest entirely on recorded logs under tests/fixtures/lean-only/runs/ that no running test compares against the work/ records. The fixture content is correct; nothing verifies it stays correct.

Two ways to close: install elan in CI, or add a CI-run test that ties the work/ records to runs/axioms.txt so a drift between the recorded logs and the records fails. The second is cheaper and catches the realistic regression.
