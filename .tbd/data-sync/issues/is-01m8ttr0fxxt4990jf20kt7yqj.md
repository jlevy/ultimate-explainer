---
type: is
id: is-01m8ttr0fxxt4990jf20kt7yqj
title: Errors found in the published homotopical-encryption exploration itself (report to owner)
kind: bug
status: open
priority: 2
version: 3
labels: []
dependencies: []
parent_id: is-01m8tqgpnap06rm12m18en2vr2
created_at: 2026-12-02T07:33:14.877Z
updated_at: 2026-12-02T07:54:04.904Z
---
Running the skill against jlevy/thinking's published homotopical-encryption exploration (thinking 31334f0) found errors in the PUBLISHED CONTENT, independent of the skill. Verified by the pilot against the pinned upstream (eac922d4) and its PDF:
1. critical-review.md L61 says the replay 'independently reproduces the printed predictor's score'. It does not: replay-paper1-checks.py computes only the OPTIMUM over the 27-state box and never applies the paper's printed predictor. (A separate enumeration that does apply the predictor also gets 21/27, so the number is right; the stated method is wrong.)
2. Claim-audit row P1-N05 cites the DETERMINISTIC-decoder theorem for a sentence that also covers RANDOMIZED decoders; the right declaration for that case is randomized_guess_probability (L221).
3. The audit's page locator 'p. 14' for the 7/9 and '21 of the 27' claims is off by one: both appear only on PDF p. 15.
4. Locator cite-public-opening starts its range at a blank line, L580.
5. (Known) Paper 2's crosswalk has ten degenerate section locators, 'Paper 2 §, §.'
This session has READ-ONLY access to jlevy/thinking, so these cannot be fixed here. Surface them to the owner; fold the fixes into the P9 port (ue-6yxn), or fix them directly in thinking.

## Notes

ADDED from pilot P5: 11. The paper's own appendix row P1-N05 (appendices.tex L89-L95) uses \Cref for §3.7 (label L460) and §3.6 (L405), but the ciphertext law it maps is stated in §3.8 (L582); L589 is the only sentence in the file that states a ciphertext law. 12. P1-N05 cites the DETERMINISTIC ciphertext_guess_probability for a sentence about 'every total decoder ... given only the ciphertext and independent randomness' (TeX L595-L597). The theorem that covers that sentence in full is randomized_guess_probability (NativeSignPrivacy.lean L221-L229, which takes an independent PMF Tape). Items 11 and 12 are in the UPSTREAM PAPER (what-social-construct/homotopical-encrypt), not in the thinking exploration.
