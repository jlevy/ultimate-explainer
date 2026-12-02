---
type: is
id: is-01m8txeetvhaz94nv16mb4eakn
title: "S9: promoting edition.previous as a rollback deletes the edition it replaces"
kind: bug
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T08:20:27.611Z
updated_at: 2026-12-02T08:20:27.611Z
---
Security review S9 (records.py:574-616). 'records.py promote edition.previous edition ...' exits 0; the edition becomes the old version and edition.previous is gone, with a false 'prior edition kept' message. Fix: refuse a staging folder that is, or sits inside, .previous, .incoming or .outgoing. INFERRED: .previous sits beside the edition, so promoting into a published tree leaves the old edition published too.
