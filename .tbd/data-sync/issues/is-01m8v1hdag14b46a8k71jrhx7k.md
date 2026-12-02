---
type: is
id: is-01m8v1hdag14b46a8k71jrhx7k
title: "N1 BLOCKER (regression): record files vouch for register text, so register text quoted in faq.yaml or findings is published"
kind: bug
status: closed
priority: 1
version: 3
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
review: null
created_at: 2026-12-02T09:31:58.667Z
updated_at: 2026-12-02T18:26:21.190Z
closed_at: 2026-12-02T18:26:21.190Z
close_reason: "Fixed across layers 2 and 3, merged to main via #2 (6f4ff45) and #4 (9034fe5). Seeded tests failed before each fix; confirmed by the round-4 security review (YES-WITH-FOLLOWUPS) and by coordinator probes."
resolution: null
duplicate_of: null
---
Round-3 security review at 18c8ed9; reproduced by the coordinator via the reviewer's harness (/tmp/claude-0/secreview/r3/scripts/cases3.py): R1-faq-outstanding-quotes-register and P1-finding-quotes-register both promote with exit 0 and the leak in html/md (and pdf for P1). It is a REGRESSION introduced by the S2 false-positive design: records.py:837 drops any needle a record file contains, and records.py:907-944 builds that 'public text' from EVERY value in EVERY record file plus manifest.yaml, including the --work folders (1268-1272). So faq.yaml and glossary.yaml (which build.py PUBLISHES), working-only records (findings, sources, claims), and record files beside a privately kept register all silence the scan, with no warning. ad9b3fc caught R1 and P3. The coordinator accepted this design provisionally and flagged exactly this risk.
PRINCIPLE for the fix: nothing in the run's record files may vouch for register text. Exempt only identifiers that the PUBLIC records folder (never --work) contains: record IDs, revisions, source URLs and titles. Real quotations of public sources must be DECLARED in the register (a per-item quotes: list, a schema change) and verified to appear in a public source, else it is an error. faq.yaml, glossary.yaml and approved data files are scanned AS OUTPUT, never as vouchers. Warn for every needle not looked for, naming why.

## Notes

Round-4 fix pushed: layer 2 b6bc2c3 (PR #2), layer 3 85ecdea (PR #4), merged up to 666b847 (PR #5); 326 passed, 2 skipped. Coordinator re-ran the reviewer's harness on the merged head: R1, P1, P2, P3, P4, SN1 and A are each refused, with the leaked text named in every published file (P1 including the PDF). False positives: demo, live pilot and committed public evidence all scan clean; the pilot register needed no quotes: entry. Round-4 security review in progress. Close when it confirms the fix and #2/#4 merge.
