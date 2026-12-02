---
type: is
id: is-01m8trdfgkrejz76anh0gypps7
title: Private-scan needles and file coverage let real leaks through
kind: bug
status: closed
priority: 1
version: 4
delegate: claude-code@vm
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
hold: null
hold_until: null
review: null
created_at: 2026-12-02T06:52:32.659Z
updated_at: 2026-12-02T18:20:27.876Z
started_at: 2026-12-02T06:59:49.063Z
closed_at: 2026-12-02T18:20:27.876Z
close_reason: "Fixed in layer 2, merged to main as 6f4ff45 via #2. Seeded tests failed before the fix; confirmed by the round-4 security review and by coordinator probes with a valid register."
resolution: null
duplicate_of: null
---
Disposition audit, findings E2 and E3. Even when the scan runs, it misses leaks.

E2, needle construction (records.py:553-567): body lines are kept WITH their Markdown markup ('- ', '**'), so a leaked sentence that lost the markup on the way to output does not match. The free-text fields revisit_when and snapshot never become needles. Probe R5 leaked three private sentences into output; the scan reported 0 errors.

E3, file coverage (records.py:584-596): the scan reads only files whose suffix is in TEXT_SUFFIXES and skips everything else WITHOUT adding a not_run entry, but copy_data publishes any approved file. With the same private question planted in each, only the .txt file was flagged; .jsonl, .tex, .ipynb, .bib, .rst, .py and a suffixless file all passed. Separately, scan-private on a directory that does not exist reports '0 errors, 0 warnings' with exit 0.

Fix: normalize both needles and haystack (strip Markdown markup) before matching, add the missing free-text fields, and record every skipped file as not_run so promotion blocks instead of passing. A missing scan target must be an error. Pairs with ue-2rsc (PDF scan no-op) - same class of fail-open.

## Notes

Fixed on claude/ue-contracts, pushed as fast-forward b37b665..8ad7dbf (PR #2), each fix with a seeded test that failed before it. Coordinator re-ran all four CI gates on the pushed head (check_bundle 7/0, reviewed-copy 20/0, lint clean, pytest 176 passed 2 skipped) and independently probed the scan. Close on merge of #2.
