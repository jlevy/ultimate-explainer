---
name: ultimate-explainer
description: Explain, adversarially review, or revise a technical paper, codebase, or Lean project. Use the full workflow or select a recipe for reader, correctness, presentation, or citation and cross-reference review, source and prior work, an FAQ, a cited glossary, proofs and code crosswalks, visuals, or web and PDF editions.
---
# Ultimate Explainer

Help the reader understand the problem, follow the work’s main argument, and check what
the evidence supports.
Identify the intended reader, the source revision, and the requested outputs.
Give newcomers the prerequisites in time and give experts direct routes to the formal
claims, assumptions, derivations, and evidence.
Use the reader’s stated background when choosing what the main path develops.
Provide a route to learn each prerequisite the central argument assumes, and keep its
exact technical content easy to find on first visit or return.

## Select Recipes

Follow the user’s selection.
For a full new explainer, recommend steps 1–6, including the FAQ unless the user opts
out. An FAQ can also be requested on its own.
Open only the recipe references needed for the run.
Reuse existing outputs after checking their versions and relevance.
When an essential input is missing, tell the user what the available evidence supports
and which requested output is partial.

| Order | Recipe | Use it to |
| --- | --- | --- |
| 1 | [Prepare Sources](references/prepare-sources.md) | Make the source material readable and traceable, including repository source maps. |
| 2 | [Research Context and Evidence](references/research-context-and-evidence.md) | Explain prior work and match central claims to evidence. |
| 3 | [Write the Explainer](references/write-the-explainer.md) | Build a first-principles paper around the problem, mechanism, and result. |
| 4a | [Build a Glossary](references/build-a-glossary.md) | Define domain terms in context and link to their sources. |
| 4b | [Build a Crosswalk](references/build-a-crosswalk.md) | Map claims to source passages, code, proofs, or experiments. |
| 4c | [Explain Visually](references/explain-visually.md) | Compare graphic formats and choose how many the teaching tasks need. |
| 4d | [Build an FAQ](references/build-an-faq.md) | Answer first-read and technical questions and mark gaps explicitly. |
| 5a | [Review Technical Claims](references/review-technical-claims.md) | Check the original or draft and give the author actionable findings. |
| 5b | [Review Structure](references/review-structure.md) | Check the outline, reader tasks, and ladder of inference before production. |
| 5c | [Improve by Adversarial Review](references/improve-by-adversarial-review.md) | Review the draft as a newcomer, correctness auditor, presentation reviewer, or citation and cross-reference auditor. Repair and retest findings in scope. |
| 5d | [Edit and Evaluate](references/edit-and-evaluate.md) | Improve prose and check how well it serves the intended reader. |
| 6 | [Build Local Editions](references/build-local-editions.md) | Package the selected views as HTML, PDF, Markdown, and data downloads. |
| Optional | [Publish to GitHub Pages](references/publish-to-github-pages.md) | Stage or publish a checked bundle at an authorized destination. |
| Return | [Revise an Explainer](references/revise-an-explainer.md) | Apply new guidance or a new source revision and reconcile earlier checks. |

For a codebase or Lean project, use [Read a Repository](references/read-a-repository.md)
with source preparation.
Use [Track Clarifications](references/track-clarifications.md) when an unresolved
question could change the explanation.

A technical review of the original can run alongside drafting.
Develop companion views in parallel once their inputs are stable.
Use the first-reader findings to refine the FAQ before the final citation audit.
Ask about involvement in visual choices at intake when preferences are missing.
Run adversarial review on the first coherent draft before building editions.
Reuse independent technical and structural review results when they cover the same
snapshot and scope. If the user requests one review pass, run that pass and report its
scope. Rerun affected checks after revisions.
Keep editions local by default.
A live release requires the user’s authorization for the destination and files.

## Carry Evidence Across Recipes

Use the [evidence and run records](references/evidence-and-run-records.md) to keep
citations, definitions, findings, crosswalks, and editions in sync.
Attribute claims to the original or to the explainer.
Give each significant inference its own warrant.
Report what was checked, by whom, and at what source revision.

When delegation is available and authorized, assign authoring and independent review to
different agents. Use a strong available model for relevance and substantive writing.
Give a reviewer the claim and evidence before disclosing the writer’s verdict.
Name the actual review method in the result.

## Deliver the Requested Work

Apply
[Common Doc Guidelines](https://github.com/jlevy/practical-prose/blob/main/docs/common-doc-guidelines.md)
to every durable document you author and the relevant
[Practical Prose guidelines](https://github.com/jlevy/practical-prose/blob/main/docs/practical-prose-guidelines.md)
according to its purpose and reader.
Use the host’s formatter and check the selected editions against the authored source.

Link the requested outputs, say what you verified, and identify material open findings
or unavailable sources.
Report the relevant source revision and edition.
Use the repository’s normal release process for any authorized publication.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
