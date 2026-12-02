# Improve by Adversarial Review

Use this recipe for a full explainer or for any selected subset of its review passes on
an existing edition.
Start with an identifiable reading draft, its reader brief, and the current source and
evidence records. Respect review-only requests.
Record findings without editing the manuscript when the user asks only for review.

## Run the Review Passes

Give the explanatory and correctness reviewers the same draft and distinct tasks.
Reconcile their findings and revise the draft before the final citation and
cross-reference audit.
The expository presentation pass can run alongside that audit or after it.
Reopen affected citation and cross-reference checks when presentation edits move
targets, change a claim, or change its link or context.
When delegation is authorized, use independent reviewers and give the explanatory pass
to a strong available model such as Astra or Fable.
Otherwise, use separate contexts where available and record the actual method.
Classify simulated reader evidence as a model observation.
Withhold earlier verdicts until first findings are recorded.

1. **Explanatory quality.** Read the main path from the first paragraph to the final
   claim as a reader who is “100% intelligent and 100% ignorant” of the subject, with
   only the background named in the brief.
   Read figures, examples, and links when the text offers them.
   At each point of friction, capture the exact question in the reader’s voice, the
   first location where it arises, the prerequisite or connection missing there, and
   what the reader cannot understand or do as a result.
   Look for unexplained motivation, terms and notation first used without support, jumps
   between ideas or steps, examples without a takeaway, and unexplained assumptions or
   limits. Save each question before reading ahead.
   If it is answered later, record where and whether the reader needed it sooner.
   Pass recurring or consequential questions to [Build an FAQ](build-an-faq.md) if
   selected. Include first-visit questions and precise technical confusions.
   Repair missing prerequisites in the main reading path first.
   Ask for answers to a worked example or a comparable new case where applying a rule is
   the reader task.

2. **Correctness.** Follow [Review Technical Claims](review-technical-claims.md) against
   the original and the current draft.
   Independently check precise statements, assumptions, derivations, calculations,
   empirical scope, implementation or proof correspondence, and what each citation
   supports. Try plausible counterexamples.
   Mark evidence as inspected, reproduced, formally checked within a stated scope, or
   unresolved as applicable.
   Report every material error with evidence and consequence.
   Include the expert read specified by the technical recipe.
   An expert must be able to evaluate the precise treatment and a newcomer must be able
   to follow its reasoning.
   Apply the same claim boundaries and level of factual care in both paths.
   Editorial preferences belong to the other passes.

3. **Presentation.** Apply the
   [Common Doc Guidelines](https://github.com/jlevy/practical-prose/blob/main/docs/common-doc-guidelines.md)
   to every durable document written for the run.
   Apply the relevant
   [Practical Prose guidelines](https://github.com/jlevy/practical-prose/blob/main/docs/practical-prose-guidelines.md)
   to each document’s audience and purpose.
   Use [Review Structure](review-structure.md) for hierarchy and the ladder of
   inference. Use [Edit and Evaluate](edit-and-evaluate.md) for the language and form
   pass. Check headings, terminology, captions, meaningful link labels, citation
   placement, navigation, typography and figure legibility against the intended editions
   and the host design system.
   Check navigation from first arrival and on return.
   From the opening, locate both the foundations and the precise result.
   Then return by contents, bookmark, or saved link and recover a sought passage in
   context. Check that headings and link labels distinguish destinations.
   Flag a wrong placement or misleading visual independently of the underlying claim’s
   correctness. Verify rendered findings in the selected web, Markdown, and PDF outputs
   when built.

4. **Citations and cross-references.** Assign a dedicated reviewer when delegation is
   authorized. Give them the revised snapshot, source inventory, claim and term records,
   and any crosswalk. Audit citation completeness and accuracy, and check internal and
   external links. Identify material claims or quotations without support, check that
   references resolve to the intended version and precise passage, and read each cited
   passage needed for a material assertion.
   Record inaccessible sources or ambiguous locators.
   Check that descriptions and brief summaries match what the cited content says.
   Check headings, definitions, figures, results, and companion links for correctly
   named destinations and working returns where expected.
   For code, Lean, and other technical inputs, follow
   [Build a Crosswalk](build-a-crosswalk.md) to check the meaning and scope of each
   material mapping from informal idea to exact source or evidence and back as
   appropriate. Record where a connection is direct, inferred, partial, or missing.
   Check that citations and links survive in the built editions.
   When an FAQ is selected, verify its answer scope, source targets, and open statuses
   as part of the audit.
   Use the [citation and evidence records](evidence-and-run-records.md) and divide the
   work into independent checks so a later validator can reuse the inputs and recheck
   only what changed.

## Repair and Retest

1. Record each finding with an ID, pass, artifact revision and locator, question or
   failure, consequence, available evidence, and suggested repair.
   Link affected glossary records, claims, figures, or editions where relevant.
   Use `review-adversarial-<slug>.md` when writing a separate report.
   Use [Track Clarifications](track-clarifications.md) for consequential questions the
   available material cannot resolve.
2. For each reader question, choose the smallest repair that gives the reader what they
   need when they need it.
   Reorder prerequisites or part boundaries, introduce the missing concept or notation,
   add or correct a cited glossary entry and link its useful occurrence, or supply an
   example, bridge or intermediate step in the text.
   Put a lengthy optional derivation or tangent in a companion section or cite an
   authoritative source you have read.
   At the point of use, summarize what the cited material explains in one or two
   sentences, why it matters here, and link the relevant page, section, theorem, or
   example. Keep enough of any essential premise or reasoning in the explainer for the
   reader to evaluate the main claim.
3. On an edit request, apply the repairs in scope.
   Give each material finding a disposition with a reason.
   Ask the author a focused question or narrow the claim if the evidence cannot settle
   it. Recheck revised claims, terminology, links, diagrams, and dependent outputs.
   Have a reviewer retrace a changed reading path from the relevant prerequisite, or
   reread the full draft after broad reordering.
   For an application task, use a comparable unfamiliar case without hints.
   After a substantive technical correction, rerun the expert challenge or proof check
   and confirm the expert’s route still reaches the updated support.
   Compare what the newcomer learned with the expert’s verified version of the same
   claim. A repair fails if it hides a necessary assumption or technical distinction, or
   requires knowledge the reader has no route to acquire.
   Give each finding an observable retest for its reading path.
   Check an unchanged passage where a repair could cause collateral edits.
4. Repeat only where a material finding remains, a change introduced a new one, or a
   dependency changed. Reaudit affected source links after fixes and use the current
   artifact revision for disposition.
   Close a material finding only when the recheck demonstrates the fix, or record the
   remaining limitation or question and its effect.
   A full release stays in review if either reading path has an unresolved central
   defect. When the requested scope or available evidence prevents further work, deliver
   the located open findings and the checks still needed.

Deliver the revised draft when authorized and a review record with evidence,
dispositions and retest results.
Report the review method, what remains unresolved, and which edition was checked.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
