# Build a Glossary

Use this recipe to define the terms a reader needs to follow a technical work.
Start with the source, explainer, or term list and the relevant source locators.

1. Collect unfamiliar terms, symbols, aliases, and similarly named concepts that affect
   the argument. Identify where each should first be defined in the prose.
2. Give each entry a stable ID, a short defining sentence in the relevant sense, and one
   or more precise citations.
   Make the full term a grammatical part of the sentence and bold it at its first
   appearance. Reserve boldface in the sentence for the term and its displayed
   alternates. Bold the entire parenthetical, including `or` for a synonym.
   A **closed cochain (or cocycle)** has zero coboundary.
   Write an initialism without `or`, as in **Harmonic Cochain Problem (HCP)**. Keep the
   citation and any notation, example, usage note, or related term with the full entry.
   Flag uncertain definitions for review.
   [Common Documentation Guidelines §5](https://github.com/jlevy/practical-prose/blob/main/docs/common-doc-guidelines.md#5-formatting)
   ·
   [Holloway’s definition style](https://www.holloway.com/g/editorial-style#elements-of-a-definition)
3. Generate the readable glossary from the records.
   Link useful mentions to their entries and check that the links resolve.
   Use the same defining sentence and emphasis in the full entry, print, and any
   preview. In a series, record the owner and anchor for shared concepts and map aliases
   or symbols that differ by part.
   Check first use in rendered headings, captions, tables, and prose.
   A roadmap may name a later concept if it explicitly points to the definition.
   Automate the check only for a small set of material terms or symbols with reliable
   matchers. Keep definitions in the prose where readers need them to understand the next
   step.

Deliver the cited glossary and validated term records.
Check that central terms have entries and aliases resolve correctly.
Use a Markdown check to reject missing or extra bold spans or misformatted displayed
alternates. Read each defining sentence with its heading hidden.
Check that it stands alone, that the cited source supports its scope and sense, and that
the definition avoids explaining the term with itself.
Record any deliberate editorial exception with the term ID and the reason.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
