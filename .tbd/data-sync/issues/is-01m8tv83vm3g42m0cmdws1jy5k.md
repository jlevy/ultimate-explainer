---
type: is
id: is-01m8tv83vm3g42m0cmdws1jy5k
title: Reader-facing explainer text links into the critical review, leaking review records and breaking reviewer independence
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8tqgpnap06rm12m18en2vr2
created_at: 2026-12-02T07:42:02.612Z
updated_at: 2026-12-02T07:42:02.612Z
---
Found by the independent newcomer reviewer (pilot P6, finding S4). Footnote [^cite-box-optimum] at line 1134 of homotopical-encryption-paper1-explainer.md links readers directly to critical-review.md. Two problems: (1) reader-facing text points into a review record, mixing the published explainer with its own audit trail; (2) a reviewer reading the explainer is led straight to another reviewer's verdicts, which defeats the independent-pass design the skill requires (the reviewer saw the link and deliberately did not follow it). Skill-side fix: a rule, and ideally a check.py or records.py lint, that explainer views do not link to review or findings views, or do so only from a marked 'about this edition' section. Content-side fix in the exploration: re-cite the replay directly. Related: ue-4j2j (errors in the published exploration).
