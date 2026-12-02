---
type: is
id: is-01m8tr9f1wd2t1ptq390kqmfyf
title: Offline exact-copy parity is self-certifying; only networked CI ties it to the plan
kind: task
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T06:50:21.116Z
updated_at: 2026-12-02T06:50:21.116Z
---
Gap-list review, exact-copy parity. The verdict is that the 20-file copy IS genuine: independently byte-identical to the pinned plan, and tests/tools/reviewed_copy.py --fetch verifies plan sha256 against PLAN_SHA256, extracts exactly 20 blocks, compares byte for byte, and fails if the committed sums file differs from sums computed from the plan. It is wired into CI as 'Reviewed-copy parity with the pinned plan' (ci.yml:50-51) and into make parity, and a network failure exits 1 rather than skipping.

The caveat: tests/check_bundle.py:216 check_reviewed_copy compares the bundle only against the committed tests/reviewed-copy/sha256sums.txt. That offline path is what make check, the lefthook pre-commit hook, the CI 'Package checks' step and pytest use. So locally, a contributor who edits a skill file and regenerates sha256sums.txt passes every offline check. Only the networked step catches it.

Not a defect today, since CI runs the networked step. Worth doing: name the offline check honestly (it proves 'matches the committed sums', not 'matches the plan'), and make the networked parity step a required check. Also note PLAN_COMMIT/PLAN_SHA256 live in this repo, so any PR touching them needs reviewer scrutiny.
