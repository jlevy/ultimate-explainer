---
type: is
id: is-01m8tr8a9sddjqzevv01fxjk13
title: Manual review runbook and use cases (human-led; replaces the 'seeded draft' framing)
kind: feature
status: open
priority: 1
version: 6
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T06:49:43.481Z
updated_at: 2026-12-02T19:49:59.929Z
---
Gap-list review. Four acceptance gates are absent or thin for one shared reason: there is no seeded draft to review and no recorded review run.

Gate 7 (adversarial review) ABSENT: requires one draft seeded with three independent failures - an undefined term needed to follow the example, an incorrect computed result, and an unrelated section nested under speculation - each recorded at first use or evidence, all three fixed, a comparable new case run, a nearby correct claim verified, one optional background reference with locator and relevance at point of use, and a review-only run that preserves the draft. Only the schema rule test_fixed_finding_needs_passing_retest exists.
Gate 10 (reader and author tasks) ABSENT: 'newcomer' and 'expert' appear only in findings.schema.yaml.
Gate 15 (paired newcomer and expert reads) ABSENT: needs a correct worked example plus an overbroad claim omitting a necessary condition, both reads tracing the same claim to the same scoped statement, and reporting that preserves whether a model or an independent specialist reviewed.
Gate 18 (structure and reasoning) PARTIAL/thin: only the record-level rung/warrant rule (test_unsupported_rung_jump) exists; no flat-outline seed, no outline review.

One seeded-draft fixture can carry all of these seeds plus gate 11's uncited claim. Build the fixture first, then record the passes. Part of the unowned increment 3.

## Notes

DRAFT RUNBOOK WRITTEN, awaiting the OWNER'S REVIEW (not carried out): docs/manual-review-runbook.md on claude/ue-release at e9b2fa5 (PR #5). Based on the tbd qa-playbook template. A person leads and makes every judgment and sign-off; the agent only assists and is barred from writing planted errors, recording judgments or signing off. 11 material cases from real pilot material (M1 ciphertext-only C1; M2 key reuse C2+N15, the finding both independent reviews made; M3 undefined transport N13; M4 weak citations; M5 heading-hidden definition; M6 degenerate Paper 2 locators; M7 section entry; M8 figure question; M9 outline-only review; M10 FAQ answers; M11 author acts, then repair and retest). 6 run cases (R1 host checks at the release commit, R2 request types, R3 clarification flow, R4 intake/figures/supplements, R5 repository input, R6 independent validators). P1 is reserved for errors the person writes; the agent wrote none. Logs go to docs/manual-reviews/YYYY-MM-DD-<name>.md with agree/disagree/unsure plus reasons and a sign-off. Runs deliberately, never in CI, never blocking. The acceptance matrix cites these cases for each manual clause; its guard test checks only structure.
