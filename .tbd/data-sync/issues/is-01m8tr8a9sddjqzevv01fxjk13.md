---
type: is
id: is-01m8tr8a9sddjqzevv01fxjk13
title: Manual review runbook and use cases (human-led; replaces the 'seeded draft' framing)
kind: feature
status: open
priority: 1
version: 5
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T06:49:43.481Z
updated_at: 2026-12-02T19:17:45.575Z
---
Gap-list review. Four acceptance gates are absent or thin for one shared reason: there is no seeded draft to review and no recorded review run.

Gate 7 (adversarial review) ABSENT: requires one draft seeded with three independent failures - an undefined term needed to follow the example, an incorrect computed result, and an unrelated section nested under speculation - each recorded at first use or evidence, all three fixed, a comparable new case run, a nearby correct claim verified, one optional background reference with locator and relevance at point of use, and a review-only run that preserves the draft. Only the schema rule test_fixed_finding_needs_passing_retest exists.
Gate 10 (reader and author tasks) ABSENT: 'newcomer' and 'expert' appear only in findings.schema.yaml.
Gate 15 (paired newcomer and expert reads) ABSENT: needs a correct worked example plus an overbroad claim omitting a necessary condition, both reads tracing the same claim to the same scoped statement, and reporting that preserves whether a model or an independent specialist reviewed.
Gate 18 (structure and reasoning) PARTIAL/thin: only the record-level rung/warrant rule (test_unsupported_rung_jump) exists; no flat-outline seed, no outline review.

One seeded-draft fixture can carry all of these seeds plus gate 11's uncited claim. Build the fixture first, then record the passes. Part of the unowned increment 3.

## Notes

OWNER DIRECTION (2026-12-02), supersedes the earlier note on this bead: general quality evaluation is MANUAL. It is NOT a fixture, unit test, regression test, or automated eval, and must not be called one. Deliverable: a runbook (QA playbook, tbd template qa-playbook) plus use cases, reviewed by a person as it is carried out. (1) Use cases come from REAL material (e.g. the pilot's genuine overbroad 'perfect secrecy' statement missing 'ciphertext-only', the undefined transport passage, the degenerate Paper 2 locators), or from errors a PERSON writes. Agents must not author the synthetic errors: high-quality synthetic errors are hard for an agent to make, and the owner does not trust them. (2) An agent may assist: run review passes, gather findings with locators, prepare material. All FINAL JUDGMENTS are made and recorded by a person, against a rubric of careful judgment. (3) Results go in a dated, signed-off log. Nothing runs in CI, nothing gates merges. (4) It proceeds IN PARALLEL and must never block other work. Acceptance gates 7, 10, 15, 18 (and the judgment parts of 3, 6, 13, 14, 19) are evidenced by this manual runbook's signed-off results, never by tests or model runs alone.
