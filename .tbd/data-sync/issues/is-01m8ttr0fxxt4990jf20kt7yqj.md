---
type: is
id: is-01m8ttr0fxxt4990jf20kt7yqj
title: Errors found in the published homotopical-encryption exploration itself (report to owner)
kind: bug
status: open
priority: 2
version: 6
labels: []
dependencies: []
parent_id: is-01m8tqgpnap06rm12m18en2vr2
created_at: 2026-12-02T07:33:14.877Z
updated_at: 2026-12-02T19:49:48.972Z
---
Running the skill against jlevy/thinking's published homotopical-encryption exploration (thinking 31334f0) found errors in the PUBLISHED CONTENT, independent of the skill. Verified by the pilot against the pinned upstream (eac922d4) and its PDF:
1. critical-review.md L61 says the replay 'independently reproduces the printed predictor's score'. It does not: replay-paper1-checks.py computes only the OPTIMUM over the 27-state box and never applies the paper's printed predictor. (A separate enumeration that does apply the predictor also gets 21/27, so the number is right; the stated method is wrong.)
2. Claim-audit row P1-N05 cites the DETERMINISTIC-decoder theorem for a sentence that also covers RANDOMIZED decoders; the right declaration for that case is randomized_guess_probability (L221).
3. The audit's page locator 'p. 14' for the 7/9 and '21 of the 27' claims is off by one: both appear only on PDF p. 15.
4. Locator cite-public-opening starts its range at a blank line, L580.
5. (Known) Paper 2's crosswalk has ten degenerate section locators, 'Paper 2 §, §.'
This session has READ-ONLY access to jlevy/thinking, so these cannot be fixed here. Surface them to the owner; fold the fixes into the P9 port (ue-6yxn), or fix them directly in thinking.

## Notes

CORRECTION (coordinator, 2026-12-02): an earlier note here said 'C1 and N15 are the same root problem seen by two independent readers'. That overstated it. ONLY the correctness review found the missing 'ciphertext-only' restriction (C1). The newcomer review's N15 says the scoped result is never stated and the assumptions are scattered, which is related but is not the same finding. The finding BOTH independent reviews made is key reuse left unstated (C2 and N15). The manual review runbook (docs/manual-review-runbook.md on claude/ue-release) states this correctly.
