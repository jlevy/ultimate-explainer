---
type: is
id: is-01m8tqgpbfybvnx4v5kf57azat
title: Upgrade tbd to 0.12.1 and refresh managed agent tooling
kind: task
status: in_progress
priority: 2
version: 4
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
created_at: 2026-12-02T06:36:49.391Z
updated_at: 2026-12-02T06:39:32.641Z
started_at: 2026-12-02T06:38:43.132Z
---
Repo is pinned to tbd 0.11.0 (.tbd/config.yml tbd_version/tbd_fallback_version); 0.12.1 is current. Install the current CLI, run 'tbd setup --auto' to refresh the managed skill trees, agent definitions, hooks, and settings, and review the resulting diff. Keep the pin an exact version (no floating runner) per supply-chain-hardening rule 6. Land as its own small PR on main, not inside the explainer stack.

## Notes

Branch claude/awesome-lamport-tsr5cc, PR jlevy/ultimate-explainer#6, based directly on main (independent of the explainer stack). tbd 0.12.1 installed in session; setup --auto refreshed managed trees. tbd_fallback_version intentionally left at 0.11.0 (format still f08). AGENTS.md block moved to f101, which adds pr-delivery guidance; that policy remains unanswered. Close on merge.
