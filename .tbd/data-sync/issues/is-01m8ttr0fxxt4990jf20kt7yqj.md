---
type: is
id: is-01m8ttr0fxxt4990jf20kt7yqj
title: Errors found in the published homotopical-encryption exploration itself (report to owner)
kind: bug
status: open
priority: 2
version: 2
labels: []
dependencies: []
parent_id: is-01m8tqgpnap06rm12m18en2vr2
created_at: 2026-12-02T07:33:14.877Z
updated_at: 2026-12-02T07:45:55.581Z
---
Running the skill against jlevy/thinking's published homotopical-encryption exploration (thinking 31334f0) found errors in the PUBLISHED CONTENT, independent of the skill. Verified by the pilot against the pinned upstream (eac922d4) and its PDF:
1. critical-review.md L61 says the replay 'independently reproduces the printed predictor's score'. It does not: replay-paper1-checks.py computes only the OPTIMUM over the 27-state box and never applies the paper's printed predictor. (A separate enumeration that does apply the predictor also gets 21/27, so the number is right; the stated method is wrong.)
2. Claim-audit row P1-N05 cites the DETERMINISTIC-decoder theorem for a sentence that also covers RANDOMIZED decoders; the right declaration for that case is randomized_guess_probability (L221).
3. The audit's page locator 'p. 14' for the 7/9 and '21 of the 27' claims is off by one: both appear only on PDF p. 15.
4. Locator cite-public-opening starts its range at a blank line, L580.
5. (Known) Paper 2's crosswalk has ten degenerate section locators, 'Paper 2 §, §.'
This session has READ-ONLY access to jlevy/thinking, so these cannot be fixed here. Surface them to the owner; fold the fixes into the P9 port (ue-6yxn), or fix them directly in thinking.

## Notes

ADDED from the independent correctness review (pilot P6, /home/user/ue-pilot/evidence/reviews/correctness-p1fs.md; model review in a fresh context, source inspection only, Lean not built). It found no incorrect statement in explainer L490-559, verified by its own enumerations, and these SCOPE issues in the PUBLISHED explainer:
6. C1, the most consequential (overbroad, missing condition): the heading 'The Fresh-Sign Family Is a One-Time Pad' and the perfect-secrecy statement at L552-555 drop 'ciphertext-only'. The paper restricts the result at TeX L586 and L590; the Lean docstring (NativeSignSampler.lean L33-37) excludes the key-dependent presentation, its hash, credentials, key reuse and oracle access; and TeX L640-645 notes that a raw digest of C_k lets two hash queries test candidates. Counterexample: with C_k public the best guess is 1, not 1/4. Suggested heading: 'The Fresh-Sign Ciphertext Is a One-Time Pad', with explicit ciphertext-only wording.
7. C2: key reuse is never addressed. Prop 3.9 (TeX L610-619) says reuse reveals s1 XOR s2, and one known message then reveals the key; intro L45-47 puts this right beside the one-time-pad sentence. The footnote labeled cite-reuse does not mention reuse.
8. C3: '2^-n for the best whole-message guess' understates the result. The paper covers EVERY decoder seeing only the ciphertext, with or without independent coins (L595-597); Lean splits this across ciphertext_guess_probability (deterministic, L105) and randomized_guess_probability (L221).
9. C4: the '21/27 optimum' holds only for predictors that see the ciphertext alone (with B visible it is 27/27). The printed rule IS optimal (verified at all 13 observed pairs), which is why 7/9 and the optimum coincide; the explainer never says so.
10. C5-C8: the section never links the three Lean declarations the paper names (P1-N05); the XOR reading is cited to §3.7 but appears only in Prop 3.9; key sharing is cited to §3.8 but supported at §3.7 L471-473; the Shannon link has no page locator (definition p.24, Theorem 6 p.25, Vernam p.27); C7, 'removes the opening by projection' wrongly suggests projection adds secrecy.
The newcomer review (newcomer-p1fs.md) independently flagged N13 (the undefined transport passage) as blocking, and N15 (the scoped result is never stated). C1 and N15 are the same root problem seen by two independent readers.
