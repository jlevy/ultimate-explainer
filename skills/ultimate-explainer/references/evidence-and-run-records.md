# Evidence and Run Records

Keep structured values in YAML and reader-facing reasoning in Markdown.
Use stable IDs for source, claim, and glossary records and give each material
correspondence a source locator.
Store observations about a cited passage or check at the revision where they were made.

| Record | Values to keep |
| --- | --- |
| Source | ID, canonical URL or local pointer, revision or access date, locators, access and reading status, and relevance when considered |
| Claim | ID, scope, assumptions, evidence and locators, evidence status, and any unsupported inference or remaining check |
| Glossary term | ID, label, defining sentence with Markdown emphasis, and cited source locators, with displayed alternates, search aliases, notation, or related terms as useful |
| Crosswalk | Stable link ID, claim and target IDs, pinned locators, relation and direction, abstraction levels, assumptions, basis, explicitness, coverage, and verification status |
| FAQ entry | Stable question ID, subject group, public question, status, supported answer or known portion, source and explainer locators, outstanding point if open, and checked revision |
| Citation or link check | Stable check ID, citing artifact revision and locator, claim ID or navigation purpose, expected target and locator, source ID and revision, verdict, evidence or reason, and review method |
| Review finding | ID, owning pass, affected records, revision and locator, question or failure, consequence, evidence, proposed repair, disposition, and retest result |
| Clarification | Stable ID, kind, state, snapshot, question, consequence, checked evidence, affected IDs, blocking IDs, and the relevant request, resolution, or revisit condition |
| Run and edition | Selected recipes, inputs and versions, artifact paths, dependency links, checks with status, edition and build identities, and publication details when applicable |

## Cite the Exact Support

Put a named citation or footnote beside the statement it supports.
Follow the project’s citation style consistently.
A short reference to the whole work can support a claim about the work as a whole.
For precise claims, link the page, section, theorem, table, figure or data field needed
to check them.
For code, use a commit permalink to the relevant path and line range, such
as `blob/<full-commit>/<path>#L20-L31`. Cite the range that supplies the warrant.
For Lean add the fully qualified declaration name, module, and checked revision.
Tie a test or runtime claim to the exact case and recorded conditions.
Give further-reading citations a brief explanation of what the passage answers and why
it matters here. Use Softschema source IDs and locators to supply the same links to
Markdown, HTML, PDF and generated views.

## Make Citation Checks Independent

Keep one reviewable check per claim-to-evidence link or navigation target.
Supply the checked statement in context, scope or assumptions, expected relationship,
target excerpt or locator, and both revisions.
Keep internal links checkable relative to the published root.
Let checkers report `supported`, `partial`, `unsupported`, or `unverified` for evidence,
and record whether navigation reaches the intended target.
An HTTP success code or an existing heading establishes reachability only.
Keep the reason and the evidence consulted with the verdict.

Use resolver and structural checks for IDs, paths, anchors, and versioning.
Where delegation is authorized, batch independent citation comparisons by source and
revision and let a fast available model compare each claim with the relevant excerpt in
parallel. Ask it for a located verdict and reason per check.
A strong reviewer examines central inferences, partial or unsupported evidence,
ambiguous targets, disagreements, and unavailable sources.
Sample accepted routine checks.
Keep unreviewed items visible and invalidate affected checks if the claim, source,
locator, or relative route changes.

Keep evidence status and inference separate.
Evidence status describes how a claim was established, such as reported, derived,
reproduced under stated inputs, or formally checked within a stated scope.
The
[Practical Prose guidelines](https://github.com/jlevy/practical-prose/blob/main/docs/practical-prose-guidelines.md#r1-discipline)
order the writer’s reasoning from observation through judgment and interpretation to
implication. Support each material move or state its assumption.

Use the
[Softschema specification](https://github.com/jlevy/softschema/blob/main/docs/softschema-spec.md)
to bind the handoff fields.
Validate stable payloads with `softschema validate --require structural`. Check ID
uniqueness and cross-record references separately.
Record which checks ran and their results.
Inspect whether a citation or reproduction actually supports the claim at its stated
strength.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
