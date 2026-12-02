---
type: is
id: is-01m8tvy4b7k1cv6nsvjk4mv6bg
title: Crosswalk/v1 semantics are undefined, and the two fixtures read them differently
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T07:54:04.006Z
updated_at: 2026-12-02T07:54:04.006Z
---
Pilot P5 gaps G-P5-1, 2, 3, 7, 8. The schema gives no meaning for its fields, and the hermetic fixtures DISAGREE: paper1-slice reads 'formalizes' as 'to formalizes from' with direction 'both', while lean-only reads imports/proof-depends-on as 'from R to' and marks a weaker Lean conclusion 'forward'. On the real 17-link pilot crosswalk every link is 'forward', so direction carries no information.
- G-P5-1: define how each relation reads and what direction means; reconcile the two fixtures.
- G-P5-2: an explicit link has no field for WHERE the mapping is asserted. The paper's own P1-N05 cites §3.6/§3.7 while the law it maps is in §3.8.
- G-P5-3: a target MORE GENERAL than its source cannot be recorded with full coverage, because the checker treats full coverage plus scope_difference as a conflict. Real cases: the Lean theorem needs no d>0; Bool versus sign representation.
- G-P5-7: every link needs exactly one claim_id, so Lean-structure links (digests to digestDistribution_eq, the extractor bound, the tape extension coins_recovery) had to borrow an unrelated claim ID or be dropped.
- G-P5-8: 'level' has no value for a precise manuscript statement.
