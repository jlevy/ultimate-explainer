# Build Local Editions

Use this recipe to turn existing manuscript and companion materials into reading
editions. Start with the selected Markdown, assets, approved data records, and a tested
KPress pin. Use
[Using KPress](https://github.com/jlevy/kpress/blob/main/.agents/skills/using-kpress/SKILL.md)
and KPress’s
[static publish runbook](https://github.com/jlevy/kpress/blob/main/docs/kpress-static-publish.runbook.md)
for the renderer’s shipped configuration and build procedures.

1. Use one Markdown source per prose view.
   Use the project’s design system or adopt a profile suited to its readers.
   For multiple independently revised papers, consider recording a sibling destination
   once as a document ID and anchor.
   Use the same small publication registry for series links and reading order when it
   removes duplication.
   Resolve targets for the assembled preview, hosted edition, and detached downloads and
   check their anchors in those outputs.
   The [Squares publication profile](publication-profile.md) is one option for technical
   papers. Use real links for separate reading views, indicate the current view, and put
   Markdown and PDF downloads in their own format row.
   Keep the prose centered as the contents rail changes.
   Preserve useful captions, glossary links, and footnotes across views.
   Give the selected FAQ its own URL and Markdown output in the Review’s shared shell.
   Show open statuses in plain text and include the same wording in any selected print
   edition. Omit the tab, output, and public records when the FAQ is disabled.
2. Render the approved views and data downloads to a fresh output directory.
   Publish only approved reader notes from the
   [clarification workflow](track-clarifications.md).
   Check the bundle and downloads for private working records.
   Use a readable print measure, static versions of important interactives, and
   clickable citation links.
   Keep the paper slug, edition, source revision, authorship, and tooling credits
   consistent. Build an offline HTML copy only when useful or requested.
3. Inspect mobile and wide web layouts, themes, keyboard and touch paths, and the
   no-script fallback. Open the PDF, check text and figure layout, and inspect external
   annotations. Verify anchors, downloads, and links at the intended base path.
   Record what passed and any unsupported feature.

Deliver the local bundle and manifest.
Use the existing KPress renderer and extension points before proposing a shared change.
For a shared KPress change, verify supported modes with KPress-owned fixtures.
Require zero added page bytes or requests for each optional feature on pages that do not
use it. Compare rendered output, manifests, and browser requests.
Keep project styling and upgrade checks with the consumer.
Before changing its pin, use the consumer’s fixtures to exercise the features it relies
on and record the old and new pins and the result.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
