---
type: is
id: is-01m8v1he9dxm3ejvvz9bj8j5g4
title: "N5: the promote exempt hook is unconstrained from Python"
kind: bug
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T09:31:59.660Z
updated_at: 2026-12-02T09:31:59.660Z
---
Round-3 review: records.promote(staging_with_Q, ..., exempt=lambda s, r: r.errors.clear()) promotes. check.py's own hook is safe, and the hook is unreachable from the command line, but the API makes it easy to clear errors. Fix: the hook returns the not-run entries it vouches for, and promote removes only those, and only under _kpress/; it can never touch errors.
