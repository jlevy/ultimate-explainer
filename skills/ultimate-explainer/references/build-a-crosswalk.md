# Build a Crosswalk

Use this recipe when readers need to trace the correspondence between an argument and
another representation.
Start with a claim list and the available targets, such as theorem declarations, source
passages, tests, data, or experiments.

1. Give each claim a stable ID and its exact source locator.
   State the target’s assertion or behavior and its scope.
   Link directly to the target at the checked revision.
   For repository-only input, trace the explainer’s claim to its source and check
   without assuming a manuscript.
2. For each material correspondence, name the source and target levels and what the link
   asserts. An informal intuition may illustrate a precise result, a public interface may
   delegate to code, a theorem may formalize one part of a claim, and a test may
   reproduce behavior under stated inputs.
   Give each end a stable locator and record the relation, direction, assumptions, and
   checked revision. State full, partial, or missing coverage and whether the connection
   is explicit in the source or inferred.
   Explain the warrant for an inferred relation.
   Distinguish module imports from declaration-level proof dependence, implementation
   from a passing test, and measured evidence from a general guarantee.
   Report checks run and upstream results inspected separately.
3. Produce a table that can be read in either direction.
   Add filters or a dependency figure when they help readers find a relationship.
   Keep the static text or table usable in print and without scripts.

Deliver crosswalk records and a readable view.
If a few named links let readers trace all material relationships, use them directly.
Check reachability and meaning independently.
For a final audit, sample navigation in both directions as appropriate and confirm each
central claim-to-evidence edge at its declared granularity.
Record missing or ambiguous edges and preserve qualified partial matches.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
