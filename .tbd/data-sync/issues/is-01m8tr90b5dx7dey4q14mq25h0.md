---
type: is
id: is-01m8tr90b5dx7dey4q14mq25h0
title: "Request-type coverage: only glossary-only has ever been run (gate 16)"
kind: task
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82t76bnrn4ab9xrg8kbsg
created_at: 2026-12-02T06:50:06.053Z
updated_at: 2026-12-02T06:50:06.053Z
---
Gap-list review, gate 16 (recipe selection) and plan bring-up step 3. The plan requires exercising six request types; exactly one has been run. Host checks cover glossary-only, and even that retained no records (tracked in ue-lnox). Never run: paper-only (which must need no repository or clarification records), reader-only review, technical-review-only, render-only (which must reuse the supplied prose), and rerun. The gate also requires that a full local run completes without creating an external release.

This is distinct from ue-lnox, which is about the quality of evidence for the runs that WERE done; this bead is about the five request types never attempted. Fold into the host-check rerun (ue-p8pu) if that pass is broadened, since each type needs a clean-host invocation anyway.
