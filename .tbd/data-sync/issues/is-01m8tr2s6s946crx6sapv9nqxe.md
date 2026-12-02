---
type: is
id: is-01m8tr2s6s946crx6sapv9nqxe
title: assets/ is unreachable from SKILL.md and references/, so agents never find the templates
kind: bug
status: open
priority: 1
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T06:46:42.136Z
updated_at: 2026-12-02T06:46:42.136Z
---
Review D (PR #5), finding D7. Independently verified: grep for a Markdown link to anything under assets/ across skills/ultimate-explainer/SKILL.md and all 19 references/*.md returns ZERO hits. The word 'assets' appears only four times in prose, never as a link to the bundle's own assets directory. check_bundle.py's reachability check covers only references/*.md, so it cannot catch this.

Consequence, observed in the Layer 4 host checks: on Codex the templates, schemas, and records.py were never found - the agent did not open assets/ at all. On Claude Code they were found only because the agent happened to list the skill directory. pilots/host-checks/README.md:28-31 records this merely as a 'limit'. Use of the shipped schemas and record templates therefore depends on an agent exploring the bundle by luck.

Review rounds A-C did not raise it, and no bead tracked it before this one. Filed under the epic rather than a layer because the fix is not local: the 20 skill files are byte-pinned against the reviewed copy in the plan, so linking assets/ from a recipe requires updating and re-reviewing the pinned plan in jlevy/thinking first, then re-copying and updating tests/reviewed-copy/sha256sums.txt. Extending check_bundle.py's reachability check to assert that assets/ is linked from at least one recipe would prevent a regression.
