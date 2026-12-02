---
type: is
id: is-01m8tv83ht6v7zdjahdbq6n3jc
title: Review recipes do not support a single-section pass, and the glossary heading-hidden check is ineffective as written
kind: task
status: open
priority: 2
version: 2
labels: []
dependencies: []
parent_id: is-01m8tqgpnap06rm12m18en2vr2
created_at: 2026-12-02T07:42:02.298Z
updated_at: 2026-12-02T07:45:56.214Z
---
Found by the independent newcomer reviewer (pilot P6) following references/improve-by-adversarial-review.md and edit-and-evaluate.md on real material. Report: /home/user/ue-pilot/evidence/reviews/newcomer-p1fs.md.
- S1: the newcomer pass assumes a whole document. There is no rule for reviewing one section: what earlier material counts as given, and whether having to read back is itself a finding. (The reviewer had to read back four passages, and that turned out to be the main finding.)
- S2: no severity scale, and 'material finding' is undefined for the explanatory pass. The reviewer invented blocks/slows/minor.
- S3: 'artifact revision' is required, but nothing says what to use when the tree is not under git (the reviewer used file sha256s).
- S5: neither recipe supplies the 'unfamiliar test case', so the reviewer chooses one it can already do. That defeats the check. The recipe should require the case to be chosen by someone other than the reader.
- S6: the heading-hidden glossary check appears in neither recipe file. It is also ineffective as specified, because every definition bolds its own term, so hiding the heading hides nothing. Stronger version: replace the term with 'X' in the definition and ask the reader to name it.
- S7: edit-and-evaluate.md is mostly pointers to external Practical Prose documents; only its step 3 is usable offline.
All six are recipe prose, which is byte-pinned to plan 72f1747, so the fix is a reviewed plan update in jlevy/thinking. Batch with ue-w7a8 (other guidance gaps) and ue-jbaj (assets links) into ONE plan revision.

## Notes

More recipe friction from the correctness reviewer: (a) 'assess before reading the writer's verdict' collides with auditing claims.yaml, which itself carries the writer's verdicts (evidence_status, rung), so the recipe needs to say which claim fields a reviewer may see; (b) the 'reconcile with the author' step is out of scope for a read-only reviewer; (c) the skill's report filename convention (review-adversarial-<slug>.md) is not stated where a reviewer will see it. Note what WORKED: the recipe's finite-coverage warning directly caught that the replay asserts totals only and never evaluates the printed predictor.
