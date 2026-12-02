---
type: is
id: is-01m8tr1m2ebjhr2dh4dhm6txd7
title: Host checks pin an unreachable commit whose bundle digest differs from the stack
kind: bug
status: open
priority: 1
version: 3
labels: []
dependencies:
  - type: blocks
    target: is-01m8tr256x2m1438yzsq2y2ywt
parent_id: is-01m8t82t76bnrn4ab9xrg8kbsg
created_at: 2026-12-02T06:46:04.110Z
updated_at: 2026-12-02T07:02:19.023Z
---
Review D (PR #5, 2026-12-02). pilots/host-checks/README.md:3-7 records clean-project installs at commit e57871b9834ac0c847470997c4d79ed6885d81d5 with bundle digest 6c59a42e... That commit is a superseded pre-rebase copy: it is not reachable from any branch in the repo (git cat-file: not a valid object name) and GitHub compare reports it diverged ahead=6 against main, #1, #2, #4 and #5.

Installing the PR head 769885e by the README's own archive method yields digest ded5cd4b..., not 6c59a42e... Five asset files differ between the tested pin and the stack: assets/README.md, assets/editions/build.py (+25/-2), assets/editions/check.py (+43/-2), assets/editions/edition.css (+7), assets/scripts/records.py. Notably the TESTED records.py predates round B's B1 fix (MIN_BODY_LINE, landed in 5666fc4) and the tested assets/README.md still documents the promote-without-check workflow that 6a49740 fixed. So the host checks did not exercise the code the stack will ship.

Spec conflict: plan L1069 requires installing the exact tag or commit, and plan L906 requires tagging the installed and tested commit as v0.1.0. No commit on the branch can currently be both. A user verifying an install of the v0.1.0 tag against these notes would read the mismatch as 'a different revision or has local changes' per README L97-104, and the unreachable pin may be garbage-collected.

Fix: rerun both host installs at the final pre-tag commit and rewrite the recorded pin, digest, and per-check results. SKILL.md and references/ are byte-identical between the two commits, so discovery and routing results likely carry over, but that must be re-demonstrated rather than assumed.

## Notes

Environment check 2026-12-02: this cloud container CAN run the rerun. claude CLI 2.1.334 is installed at /opt/node22/bin/claude (the same version the original host checks recorded). Codex is not installed but is available on npm (0.173.0; original checks used 0.169.1), and OPENAI_API_KEY is set; ANTHROPIC_API_KEY is unset, so confirm the claude CLI's auth before relying on it. Running Codex sends prompts to OpenAI on the user's key - confirm with the user at rerun time. DELIBERATELY DEFERRED: fixes to layers 1-3 (ue-ryid, ue-asuv, ue-ibim, ue-026e, ue-etet, ue-0hga, ue-wic0) change assets/ and so the bundle digest; rerunning now would repeat D1's error. Rerun once those have merged up into claude/ue-release, at the commit that will be tagged. Also cover ue-5qzh (six request types) and ue-lnox (nearby request routed to an installed smaller skill; retained records) in the same pass, and capture raw transcripts per ue-ckca.
