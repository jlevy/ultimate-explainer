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
| `clarifications.md` | `ultimate_explainer:ClarificationRegister/v1` | The private working register, with any public text it quotes declared in `quotes`; never published |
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
Pass the working directory that holds the run’s `clarifications.md` with `--work`, and
the public records directory with `--records`. They are the same folder when the
register sits beside the records; keep the register outside any public repository and
pass the two separately.
A register found in the public records directory is scanned too.

```bash
uv run scripts/records.py scan-private out/staging --work work/ --records work/ --sentinel PRIVATE-SENTINEL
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
a gate), and a reader note only when `reader_note_approved` is the boolean `true`.

Each private field is looked for as a whole, and all register text by each sentence,
table cell, and line with at least 20 letters and digits, and by each link target, URL,
and email address in it.
Record files never make register text public: a record that quotes the register is
working material, not a source.
Only two kinds of text go unscanned, and the scan names each in a warning:

- Text that is exactly an identifier the public records directory holds: a record ID, a
  revision or SHA, a URL or one of its segments (such as a repository or file name), a
  file path, a line range, a locator, or a source title.
  The FAQ, the glossary, and other published records count only for their record IDs.
- Text inside a quote the register declares in an item’s `quotes` list.
  Each quote must appear in the public records (other than published ones) or in a view
  source passed with `--public-text`; otherwise it is an error and stays private.

A snapshot is looked for as a whole unless every word in it belongs to a public
identifier, such as a source and its revision, or to a run that a public record’s own
snapshot holds together with a revision or line range; a label-like word in it that
names nothing public, such as `draft-v3-private`, is looked for alone too.
IDs and sentinels are always looked for.
Put anything shorter but sensitive in a record field or pass it as `--sentinel`.

The scan compares letters and digits only, after decoding entities and escapes and
folding Unicode forms and case, so punctuation, dashes, quotes, markup, and line breaks
never hide a leak.
Needles of 20 or more letters and digits match anywhere; shorter ones,
such as IDs, match whole words only.
It reads every output file as UTF-8 text, and PDFs through poppler’s `pdftotext`, and it
scans each file’s path too.

The scan fails closed.
A missing output or working directory is an error.
Without a register, a scan is not run and promotion is an error, never “nothing is
private”. A file the scan cannot read, such as an image, a file in another encoding, a
PDF without `pdftotext`, or a linked directory, is reported as not run, and so is a
folder it cannot list and a register that yields nothing to look for.
Not run blocks promotion.
Every command exits 0 when every check passes, 1 when a check fails, 2 for usage or
input errors, and 3 when nothing failed but something was not run.

Replace the last complete edition only after every recorded check passed and the scan is
clean. The manifest must record at least one check, since it is the only evidence that
the edition passed. On failure the prior edition stays in place.
Promotion needs the run’s register in `--work`. Only a run that never kept a register
may say so with `--no-register`, and the declaration is refused when a register, by name
or by its contract header, sits under or beside the working, public records, or manifest
folders. Promotion first copies staging beside the edition, following links, then checks
and scans that copy and renames it into place, so the published bytes are exactly the
bytes checked and a write to staging during promotion cannot reach the edition.
Staging can sit on another filesystem, and a failed swap puts the prior edition back.
Staging inside the edition’s `.previous`, `.incoming`, or `.outgoing` folder is refused.
The replaced edition is kept as `<edition>.previous`:

```bash
uv run scripts/records.py promote out/staging out/edition --manifest work/manifest.yaml --work work/ --records work/
```

Promote a KPress edition with `editions/check.py --promote` instead (see below), which
also takes `--manifest`. Only `check.py` can verify KPress’s binary fonts against the
installed package, so the standalone command above refuses any edition that ships them
whenever a register or sentinel is in scope.
Use it for editions without renderer binaries.

## Build and Check Local Editions

[`editions/build.py`](editions/build.py) renders each view with KPress 0.3.13 into a
fresh directory: one HTML page per view in a shared tabbed shell, the authored Markdown,
a PDF for views marked `pdf: true`, approved data downloads with an index, and
`build.json` with file digests.
It generates the Glossary and FAQ views from `glossary.yaml` and `faq.yaml`, and each
term or question heading carries its record ID as its `<h3 id>`, so a reworded heading
keeps its links.
Copy [`editions/edition.example.yaml`](editions/edition.example.yaml) to
start a config.

```bash
uv run editions/build.py edition.yaml --out out/staging --pdf
uv run editions/check.py edition.yaml out/staging --browser --promote out/edition
```

PDF printing and browser checks need Chromium; pass `--chromium PATH` to use an
installed browser. [`editions/check.py`](editions/check.py) checks tabs, links and
anchors, root-absolute URLs that would break a project base path, FAQ opt-out,
`noindex`, digests, PDF outline and link annotations, and private data.
With `--browser` it serves the bundle under `base_path` and checks phone and wide
layouts in both themes, with and without scripts, with reduced motion; a no-script deep
link to each view’s last heading must land, once scrolling stops, with the heading
displayed, in view, and uncovered.
If it misses at first and lands only when the link is followed again on the settled
page, the check passes with a warning, so a misplaced first landing stays visible.

The private-data scan always runs, against the run’s register in `--work` if given, else
in the config’s `records` directory, and for the `--sentinel` strings.
The config’s `records` directory holds the public records, whose identifiers the
register may name; a register there is scanned too, so with `--work` naming another
register, both are scanned.
A quote the register declares may come from those records or from an authored view
source; the FAQ, the glossary, and approved data files are output to scan, never a
source of public text.
When the records live in a public repository, keep the register outside it and pass it
with `--work`:

```bash
uv run editions/check.py edition.yaml out/staging --work private/ --browser --promote out/edition
```

Without a register, promotion is an error and a check without `--promote` is not run
(exit 3). Only a run that never kept a register declares `register: none` in
`edition.yaml`, and the declaration is refused when a register, by name or by its
contract header, sits under or beside the config’s folder or the records folder.
With `--promote`, the command copies the output beside the edition, scans that copy and
checks its `build.json` digests, and renames it into place, so the published bytes are
exactly the bytes checked.
KPress’s fonts under `_kpress/` cannot be read as text, so such a file is exempt only
when its bytes match a file the installed KPress ships and that KPress is the release
`build.json` records.
The exemption fails closed: a changed or unknown file, or a missing or different KPress,
leaves the file not run, which blocks promotion, and text files there are scanned like
any other.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
