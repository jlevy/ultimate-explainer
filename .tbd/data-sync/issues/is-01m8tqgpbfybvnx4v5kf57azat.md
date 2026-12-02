---
type: is
id: is-01m8tqgpbfybvnx4v5kf57azat
title: Upgrade tbd to 0.12.1 and refresh managed agent tooling
kind: task
status: open
priority: 2
version: 2
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T06:36:49.391Z
updated_at: 2026-12-02T06:36:54.460Z
---
Repo is pinned to tbd 0.11.0 (.tbd/config.yml tbd_version/tbd_fallback_version); 0.12.1 is current. Install the current CLI, run 'tbd setup --auto' to refresh the managed skill trees, agent definitions, hooks, and settings, and review the resulting diff. Keep the pin an exact version (no floating runner) per supply-chain-hardening rule 6. Land as its own small PR on main, not inside the explainer stack.
