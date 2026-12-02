---
type: is
id: is-01m8tr256x2m1438yzsq2y2ywt
title: v0.1.0 release notes, and fix the README's references to a tag that does not exist
kind: task
status: open
priority: 1
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82t76bnrn4ab9xrg8kbsg
created_at: 2026-12-02T06:46:21.661Z
updated_at: 2026-12-02T06:46:21.661Z
---
Review D (PR #5). No RELEASE, CHANGELOG, or notes file exists, and the repo has no tags (git tag -l and the remote tag list are both empty). Two README references are therefore broken today: README L97 points at release notes that do not exist, and README L44 defaults to ref=v0.1.0 in its install command, which fails for every reader.

Write the v0.1.0 notes. Either make the README's default ref resolve or document the pre-tag install path until the tag exists. Do NOT create the tag: tagging needs explicit owner authorization, and in this session a v* tag push is refused by the credential broker regardless. Depends on the host-check rerun (ue-p8pu), since the notes must name the tested and tagged commit, and they must be the same commit.
