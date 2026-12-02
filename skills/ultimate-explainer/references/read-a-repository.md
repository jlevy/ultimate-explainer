# Read a Repository

Use this profile when readers want to understand what a codebase does or what a Lean
project establishes.
Start with the behavior or result the reader wants to understand.

1. Identify the revision, component, and public entry point or central declaration.
   Record relevant local edits and untracked inputs in the snapshot.
   Record the applicable project instructions, toolchain, dependency lock or manifest,
   target, and configuration.
   Preserve the source files as primary evidence.
2. Write a source map for the selected path.
   Cite the revision, path, and qualified symbol.
   Add a signature or source span when a name is ambiguous.
   Mark generated and external code at the boundary.
   Link scope-defining documentation and tests.
3. For software, follow one representative input through the entry point, state changes,
   output, and relevant failure path.
   Attribute intended behavior to the specification, implemented behavior to the code,
   and observed behavior to a recorded run with that input.
   Label a hand-worked trace.
   Give the reader a diagram or table when execution order, data flow, or dependencies
   are hard to follow in prose.
4. For Lean, cite each central declaration by module and fully qualified name.
   Give the exact statement and unpack its binders, hypotheses, typeclass assumptions,
   and conclusion. Connect the proof’s material steps to definitions and lemmas.
   Distinguish imports, observed proof dependencies, and correspondences proposed by the
   explainer. Compare the formal statement with the prose claim in both directions.
   Record stronger hypotheses, weaker conclusions, and claims with no identified
   counterpart.
5. Inspect build instructions before using them.
   Run project code or build hooks only in an authorized, isolated environment.
   Record the working directory, command, inputs, target, effective toolchain and
   dependency revisions, outcome, and relevant diagnostics.
   In Lean, record the requested toolchain and the effective Lean and Lake versions.
   Use the same execution boundary for editor integrations and interactive queries as
   for builds. Check the specific module or target and retain `#print axioms` output for
   each central declaration checked.
   Report standard logical axioms, additional assumptions, dependence on native
   evaluation, and direct or transitive `sorryAx` by declaration.
   Interpret native-evaluation axioms using the checked toolchain’s documentation and
   state the reliance on compiled evaluation.
   If a check cannot run, give the reason and continue with source inspection.
   [Validating a Lean proof](https://lean-lang.org/doc/reference/latest/ValidatingProofs/)
   ·
   [Lake reference](https://lean-lang.org/doc/reference/latest/Build-Tools-and-Distribution/Lake/)

Deliver the source map, the representative trace or proof map, and the available check
records. Cite what each check establishes at the recorded revision.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
