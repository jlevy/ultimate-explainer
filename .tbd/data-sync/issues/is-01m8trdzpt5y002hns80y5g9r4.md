---
type: is
id: is-01m8trdzpt5y002hns80y5g9r4
title: check_bundle reachability counts self-links and orphan cycles as reachable
kind: bug
status: in_progress
priority: 2
version: 2
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82se83xd97rtp4gwz3fhz
hold: null
hold_until: null
created_at: 2026-12-02T06:52:49.242Z
updated_at: 2026-12-02T06:59:48.219Z
started_at: 2026-12-02T06:59:48.219Z
---
Disposition audit, finding E6 (tests/check_bundle.py:266-267, 275-279), layer 1. The 'reachability' check is not reachability: a link from ANY .md file counts, including a file linking to itself. A reference that links only to its own heading passes, and two orphan references that link only to each other also pass. Neither is reachable from SKILL.md.

Fix: compute reachability as a graph traversal from SKILL.md. Related to ue-jbaj, where assets/ is unreachable from the skill text: a real traversal from SKILL.md is the right foundation for extending the check to assets/ as well.
