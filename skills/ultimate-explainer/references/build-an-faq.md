# Build an FAQ

Include an FAQ in a full explainer unless the user opts out.
Run this recipe alone when asked.
Start with the reader brief, a coherent draft or existing source, the available evidence
records, and any questions from the explanatory and correctness passes.

1. Read as an intelligent reader seeing the subject for the first time.
   Collect the questions that affect their next step.
   Ask what problem the work tackles, what it establishes, why it matters, what it
   assumes, and where it stops.
   Add specific technical questions that address likely confusions between terms, cases,
   methods, or evidence.
   Use reader questions, review findings, and observed misunderstandings when available.
   Treat a model’s proposed questions as candidates.
2. Keep the questions that a reader can recognize and look up.
   Put foundations and scope first, then group technical questions by subject where a
   group helps navigation.
   Use plain question headings and stable IDs.
   Combine duplicates. Leave prerequisites essential to the main argument in the main
   text.
3. Begin each entry with the supported answer or a plain statement of what remains open.
   Explain the distinction and link to the exact explainer passage, glossary entry, or
   cited evidence. Preserve required assumptions and claim boundaries.
   Use the four statuses below.
   Show a text status beside every open question.
   Render the open labels as Incomplete, In progress, and Needs clarification.
   Use ordinary Markdown and the shared publication styles.
4. Send factual answers and technical distinctions through the correctness and citation
   audit. Check that a first-time reader can find the answer and that an expert can
   verify its scope. Move a central missing premise back to the main draft for repair.
   Use [Track Clarifications](track-clarifications.md) for consequential questions the
   available evidence cannot settle.
   Keep author exchanges, private IDs, and working notes out of the public artifact.
   Publish only approved reader-safe wording for an unresolved item.

| Status | When to use it |
| --- | --- |
| `answered` | The evidence supports the scoped answer. Link it to the explanation or source. |
| `incomplete` | Part of the question can be answered. Give that part and state what remains unanswered. |
| `in-progress` | A named check or piece of work is underway. State its scope and what a result could settle. |
| `needs-clarification` | The source or brief leaves a material issue ambiguous. State the ambiguity and what would clarify it. |

Deliver a reader-facing FAQ in Markdown and include it as a separate view when building
the selected editions.
Use the same navigation and reading styles as the Review.
An unresolved FAQ item does not establish a claim or satisfy a release gate for a
central defect. When a revision changes an answer or its supporting evidence, recheck it
and update the visible status while preserving the question’s link.
[Evidence and Run Records](evidence-and-run-records.md)

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
