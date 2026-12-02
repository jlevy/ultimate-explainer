---
type: is
id: is-01m8w0656y94c5pj9ch5xfymrt
title: "tbd hooks: closing hook needs node on every Bash call; gh check appends ~/.local/bin to PATH"
kind: task
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T18:27:35.774Z
updated_at: 2026-12-02T18:27:35.774Z
---
Review A on #6, H3 and H4. Both are behaviors tbd 0.12.1 itself introduced in its managed hooks, so the fix belongs upstream in jlevy/tbd, not in hand edits here (setup would overwrite them). H3: .claude/hooks/tbd-closing-reminder.sh now runs node on every Bash PostToolUse (~27 ms per call) and exits 1 when node is missing or the input is not JSON (the old hook always exited 0). Exit 1 does not block in Claude Code, but a contributor without Node sees a hook error after every Bash call. H4: ensure-gh-cli.sh now APPENDS ~/.local/bin to PATH instead of prepending it, so on a machine whose PATH puts an older gh first, the hook re-downloads the pinned gh at every session start and warns about shadowing. Neither affects this host. Report both upstream.
