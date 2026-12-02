---
type: is
id: is-01m8tqgpbfybvnx4v5kf57azat
title: Upgrade tbd to 0.12.1 and refresh managed agent tooling
kind: task
status: closed
priority: 2
version: 5
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
review: null
created_at: 2026-12-02T06:36:49.391Z
updated_at: 2026-12-02T18:34:13.495Z
started_at: 2026-12-02T06:38:43.132Z
closed_at: 2026-12-02T18:34:13.493Z
close_reason: "Merged to main as 60e16ad via jlevy/ultimate-explainer#6 (squash, pinned to 1907b0b, CI green on 3.12 and 3.13). Senior review A approved with nits: A1 (wrong rationale for keeping the fallback pin) fixed in the PR description; A2 (supply-chain record) fixed in 1907b0b; A3/A4 (tbd upstream hook behaviors) deferred to ue-prgl."
resolution: null
duplicate_of: null
---
Repo is pinned to tbd 0.11.0 (.tbd/config.yml tbd_version/tbd_fallback_version); 0.12.1 is current. Install the current CLI, run 'tbd setup --auto' to refresh the managed skill trees, agent definitions, hooks, and settings, and review the resulting diff. Keep the pin an exact version (no floating runner) per supply-chain-hardening rule 6. Land as its own small PR on main, not inside the explainer stack.

## Notes

Branch claude/awesome-lamport-tsr5cc, PR jlevy/ultimate-explainer#6, based directly on main (independent of the explainer stack). tbd 0.12.1 installed in session; setup --auto refreshed managed trees. tbd_fallback_version intentionally left at 0.11.0 (format still f08). AGENTS.md block moved to f101, which adds pr-delivery guidance; that policy remains unanswered. Close on merge.
