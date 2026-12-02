# Record Assets

Templates, compiled Softschema contracts, and a cross-record checker for the records
described in [Evidence and Run Records](../references/evidence-and-run-records.md).
Use them when a run keeps structured records.
A run that needs no records, such as a short glossary-only request, can skip them.

## Start a Working Directory

Copy [`work/`](work/) into the project, for example as `work/`, and keep the `schemas/`
subdirectory beside the records so each file’s `softschema.schema` binding resolves.
The templates hold one small fictional example that passes every check.
Replace its content and delete the files the run does not need.

| File | Contract | Holds |
| --- | --- | --- |
| `sources.yaml` | `ultimate_explainer:SourceRegister/v1` | Sources considered, with revision, access, and relevance |
| `claims.yaml` | `ultimate_explainer:ClaimRegister/v1` | Claims with scope, evidence, evidence status, and inference rung |
| `citation-checks.yaml` | `ultimate_explainer:CitationChecks/v1` | One verdict per claim-to-evidence link or navigation target |
| `glossary.yaml` | `ultimate_explainer:Glossary/v1` | Cited terms with an emphasized defining sentence |
| `crosswalk.yaml` | `ultimate_explainer:Crosswalk/v1` | Correspondences with two pinned ends, relation, and coverage |
| `findings.yaml` | `ultimate_explainer:ReviewFindings/v1` | Located findings with repair, disposition, retest, and method |
| `faq.yaml` | `ultimate_explainer:Faq/v1` | Public questions with one of four statuses |
| `clarifications.md` | `ultimate_explainer:ClarificationRegister/v1` | The private working register; never published |
| `manifest.yaml` | `ultimate_explainer:RunManifest/v1` | Recipes, inputs, artifacts, checks, and their dependencies |

Quote revision strings that YAML could read as numbers, such as `'0123456'`.
`softschema repair FILE` does this and reports each change.

## Validate

Structural validation, one file at a time:

```bash
softschema validate work/glossary.yaml --require structural
```

Cross-record checks with [`scripts/records.py`](scripts/records.py), which declares its
own pinned dependencies for `uv run`:

```bash
uv run scripts/records.py check work/
```

It checks ID uniqueness across files, references between records, the glossary’s bold
grammar, status rules (a resolved clarification needs a resolution; an open FAQ entry
needs its outstanding point; a fixed finding needs a passing retest), the distinction
between module imports and proof dependencies, and the manifest’s dependency graph.
A reference never passes for want of its index: citing a source without `sources.yaml`,
or naming a glossary or FAQ group without a `groups` map, is an error.
Source relationships must name known sources, and a recipe’s `reused` list must name
inputs, artifacts, or checks in the manifest.
A reviewer still judges whether evidence supports each claim.

## Revise and Rebuild Safely

List what a change makes stale, by input ID or by comparing manifests:

```bash
uv run scripts/records.py invalidate work/manifest.yaml --changed in-source
uv run scripts/records.py invalidate work/manifest.yaml --previous prior/manifest.yaml
```

Scan built output for private working text before release.
The scan looks for every value in the register except kinds, states, record IDs, and
approved reader notes, for each body line with 24 or more characters of text, and for
any `--sentinel` you pass.
A snapshot that names a revision the other records hold counts as public, since editions
print source revisions.
It compares text with HTML tags, entities, Markdown markup, typographic quotes and
dashes, spacing, and case removed, so a leak matches however it was rendered:

```bash
uv run scripts/records.py scan-private out/staging --work work/ --sentinel PRIVATE-SENTINEL
```

The scan fails closed.
A missing output or working directory is an error.
Without `--work`, or when the working directory has no `clarifications.md`, it looks for
the sentinels only. It reads every output file as UTF-8 text, and PDFs through poppler’s
`pdftotext`. A file it cannot read, such as an image, a file in another encoding, a PDF
without `pdftotext`, or a linked directory, is reported as not run, and so is a register
that yields nothing to look for.
Not run blocks promotion.

Replace the last complete edition only after every recorded check passed and the scan is
clean. The manifest must record at least one check, since it is the only evidence that
the edition passed. On failure the prior edition stays in place.
Promotion copies staging beside the edition and swaps it in by renaming, so staging can
sit on another filesystem, and a failed swap puts the prior edition back.
The replaced edition is kept as `<edition>.previous`:

```bash
uv run scripts/records.py promote out/staging out/edition --manifest work/manifest.yaml --work work/
```

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
