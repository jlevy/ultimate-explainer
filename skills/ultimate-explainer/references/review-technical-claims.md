# Review Technical Claims

Use this recipe to check the original or explainer for substantive issues.
Start with an identified revision and its relevant evidence.
State the scope of the review.

1. Identify the central claims and the assumptions, quantitative examples, and
   comparisons they rely on.
   Assess the claims from the source and evidence before reading the writer’s verdict.
   Record your first judgment and its limits.
2. Check whether each cited passage supports the assertion at its stated strength.
   Reproduce central calculations or checks when feasible.
   Inspect exact statements and premises when the work relies on a formal proof or test.
   Try the strongest plausible counterexample or alternative interpretation.
   For a finite coverage claim, compare the expected and checked case identities and
   premise dependencies.
   Matching totals alone can hide omitted cases, duplicates, or circular reliance.
3. Read as a leading expert in the subject would.
   Ask whether the precise statements, derivations, evidence and placement in prior work
   make a satisfactory technical account.
   Check boundary cases, implicit assumptions, distinctions a simplified example may
   hide, and the strongest substantive objections.
   Check that an expert can reach the exact statement and its evidence directly.
   When available and authorized, ask an independent domain expert to perform or recheck
   this pass. Otherwise use a strong available model in a fresh context when possible,
   identify it as an expert-perspective model review, and flag points that warrant a
   qualified human reviewer.
   Record the scope and basis of the reviewer’s expertise.
4. Record findings with a locator, evidence, consequence, and suggested correction or
   test. Rank findings by consequence.
   Reconcile disagreements with the author or integration owner and retain credible
   unresolved objections.

If computation carries a central claim, list the premises or obligations and what
discharges each. Distinguish search or discovery, checks on retained files and their
joins, fresh replay of a component, and a full rerun where available.
Name the shared data, code or primitives, method and assumptions behind claims of
independence.
When feasible point to a small replay bundle with the scoped claim, inputs,
checker, reader-runnable command, prerequisites, and expected domain output as well as
exit status. Explain what it checks, what remains, and who produced it.
A bundle produced by the source authors enables an outside check.
Report independent confirmation only with evidence of the check and who performed it.

Deliver a critical review.
Distinguish checks you ran, upstream checks you inspected, and claims that remain
unverified. Changes to the original go to its author as findings unless editing that
source is in scope.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
