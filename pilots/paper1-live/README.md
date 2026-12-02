# Live Paper 1 Pilot: Fresh-Sign Slice

This directory is the retained record of the first live run of
`skills/ultimate-explainer/` on real research material.
The pilot took one section of the Paper 1 explainer in the homotopical-encryption
exploration of [jlevy/thinking](https://github.com/jlevy/thinking), the fresh-sign
one-time-pad section, and checked it against the upstream paper and Lean sources in
[what-social-construct/homotopical-encrypt](https://github.com/what-social-construct/homotopical-encrypt).
It ran in seven steps, P1 to P7 (beads ue-qgsf, ue-z979, ue-9fuq, ue-8r9l, ue-2x8j,
ue-ur55, and ue-rqb1), and it answers review D’s finding on jlevy/ultimate-explainer#5
that the skill had no pilot.

What this pilot is not:

- **Not the hermetic fixture.** `tests/fixtures/paper1-slice` stays the frozen version
  that the test suite runs.
  This pilot used live sources and a local environment, and nothing here is rerun by the
  tests.
- **Not the complete Paper 1 rebuild.** Bead ue-9tru requires that rebuild.
  This pilot is a vertical slice: one explainer section (lines 490-559 at thinking
  `31334f0`), 11 atomic claims, their sources, checks, crosswalk, review, and FAQ, and
  one local edition. The rest of Paper 1 was not converted, reviewed, or rebuilt.
- **Not a publication.** The pilot committed and pushed nothing to jlevy/thinking or
  upstream. Its clone had the push URL `NO-PUSH-ue-pilot-local-only`, and its records
  were uncommitted files ([p7-final-status](transcripts/p7-final-status.txt)). The
  edition was promoted only to a gitignored local directory.
  This directory is the durable copy of those records.

## Pins

| Item | Value | Shown in |
| --- | --- | --- |
| Upstream paper and Lean | `what-social-construct/homotopical-encrypt` at `eac922d4b54a6375f53bac0bb1522dec5c4dbd09`, detached, clean | [p1-setup](transcripts/p1-setup.txt), [p7-final-status](transcripts/p7-final-status.txt) |
| Exploration | `jlevy/thinking` at `31334f09f77b1e7ebb1e3668f180f76bb82afd28`, local branch `ue-pilot/p1-fresh-sign` | [p1-setup](transcripts/p1-setup.txt), [p7-final-status](transcripts/p7-final-status.txt) |
| Skill for P1-P5 | `skills/ultimate-explainer` at `769885ea7e03bb98e519a5e450da0cd7f8aed7d7`, unmodified | [p5-status](transcripts/p5-status.txt) |
| Skill for P6-P7 | `ad9b3fc2c2f8421e0c356b87ca54bab1525ee5d5`, unmodified | [p7-final-status](transcripts/p7-final-status.txt) |
| Comparison checker (P5 probes only) | `records.py` at `8ad7dbfb5ec1af59bbb7dc5d1063195f4054b8e5` | [p5-status](transcripts/p5-status.txt), [p5-probes](transcripts/p5-probes.txt) |
| Practical Prose guidance | `ec876e5deafea7c2171c58dc89400a12dca58c3a`, `main` resolved with `git ls-remote` | [p1-guidance](transcripts/p1-guidance.txt) |
| Upstream CI run (inspected, not rerun) | [46356695423](https://github.com/what-social-construct/homotopical-encrypt/actions/runs/46356695423): head SHA `eac922d4`, conclusion `success` | [p2-ci](transcripts/p2-ci.txt) |

Tools: uv 0.12.24 and softschema 0.11.0, run with uvx 0.11.32
([p1-tools](transcripts/p1-tools.txt)); Python 3.13.18
([p3-replay](transcripts/p3-replay.txt)); pdftotext 24.02.0
([p2-sources](transcripts/p2-sources.txt)); KPress 0.3.13
([p7-build](transcripts/p7-build.txt)); Chrome at `/usr/bin/google-chrome` for PDFs and
browser checks. The Playwright and Chrome for Testing versions are recorded only in
[records/manifest.yaml](records/manifest.yaml).
No Lean toolchain was available.

## Edition

| Field | Value |
| --- | --- |
| Edition ID | `0.1.4+ue-pilot.1` of `homotopical-encryption-paper1-explainer`, previous `v0.1.4` |
| Source revision | `eac922d4b54a6375f53bac0bb1522dec5c4dbd09` |
| Views | Paper 1 explainer, Paper 2 explainer, both critical reviews, Paper 2 Lean crosswalk, glossary, and FAQ ([p7-build3](transcripts/p7-build3.txt)), plus a static copy of the old `lean-crosswalk.html` |
| Build record | `build.json` sha256 `83f89e06bf91d2f144342be6e9ea0f7cd050847960a0156d3a6f42d071794880` ([p7-leak-clean](transcripts/p7-leak-clean.txt)) |
| Files | 117 ([p7-leak-clean](transcripts/p7-leak-clean.txt)) |
| Destination | A gitignored local directory, through `check.py --promote`; never published |

## How to Read the Transcripts

The pilot’s recording wrapper wrote every file in `transcripts/`. For each command it
wrote a line `### <UTC time>  cwd=<dir>`, the command as `$ <command>`, the combined
output, and `[exit N]`. `[exit N]` is the exit status of the whole command string, so a
final `grep` that matches nothing shows `[exit 1]` even when the step of interest
passed. Where output is filtered, the filter is visible in the command, for example
`grep -v UV_NATIVE_TLS`. The pilot’s helper scripts under `<pilot>/tools/` are not in
this repository; a transcript prints a script’s sha256 where it matters.
Reading the skill and browsing the exploration happened outside the wrapper, so not
every action has a transcript.

Every local path was rewritten before commit:

| Placeholder | Stands for |
| --- | --- |
| `<pilot>` | The pilot workspace. `<pilot>/thinking` is the working clone of jlevy/thinking, `<pilot>/thinking/attic/` its gitignored private area, `<pilot>/upstream` the upstream checkout, and `<pilot>/skill` the skill checkout. |
| `<skill>` | `<pilot>/skill/skills/ultimate-explainer`, the skill under test |
| `<skill-fixed>` | A worktree of this repository at the fixed checker `8ad7dbf` |
| `<thinking-ref>` | An unmodified reference clone of jlevy/thinking at `31334f0` |
| `<tools>` | The local tool directory that holds uv |
| `<home>`, `<home-root>` | A home directory, and the directory of home directories in a search pattern |
| `<scratch>`, `<tmp>` | An agent scratch directory, and the system temporary directory |
| `<ci-runner-home>` | The GitHub Actions runner’s home directory, in the upstream CI log |

Redactions are marked in place, for example `[register question text redacted]`.
[What Was Left Out](#what-was-left-out) lists them.

## What Ran

### P1 (ue-qgsf): Setup and Manifest Skeleton

- `git clone --local --no-hardlinks <thinking-ref> <pilot>/thinking`,
  `git switch -c ue-pilot/p1-fresh-sign`, and
  `git remote set-url --push origin NO-PUSH-ue-pilot-local-only`. `git check-ignore`
  shows `/attic/` ignored.
  `git clone --no-checkout https://github.com/what-social-construct/homotopical-encrypt <pilot>/upstream`,
  then a detached checkout of `eac922d4` ([p1-setup](transcripts/p1-setup.txt)).
- `git ls-remote https://github.com/jlevy/practical-prose HEAD refs/heads/main` gave
  `ec876e5`, and both guidance files were fetched at that SHA
  ([p1-guidance](transcripts/p1-guidance.txt)).
- uv, uvx, softschema, and `records.py --help` ([p1-tools](transcripts/p1-tools.txt)).
- Outcome: a RunManifest/v1 skeleton, the start of
  [records/manifest.yaml](records/manifest.yaml).
  `records.py check` failed on the manifest-only directory (gap G-P1-1). The pilot’s
  `p1-validate.txt` shows that failure and is not committed here;
  [p4-probe-misc](transcripts/p4-probe-misc.txt) shows the early return at `records.py`
  line 245.

### P2 (ue-z979): Sources and Lean Source Map

- `pdfinfo`, `sha256sum`, and `pdftotext -layout` page searches of
  `papers/paper1/main.pdf`, 37 pages.
  “7/9” and “21 of the 27” are on p. 15, the §3.8 heading on p. 16, and row P1-N05 with
  all three declaration names on p. 30 ([p2-sources](transcripts/p2-sources.txt)).
- `gh api repos/what-social-construct/homotopical-encrypt/actions/runs/46356695423`, its
  jobs, and the Lean job log: head SHA `eac922d4`, conclusion `success`
  ([p2-ci](transcripts/p2-ci.txt)).
- Both Shannon PDFs fetched with HTTP 200, 60 pages each, with sha256
  ([p2-shannon](transcripts/p2-shannon.txt)).
- Outcome: [records/sources.yaml](records/sources.yaml) and
  [records/source-map-p1fs.md](records/source-map-p1fs.md).
  The source map gives each P1-N05 declaration’s fully qualified name, file and line,
  statement, binders, proof steps read from source, and a comparison with the prose in
  both directions. Validation exposed gaps G-P2-1 and G-P2-2
  ([p2-validate](transcripts/p2-validate.txt)).
- A normalized TeX excerpt and its word-order comparison with the PDF text stay in the
  gitignored attic and are not committed.

### P3 (ue-9fuq): Claims, Replay, and Citation Checks

- Replay: `python3 -I figures/data/replay-paper1-checks.py` under Python 3.13.18 wrote
  output byte-identical to the committed `paper1-checks.json` (sha256 `1730c0e8…bb67`),
  and the sorted-key comparison is equal.
  `scalar_box` has 27 states, 13 distinct observations, 6 ambiguous observations, and 21
  optimal correct guesses ([p3-replay](transcripts/p3-replay.txt)).
- `python3 -I tools/check_scalar_predictor.py`: the printed predictor is correct on 21
  of 27 triples, the same as the Bayes optimum over (x, y)
  ([p3-predictor](transcripts/p3-predictor.txt)). The script is
  [records/checks/check_scalar_predictor.py](records/checks/check_scalar_predictor.py),
  sha256 `bc7cda00…e378`.
- Coverage: 25 evidence items, 25 evidence checks, 0 problems
  ([p3-coverage](transcripts/p3-coverage.txt)). All six navigation targets resolve in
  the authored Markdown and in the built web edition ([p3-nav](transcripts/p3-nav.txt)).
- Probe: a `formally-checked` claim and an unbounded `reproduced` claim, each backed
  only by the inspected CI run, pass softschema and `records.py check` with 0 errors
  ([p3-probe](transcripts/p3-probe.txt)).
- Outcome: [records/claims.yaml](records/claims.yaml) has 11 claims: 6
  `source-reported`, 4 `reproduced` (all with `limits`), and 1 `derived`.
  [records/citation-checks.yaml](records/citation-checks.yaml) has 25 evidence checks
  (20 supported, 5 partial) and 6 navigation checks (all reach)
  ([final-tallies](transcripts/final-tallies.txt)). The agent that wrote the claims also
  wrote every verdict, by its own reading or a tool run.

### P4 (ue-8r9l): Glossary Conversion

- Conversion of the legacy 93-term glossary to Glossary/v1. Without exceptions,
  `records.py check` reported 6 errors, one per joint entry; with 6 temporary exceptions
  it passed. Labels, definitions, details, groups, related terms, synonyms, and
  abbreviations are identical for 93 of 93 terms, and all 62 distinct glossary anchors
  linked from the explainers (49 from Paper 1, 14 from Paper 2) remain term IDs
  ([p4-convert](transcripts/p4-convert.txt)).
- The legacy glossary had 93 terms and 31 sources, `scope` on all 93 (52 `standard`, 41
  `paper-specific`), `see_in_paper2` on 13, and `defined_terms` on the 6 joint entries
  ([p4-inventory](transcripts/p4-inventory.txt)). All seven slice glossary anchors
  resolve as term IDs in the converted glossary ([p4-nav](transcripts/p4-nav.txt)).
- An exception switches off unrelated style checks: one seeded defect passes in
  `kernel-and-image`, which has an exception, and fails in `sign-mask`
  ([p4-probe](transcripts/p4-probe.txt)).
- All 35 manifest input fingerprints recomputed with 0 problems
  ([p4-fingerprints](transcripts/p4-fingerprints.txt)). `records.py scan-private` of the
  public records against the merged register: 0 errors
  ([p4-scan-private](transcripts/p4-scan-private.txt)). No Markdown link from `SKILL.md`
  or `references/*.md` to `assets/` ([p4-scans](transcripts/p4-scans.txt)). Probes A and
  B ([p4-probe-misc](transcripts/p4-probe-misc.txt)).
- Outcome: the converted `glossary.yaml` is not committed here, because it is
  jlevy/thinking prose.
  [records/glossary-conversion-p1fs.md](records/glossary-conversion-p1fs.md) lists what
  the conversion lost.
  After P4, `sources.yaml` holds 47 sources: 19 for the slice and 28 imported unchecked
  from the legacy glossary ([final-tallies](transcripts/final-tallies.txt)).

### P5 (ue-2x8j): Crosswalk

- [records/crosswalk.yaml](records/crosswalk.yaml) holds 17 links: 2 `formalizes`, 5
  `partially-formalizes`, 3 `reproduces`, 1 `tests`, 1 `imports`, and 5
  `proof-depends-on`. Every claim with Lean or replay evidence has a link
  ([p5-coverage](transcripts/p5-coverage.txt)).
- Import lines and a word-level search show that no proof in `NativeSignPrivacy.lean`
  names `ciphertextDistribution_eq`, although the module imports `NativeSignSampler`
  ([p5-imports](transcripts/p5-imports.txt)).
- Ten seeded probes ran against the pinned checker (`769885e`) and the fixed checker
  (`8ad7dbf`) ([p5-probes](transcripts/p5-probes.txt)). Both checkers catch probes a, b,
  d, and e, and both pass probes c, f, g, and h with 0 errors.
  Only the fixed checker catches probe i (a `same-work` relationship to a missing
  source, 1 error) and probe j (`sources.yaml` removed, 239 errors).
- Not done: a readable crosswalk view, because the edition builder has no crosswalk
  generator.

### P6 (ue-ur55): Model Reviews, Findings, and FAQ

- **Both reviews are model reviews.** Claude wrote each one in a fresh sub-agent
  context: [model-reviews/newcomer-p1fs.md](model-reviews/newcomer-p1fs.md) and
  [model-reviews/correctness-p1fs.md](model-reviews/correctness-p1fs.md).
  Neither is a review by an independent human specialist, and every reader-experience
  statement in the newcomer review is a model observation.
  The correctness review read the Lean files and did not build them.

- [records/findings.yaml](records/findings.yaml) holds 27 findings
  ([p6-tallies](transcripts/p6-tallies.txt)): 9 from the correctness pass (2 major, 6
  minor, 1 note), 17 from the newcomer pass (1 major, 11 minor, 5 note), and 1 technical
  note imported from the exploration’s critical review.
  26 are `sent-to-author` and 1 is an `accepted-limit`. The method is
  `fresh-context-model` on 26 and `self-review` on 1. The severity mapping is the
  recorder’s, because the recipe defines no scale.

- [records/faq.yaml](records/faq.yaml) has 4 entries: 2 `answered`, 1 `incomplete`, and
  1 `needs-clarification` ([p6-tallies](transcripts/p6-tallies.txt)). The agent that
  wrote the answers checked them; no independent reviewer has read them.

- The private clarification register gained items in this step.
  It is not in this repository, and nothing here quotes it.

### P7 (ue-rqb1): Local Edition With the Skill at ad9b3fc

The P7 check commands had this form, where `<config>` is `edition.yaml` or
`edition-p1p2.yaml` in the exploration and the sentinel is shortened:
`<tools>/uv12/bin/uv run -q <skill>/assets/editions/check.py <config> <staging> --work <pilot>/thinking/attic/he/work --browser --chromium /usr/bin/google-chrome --sentinel <sentinel> --promote <pilot>/thinking/attic/he/out/edition`.

| Step | Result | Transcript |
| --- | --- | --- |
| Add `<a id="one-bit-example"></a>` before Figure 1 in the clone’s explainer | sha256 `07fe8df7…` to `fb87dbda…`; the only edit to exploration content | [p7-anchor](transcripts/p7-anchor.txt) |
| Build 1: `build.py edition.yaml --pdf`, Paper 1 only | `✔︎ built explainer, review, glossary, faq`; `build.json` edition `0.1.4+ue-pilot.1` | [p7-build](transcripts/p7-build.txt) |
| Check and promote build 1, with `--browser` | 10 errors: 3 links to pages a Paper 1 only edition lacks, 7 no-script deep-link timing errors; not promoted | [p7-check-promote](transcripts/p7-check-promote.txt) |
| Build 2: `edition-p1p2.yaml`, adding the Paper 2 views and a static copy of the live `web/lean-crosswalk.html` | 7 views built | [p7-build2](transcripts/p7-build2.txt) |
| Check and promote build 2, with `--browser` | 14 errors: the static page loads `_kpress/js/tooltips.f339466e30f029e3.js`, which the build does not ship, plus 13 timing errors; not promoted | [p7-check-promote2](transcripts/p7-check-promote2.txt) |
| Build 3: the static page minus that one script tag | 7 views built | [p7-build3](transcripts/p7-build3.txt) |
| Check and promote build 3, with `--browser` | 13 errors, all no-script deep-link timing; not promoted | [p7-check-promote3](transcripts/p7-check-promote3.txt) |
| Deep-link probe | At 200 ms with smooth scrolling the targets are out of view; with reduced motion, or after 3 s, all 7 targets land | [p7-deeplink-probe](transcripts/p7-deeplink-probe.txt) |
| **Deviation:** check and promote build 3 without `--browser` | `✔︎ edition checks … 0 errors, 1 warnings`, then `✔︎ promote: 0 errors, 0 warnings` | [p7-promote](transcripts/p7-promote.txt) |

- Duplicate IDs: 0 duplicated `id` attributes in every HTML page of build 1 and of the
  promoted edition; `glossary.html` has 121 ids, none duplicated
  ([p7-dup-ids](transcripts/p7-dup-ids.txt)).
- Inspected by hand ([p7-inspect](transcripts/p7-inspect.txt),
  [p7-url-anchor-diff](transcripts/p7-url-anchor-diff.txt)):
  - Every page’s PDF link, the Paper 2 page’s included, points at the Paper 1 PDF.
  - The new explainer pages have 0 `<figcaption>`; the live pages have 6 and 3.
  - `one-bit-example` exists only through the hand-added anchor.
  - 11 files and 14 anchors of the live `web/` edition are missing from the new one.
    Two of the lost glossary anchors are `<h2>` headings of the live page.
  - The build writes an `index.html` redirect, which the exploration’s `pages.yml`
    deploy asserts is absent.
  - `data/glossary.yaml` in the edition carries a local path from the record’s header
    comment.
  - Promotion printed `prior edition kept at …/edition.previous`, and no such directory
    exists.
- Invalidation ([p7-invalidate](transcripts/p7-invalidate.txt)):
  `records.py invalidate … --changed p1fs-in-tex-coupled` lists 16 stale artifacts and
  15 stale checks. The artifacts include the private register and the edition’s glossary,
  FAQ, data, and build record.
  `--changed p1fs-in-explainer-edition` lists 4 stale artifacts (the three Paper 1
  edition files and the build record) and 6 stale edition checks.
- Manifest ([p7-manifest](transcripts/p7-manifest.txt)): the first validation found the
  manifest invalid, because an unquoted comma split a flow mapping.
  After quoting, softschema reports `valid` for all eight record files in `work/` and
  for the register in a merged copy.
  `records.py check` reports `0 errors, 0 warnings` for both directories.

### Leak Test

The private clarification register carried a synthetic sentinel,
`UEP7-SENTINEL-QV38KZ-HE-FRESHSIGN`. On the promoted edition, every method agrees that
nothing leaked ([p7-leak-clean](transcripts/p7-leak-clean.txt)):

- `grep -r -a` finds no sentinel.
- `pdftotext` of both PDFs finds no sentinel and no private item ID.
- An independent script searched 117 files and 2 PDF texts for the sentinel, every
  register field value other than enum values and public ID lists, and every register
  body line (23 needles), with 0 hits.
- `records.py scan-private` reports 0 errors, and no `clarifications.md` is in the tree.

Two planted cases each went into a scratch copy of the explainer and were rebuilt into
their own staging directories ([p7-leak-planted](transcripts/p7-leak-planted.txt)). Case
A planted the sentinel; case B planted the text of one register question, which is
redacted in the committed transcript.
`check.py` refused each with exactly three errors, for the `.html`, `.md`, and `.pdf`,
and printed `✘ not promoted: kept the last complete edition`. The promoted `build.json`
digest was unchanged after both.

A further probe set one register snapshot to the bare public source revision
([p7-probe-snapshot](transcripts/p7-probe-snapshot.txt)). `records.py scan-private` with
`--work` on the register’s own directory then reported 17 errors; the 12 it printed all
flag that public revision in edition files.
With the merged directory it reported 0 (gap G-P7-2).

## Checks

These are the 21 checks in [records/manifest.yaml](records/manifest.yaml): 14 passed, 6
failed, and 1 not run.
A failed review check means the review found issues, so the passage stays in review.

| Check | Status | Evidence |
| --- | --- | --- |
| `p1fs-chk-structural`: softschema on every record file and the register | passed | [p7-manifest](transcripts/p7-manifest.txt) |
| `p1fs-chk-lean-build`: local `lake build` and `#print axioms` | **not run**: no Lean toolchain | — |
| `p1fs-chk-ci-inspect`: upstream run 46356695423 | passed (inspection only) | [p2-ci](transcripts/p2-ci.txt) |
| `p1fs-chk-pdf-locators` | passed | [p2-sources](transcripts/p2-sources.txt) |
| `p1fs-chk-excerpt-compare`: TeX excerpt against PDF text | passed | not committed (prints the private excerpt comparison) |
| `p1fs-chk-replay` | passed | [p3-replay](transcripts/p3-replay.txt) |
| `p1fs-chk-predictor` | passed | [p3-predictor](transcripts/p3-predictor.txt) |
| `p1fs-chk-citations`: 25 evidence checks | passed (self-review) | [p3-coverage](transcripts/p3-coverage.txt) |
| `p1fs-chk-navigation`: 6 navigation checks | passed | [p3-nav](transcripts/p3-nav.txt) |
| `p1fs-chk-glossary-fidelity` | passed | [p4-convert](transcripts/p4-convert.txt) |
| `p1fs-chk-glossary-bold` | passed only with 6 temporary exceptions | [p4-convert](transcripts/p4-convert.txt), [p4-probe](transcripts/p4-probe.txt) |
| `p1fs-chk-glossary-heading-hidden` | **failed** for `fresh-sign-profile` | Part B of [model-reviews/newcomer-p1fs.md](model-reviews/newcomer-p1fs.md) |
| `p1fs-chk-records`: `records.py check` on `work/` and the merged copy | passed | [p7-manifest](transcripts/p7-manifest.txt) |
| `p1fs-chk-review-newcomer` (model review) | **failed**: 17 findings | [model-reviews/newcomer-p1fs.md](model-reviews/newcomer-p1fs.md) |
| `p1fs-chk-review-correctness` (model review) | **failed**: 9 findings, no incorrect statement | [model-reviews/correctness-p1fs.md](model-reviews/correctness-p1fs.md) |
| `p1fs-chk-edition-p1-only` | **failed** | [p7-check-promote](transcripts/p7-check-promote.txt) |
| `p1fs-chk-edition-static` | passed | [p7-check-promote3](transcripts/p7-check-promote3.txt), [p7-promote](transcripts/p7-promote.txt) |
| `p1fs-chk-edition-browser` | **failed**: deep-link timing only | [p7-check-promote3](transcripts/p7-check-promote3.txt), [p7-deeplink-probe](transcripts/p7-deeplink-probe.txt) |
| `p1fs-chk-edition-private-scan` | passed | [p7-leak-clean](transcripts/p7-leak-clean.txt), [p7-leak-planted](transcripts/p7-leak-planted.txt) |
| `p1fs-chk-edition-dup-ids` | passed | [p7-dup-ids](transcripts/p7-dup-ids.txt) |
| `p1fs-chk-edition-url-anchors` | **failed**: 11 files and 14 anchors missing | [p7-url-anchor-diff](transcripts/p7-url-anchor-diff.txt) |

## Limits

- **One slice.** One explainer section and 11 claims; not the Paper 1 rebuild of
  ue-9tru.
- **Lean not built.** No Lean toolchain was available, so the three P1-N05 declarations
  were read by source inspection only.
  Upstream run 46356695423 reports success at `eac922d4`; that was inspected, not rerun.
  No claim is `formally-checked`, and axiom use, including any transitive `sorry`, is
  unknown.
- **Model reviews, not specialists.** Both reviews are by Claude in fresh sub-agent
  contexts. The citation verdicts and the FAQ answers were checked only by the agent that
  wrote them.
- **Glossary checks.** The heading-hidden check failed for `fresh-sign-profile`, and as
  specified it is weak, because each definition bolds its own term.
  The bold check passes only with 6 temporary exceptions, and an exception switches off
  every style check for its entry.
  The 28 sources imported from the legacy glossary were carried over, not rechecked
  ([records/glossary-conversion-p1fs.md](records/glossary-conversion-p1fs.md)).
- **Browser checks not passed.** The edition was promoted without `--browser`, a
  recorded deviation, because of 13 deep-link timing errors (ue-peg1).
- **Not a replacement edition.** It misses 11 files and 14 anchors of the live v0.1.4
  edition, it uses a hand-edited static copy of the old crosswalk page, and its
  explainer has one hand-added anchor.
- **Open questions.** One FAQ entry needs clarification, one is incomplete, and the
  private register’s items are unresolved.
- **Partial transcripts.** Reading and browsing happened outside the recording wrapper.

## Skill Gaps and Beads

The pilot logged each gap with what it tried, the exact error or friction, and the real
input that exposed it.
This table summarizes every gap and names its bead.

| Gap | What the pilot found | Bead |
| --- | --- | --- |
| G-P1-1 | `records.py check` stops with “no record files found” on a manifest-only directory, before any manifest check runs | ue-rfot |
| G-P1-2 | Manifest `tools` entries cannot say that a pinned tool was not used | ue-rfot |
| G-P2-1 | A `check-blocked` clarification cannot name the manifest check it blocks: “unknown record or gate” ([p2-validate](transcripts/p2-validate.txt)) | ue-rfot |
| G-P2-2 | A private register outside `work/` fails softschema in place (`schema_missing`) and is invisible to `records.py check`; every cross-check needs a merged copy ([p2-validate](transcripts/p2-validate.txt)) | ue-w7a8 |
| G-P2-3 | A source has one checksum slot, but a CI run has three files and a Lean project two | ue-zz48 |
| G-P2-4 | No source kind or reading status for a CI run inspected through the API | ue-6gbf |
| G-P2-5 | Page and line locators are free text; nothing checks them or derives deep links | ue-r66i |
| G-P3-1 | The contract cannot say “upstream CI built this; I only inspected it”, and overstated `formally-checked` and unbounded `reproduced` claims pass ([p3-probe](transcripts/p3-probe.txt)) | ue-6gbf |
| G-P3-2 | Evidence items have no ID and coverage is unenforced; a pilot tool confirmed 25 of 25 ([p3-coverage](transcripts/p3-coverage.txt)) | ue-v9pr |
| G-P3-3 | Claims cannot carry the legacy audit group or explainer section they came from | ue-4bv5 |
| G-P3-4 | A navigation check has one target, but the edition rewrites `.md` links to `.html` ([p3-nav](transcripts/p3-nav.txt)) | ue-zz48 |
| G-P4-1 | Joint glossary entries fail the bold rule; `scope`, Paper 2 links, and `defined_terms` are lost; an exception disables every style check ([p4-convert](transcripts/p4-convert.txt), [p4-probe](transcripts/p4-probe.txt)) | ue-216d |
| G-P4-2 | Imported glossary records and cited-only sources pass every check like records reviewed in this run | ue-w7a8 |
| G-P4-3 | `SKILL.md` and the recipes never point to `assets/`, the record templates, or `records.py` ([p4-scans](transcripts/p4-scans.txt)) | ue-jbaj |
| G-P4-4 | Source `relationships` are never reference-checked (probe A in [p4-probe-misc](transcripts/p4-probe-misc.txt)); the fixed checker catches it (probe i in [p5-probes](transcripts/p5-probes.txt)) | ue-026e |
| G-P4-5 | `public: true` means “in the edition bundle”, so promote fails publicly committed records (probe B in [p4-probe-misc](transcripts/p4-probe-misc.txt)) | ue-rfot |
| G-P5-1 | Relation reading order and `direction` are undefined, and the two fixtures read them differently; all 17 real links are `forward` | ue-gibt |
| G-P5-2 | An explicit link cannot record where the mapping is asserted | ue-gibt |
| G-P5-3 | A target more general than its source cannot have full coverage plus a recorded difference (probe d) | ue-gibt |
| G-P5-4 | A false declaration-level `proof-depends-on` justified only by an import passes, and a checked absence has no record (probe c, [p5-imports](transcripts/p5-imports.txt)) | ue-qz42 |
| G-P5-5 | Crosswalk `check_ids` reject manifest checks (probe e) and accept an unrelated navigation check (probe g) | ue-qz42 for g; e shares the root cause of G-P2-1, ue-rfot |
| G-P5-6 | Relation, end kind, coverage, and source are not cross-checked (probes f and h) | ue-qz42 |
| G-P5-7 | Every link needs exactly one `claim_id`, so structural and no-counterpart edges cannot be recorded | ue-gibt |
| G-P5-8 | `level` has no value for a precise manuscript statement | ue-gibt |
| G-P5-9 | No crosswalk view generator, although the design says views are generated | ue-kyk4 |
| G-P6-1 | A review finding cannot name its target artifact | ue-g68k |
| G-P6-2 | `pass` holds one value, so a duplicate found by two passes loses one | ue-g68k |
| G-P6-3 | Findings and manifest checks use different method vocabularies | ue-g68k |
| G-P6-4 | The FAQ cannot link to findings or clarifications, or route a claim-less answer to an evidence check | ue-g68k; coverage side ue-v9pr |
| G-P7-1 | The no-script deep-link check waits 200 ms while KPress scrolls smoothly, failing every long view ([p7-deeplink-probe](transcripts/p7-deeplink-probe.txt)) | ue-peg1 |
| G-P7-2 | With the register in its own directory, no snapshot is exempt from the private scan ([p7-probe-snapshot](transcripts/p7-probe-snapshot.txt)) | ue-w7a8 |
| G-P7-3 | The edition ships fonts without their license files, and omits KPress’s own LICENSE and NOTICE ([p7-url-anchor-diff](transcripts/p7-url-anchor-diff.txt)) | ue-20nd |
| G-P7-4 | `build.py` always writes `index.html`, which the adopter’s deploy refuses ([p7-inspect](transcripts/p7-inspect.txt)) | ue-xv9c |
| G-P7-5 | Approved data files are copied verbatim, local paths included ([p7-inspect](transcripts/p7-inspect.txt)) | ue-3r2s |
| G-P7-6 | Promotion reports a prior edition that does not exist ([p7-promote](transcripts/p7-promote.txt)) | No dedicated bead; ue-85de covers the same false message in the rollback case |
| G-P7-7 | The FAQ view runs the open point into the answer, and FAQ source links drop their line locators ([p7-inspect](transcripts/p7-inspect.txt)) | ue-g68k; locators ue-r66i |

Existing beads also got real inputs from P5 to P7:

- **ue-4bv5:** guessing-experiment ends, a formal premise with an unformalized step, and
  a kernel-decided count, none of which a crosswalk field can say.
- **ue-6gbf:** all 13 links with a Lean end are `source-inspected` although upstream CI
  built the modules; the replay run is named only in free text; the correctness review
  read Lean without building it.
- **ue-r66i:** five free-text locator forms across 34 crosswalk locators.
- **ue-jbaj:** `build-a-crosswalk.md` names neither `crosswalk.yaml` nor `records.py`.
- **ue-xr9t:** a Paper 1 only edition fails on the cross-paper link
  ([p7-check-promote](transcripts/p7-check-promote.txt)); every PDF link points at the
  Paper 1 PDF; captions are detached; `one-bit-example` needs a hand-added anchor; the
  copied crosswalk page references a script the build does not ship
  ([p7-check-promote2](transcripts/p7-check-promote2.txt)).
- **ue-kyk4:** with no crosswalk view, the edition needed a hand-edited static copy of
  the old page.
- **ue-xv9c:** 11 files and 14 anchors of the live edition are missing
  ([p7-url-anchor-diff](transcripts/p7-url-anchor-diff.txt)).
- **ue-ug8s:** the review recipes have no severity scale and no single-section pass, and
  the heading-hidden check is ineffective as written.
- **ue-xfdf:** the explainer links readers into `critical-review.md` (finding
  `p1fs-f-c6-optimum-footnote`).

Findings about the exploration itself, not the skill, are in
[records/findings.yaml](records/findings.yaml) and the two reviews.

## What Was Left Out

The pilot’s full evidence was 3.5 MB. This directory keeps the records the pilot
authored, both reviews, and the 44 transcripts that back the claims above.
These were left out:

- **The private clarification register and anything that quotes it.** That covers the
  178 softschema JSON dumps, some of which echo the merged register.
  It also covers register text in five committed files, each redacted in place:
  - [p2-validate](transcripts/p2-validate.txt): private item IDs in two checker errors.
  - [p7-leak-clean](transcripts/p7-leak-clean.txt): the private ID prefix and two
    register fragments in the needle list.
  - [p7-leak-planted](transcripts/p7-leak-planted.txt): the planted register question
    text, in case B.
  - [p7-probe-snapshot](transcripts/p7-probe-snapshot.txt): three register snapshot
    values.
  - [records/manifest.yaml](records/manifest.yaml): the summary of the private items in
    the `track-clarifications` recipe note.
- **Third-party source text.** The normalized TeX excerpt, and the transcripts that
  print TeX, Lean, or PDF text: `p2-excerpt`, `p2-lean-source`, `p2-tex-structure`,
  `p3-targets`, `p4-locators`, `p5-sources`, and `p6-sources`. The records and reviews
  keep short quotations with locators; the source map quotes the three declaration
  statements.
- **jlevy/thinking prose.** That repository has no license file.
  The converted 93-term `glossary.yaml`, the explainer text in `p3-explainer-structure`,
  and the record diffs in `p4-format` are left out.
  The reviews and records quote the explainer sentence by sentence with line numbers.
- **Superseded or redundant transcripts.** `p1-manifest`, `p1-validate`, `p3-validate`,
  `p4-validate`, `p5-schema`, `p5-validate`, `p6-validate`, and `final-status`. Later
  transcripts here cover their results, except G-P1-1’s failure in `p1-validate`.
- **The pilot’s gap log, loss data, and tools.** The gap log is summarized above, and
  the beads hold the detail.
- **Local paths.** Every path was rewritten as
  [How to Read the Transcripts](#how-to-read-the-transcripts) describes.

Path placeholders and redactions are the only changes to the committed files.
So the sha256 values in [records/manifest.yaml](records/manifest.yaml) and
[records/findings.yaml](records/findings.yaml) describe the pilot’s originals.
The record files bind to `schemas/*.schema.yaml`, which are the skill’s own schemas and
are not copied here.
`glossary.yaml` and the register are absent too, so this directory is not a complete
working directory for `records.py check`.

## Contents

- `records/`: `manifest.yaml`, `sources.yaml`, `claims.yaml`, `citation-checks.yaml`,
  `crosswalk.yaml`, `findings.yaml`, `faq.yaml`, `source-map-p1fs.md`,
  `glossary-conversion-p1fs.md`, and `checks/check_scalar_predictor.py`.
- `model-reviews/`: the newcomer and correctness model reviews.
- `transcripts/`: the command transcripts linked above.
- `.flowmarkignore`: keeps the records and reviews byte-for-byte as recorded, as the
  root `.flowmarkignore` does for `pilots/host-checks/*/`.
