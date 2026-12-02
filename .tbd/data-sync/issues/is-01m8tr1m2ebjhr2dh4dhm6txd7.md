---
type: is
id: is-01m8tr1m2ebjhr2dh4dhm6txd7
title: Host checks pin an unreachable commit whose bundle digest differs from the stack
kind: bug
status: open
priority: 1
version: 4
labels: []
dependencies:
  - type: blocks
    target: is-01m8tr256x2m1438yzsq2y2ywt
parent_id: is-01m8t82t76bnrn4ab9xrg8kbsg
created_at: 2026-12-02T06:46:04.110Z
updated_at: 2026-12-02T18:38:15.066Z
---
Review D (PR #5, 2026-12-02). pilots/host-checks/README.md:3-7 records clean-project installs at commit e57871b9834ac0c847470997c4d79ed6885d81d5 with bundle digest 6c59a42e... That commit is a superseded pre-rebase copy: it is not reachable from any branch in the repo (git cat-file: not a valid object name) and GitHub compare reports it diverged ahead=6 against main, #1, #2, #4 and #5.

Installing the PR head 769885e by the README's own archive method yields digest ded5cd4b..., not 6c59a42e... Five asset files differ between the tested pin and the stack: assets/README.md, assets/editions/build.py (+25/-2), assets/editions/check.py (+43/-2), assets/editions/edition.css (+7), assets/scripts/records.py. Notably the TESTED records.py predates round B's B1 fix (MIN_BODY_LINE, landed in 5666fc4) and the tested assets/README.md still documents the promote-without-check workflow that 6a49740 fixed. So the host checks did not exercise the code the stack will ship.

Spec conflict: plan L1069 requires installing the exact tag or commit, and plan L906 requires tagging the installed and tested commit as v0.1.0. No commit on the branch can currently be both. A user verifying an install of the v0.1.0 tag against these notes would read the mismatch as 'a different revision or has local changes' per README L97-104, and the unreachable pin may be garbage-collected.

Fix: rerun both host installs at the final pre-tag commit and rewrite the recorded pin, digest, and per-check results. SKILL.md and references/ are byte-identical between the two commits, so discovery and routing results likely carry over, but that must be re-demonstrated rather than assumed.

## Notes

USER APPROVED (2026-12-02, in session): run BOTH hosts here, Claude Code and Codex, including sending the synthetic test prompts to OpenAI on the environment's OPENAI_API_KEY. Run at the FINAL pre-tag commit only, after the rest of layer 4 lands, so the recorded digest matches what ships. Cover discovery, the six request types (ue-5qzh), nearby-request routing to an installed smaller skill (ue-lnox), and raw transcripts (ue-ckca).
