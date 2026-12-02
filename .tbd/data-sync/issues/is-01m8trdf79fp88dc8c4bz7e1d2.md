---
type: is
id: is-01m8trdf79fp88dc8c4bz7e1d2
title: "Private-data scan is optional and fails open: --promote without --work publishes private text"
kind: bug
status: closed
priority: 1
version: 7
delegate: claude-code@vm
labels: []
dependencies:
  - type: blocks
    target: is-01m8ttbq5a7sq639kmsh5gfsy1
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
review: null
created_at: 2026-12-02T06:52:32.360Z
updated_at: 2026-12-02T18:26:20.778Z
started_at: 2026-12-02T06:59:48.755Z
closed_at: 2026-12-02T18:26:20.778Z
close_reason: "Fixed across layers 2 and 3, merged to main via #2 (6f4ff45) and #4 (9034fe5). Seeded tests failed before each fix; confirmed by the round-4 security review (YES-WITH-FOLLOWUPS) and by coordinator probes."
resolution: null
duplicate_of: null
---
Disposition audit of layers 1-3, finding E1 (blocker). Verified in code at head 769885e:

- assets/editions/check.py: the private scan runs only inside 'if args.work:'. A --sentinel passed without --work is silently ignored.
- With --promote and no --work, check.py calls records.promote(args.out, args.promote, manifest, args.work) with work=None, and promote() scans only 'if work is not None:' (assets/scripts/records.py promote). So output that was never scanned is promoted. The comment directly above that call reads 'These checks ran here, so promotion does not rely on statuses recorded elsewhere', which is false whenever --work is absent.
- When the scan finds nothing to look for, it emits a warning, but check.py and promote() keep only errors and not_run, so the warning is dropped.

Reproduced in a scratch probe: a mistyped --work path promotes an edition containing the private register's question, exit 0, '0 warnings'.

This is the worst failure mode the skill has: private clarification text in a public edition, reported as clean. Fix: default the scan to the edition config's records directory instead of making it opt-in, and treat 'no needles found' as not_run, which already blocks promotion in check.py. Spans layer 2 (records.py) and layer 3 (check.py); layers 2 and 3 should not merge until this is fixed.

## Notes

BOTH HALVES DONE. Records side: claude/ue-contracts 8ad7dbf (PR #2). check.py side: f5e4713 on claude/ue-editions (PR #4): the scan always runs, against --work, else the config's records dir, else sentinels only; sentinels are always passed; the misleading 'checks ran here' comment is corrected. Verified with real exit codes on both layers, and the strict xfails were removed once layer 2 merged into layer 3. Close on merge of #2 and #4.
