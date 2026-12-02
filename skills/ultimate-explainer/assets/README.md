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
Pass the working directory that holds the run’s `clarifications.md` with `--work`. If
the register is kept apart from the public records, for example outside a public
repository, also pass the public records directory with `--records`; a register found
there is scanned too.

```bash
uv run scripts/records.py scan-private out/staging --work work/ --sentinel PRIVATE-SENTINEL
uv run scripts/records.py scan-private out/staging --work private/ --records work/
```

The scan checks the register’s structure first, since it decides what is public, and
reports each problem as an error: the register must declare the
`ultimate_explainer:ClarificationRegister/v1` contract and hold only an `items` list of
items with IDs and known fields.
Anything a problem leaves in doubt stays private.
Item IDs and every text field are private, and so are YAML comments, the title, and the
Markdown body. `kind` and `state` count as public only with a value the contract allows,
an ID field only for entries that name a public record (or, for `affects` and `blocks`,
a gate), and a reader note only when `reader_note_approved` is the boolean `true`. A
snapshot counts as public when every word in it names something public, such as a source
and its revision; any other word in it stays private.

Each private field is looked for as a whole, and all register text by each sentence,
table cell, and line with at least 20 letters and digits, and by each link target, URL,
and email address in it.
Text the public records already hold, on word boundaries, is public and not looked for,
so a register can quote a claim or name a public URL; IDs and sentinels are always
looked for. Put anything shorter but sensitive in a record field or pass it as
`--sentinel`. The scan compares letters and digits only, after decoding entities and
escapes and folding Unicode forms and case, so punctuation, dashes, quotes, markup, and
line breaks never hide a leak.
Needles of 20 or more letters and digits match anywhere; shorter ones, such as IDs,
match whole words only.
It reads every output file as UTF-8 text, and PDFs through poppler’s `pdftotext`, and it
scans each file’s path too.

The scan fails closed.
A missing output or working directory is an error.
A working directory without `clarifications.md` is a warning for a scan and an error for
promotion. A file the scan cannot read, such as an image, a file in another encoding, a
PDF without `pdftotext`, or a linked directory, is reported as not run, and so is a
folder it cannot list and a register that yields nothing to look for.
Not run blocks promotion.
Every command exits 0 when every check passes, 1 when a check fails, 2 for usage or
input errors, and 3 when nothing failed but something was not run.

Replace the last complete edition only after every recorded check passed and the scan is
clean. The manifest must record at least one check, since it is the only evidence that
the edition passed. On failure the prior edition stays in place.
Promotion needs the run’s register: pass `--work`, or `--no-register` to declare that
the run keeps none.
A working directory without a register is an error, never “nothing is
private”, and `--no-register` with a register present is a contradiction.
Promotion copies staging beside the edition, following links so the published bytes are
the bytes the scan read, and swaps it in by renaming, so staging can sit on another
filesystem, and a failed swap puts the prior edition back.
Staging inside the edition’s `.previous`, `.incoming`, or `.outgoing` folder is refused.
The replaced edition is kept as `<edition>.previous`:

```bash
uv run scripts/records.py promote out/staging out/edition --manifest work/manifest.yaml --work work/
```

The scan and the copy are separate steps, so nothing may write to staging while it is
promoted.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
