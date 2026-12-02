---
type: is
id: is-01m8tr8a9sddjqzevv01fxjk13
title: "Seeded review evaluation: a quality flow run on demand, not a test (gates 7, 10, 15, 18)"
kind: feature
status: open
priority: 1
version: 3
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T06:49:43.481Z
updated_at: 2026-12-02T19:13:52.148Z
---
Gap-list review. Four acceptance gates are absent or thin for one shared reason: there is no seeded draft to review and no recorded review run.

Gate 7 (adversarial review) ABSENT: requires one draft seeded with three independent failures - an undefined term needed to follow the example, an incorrect computed result, and an unrelated section nested under speculation - each recorded at first use or evidence, all three fixed, a comparable new case run, a nearby correct claim verified, one optional background reference with locator and relevance at point of use, and a review-only run that preserves the draft. Only the schema rule test_fixed_finding_needs_passing_retest exists.
Gate 10 (reader and author tasks) ABSENT: 'newcomer' and 'expert' appear only in findings.schema.yaml.
Gate 15 (paired newcomer and expert reads) ABSENT: needs a correct worked example plus an overbroad claim omitting a necessary condition, both reads tracing the same claim to the same scoped statement, and reporting that preserves whether a model or an independent specialist reviewed.
Gate 18 (structure and reasoning) PARTIAL/thin: only the record-level rung/warrant rule (test_unsupported_rung_jump) exists; no flat-outline seed, no outline review.

One seeded-draft fixture can carry all of these seeds plus gate 11's uncited claim. Build the fixture first, then record the passes. Part of the unowned increment 3.

## Notes

FRAMING SET BY THE OWNER (2026-12-02): this is a general QUALITY EVALUATION FLOW, not a fixture or unit test. Model review runs are expensive and their outcomes ambiguous, so they must not run excessively. Design: (1) the seeded draft and its answer key (planted flaws: undefined term needed for the example, wrong computed result, unrelated section under speculation, overbroad claim missing a condition, flat outline, uncited claim, an optional background reference with locator and relevance, plus a CORRECT control claim nearby) are stored evaluation material, NOT under tests/, and never collected by pytest or CI. (2) Runs are deliberate: when a review recipe changes, and once before a release, via an opt-in target (e.g. make eval-review). Each run is recorded with model, skill revision and date. (3) Scoring is GRADED per planted flaw (found / partly / missed) plus false alarms and whether the control claim survives, with ambiguous cases judged by a person or a separate grading pass that records its reasoning. (4) Only the bookkeeping is checked automatically, and only against a STORED run: findings carry locators; a review-only run left the draft byte-identical. These checks never invoke a model. (5) The acceptance matrix cites the latest recorded evaluation for gates 7, 10, 15 and 18, not a test name.
