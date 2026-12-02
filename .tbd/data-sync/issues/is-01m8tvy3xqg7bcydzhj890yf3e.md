---
type: is
id: is-01m8tvy3xqg7bcydzhj890yf3e
title: Crosswalk checks accept mismatched links, including a proof dependency justified only by an import
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T07:54:03.574Z
updated_at: 2026-12-02T07:54:03.574Z
---
Found by the live pilot (P5) probing both the pinned (769885e) and fixed (8ad7dbf) records.py on real crosswalk records. Both checkers return 0 errors on:
(c) a FALSE declaration-level proof-depends-on whose only justification is a module import. This is precisely the error the build-a-crosswalk recipe warns about, and the real pilot nearly made it: the module import, the claim register's depends_on and a docstring all suggested a dependency, and only 'grep -nw ciphertextDistribution_eq NativeSignPrivacy.lean' (exit 1) showed there is none. The checker validates proof-depends-on by END KINDS only, and a checked absence has no record.
(f) partially-formalizes with a DATA target and full coverage.
(g) a 'checked' link citing a NAVIGATION check (p1fs-nav-01) as its evidence.
(h) a Lean end whose source_id is the replay JSON.
Caught correctly by both: proof-depends-on needs Lean at both ends; imports relates modules; full coverage conflicts with scope_difference; unknown check id.
Fix: cross-check relation against end kinds and source kinds; require that a 'checked' link cite a citation check of the right kind (evidence, not navigation); give proof-depends-on a required basis (the use site, e.g. file:line where the dependency is referenced) so an import alone cannot satisfy it. Seeded tests for c, f, g, h.
