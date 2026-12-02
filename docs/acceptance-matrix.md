---
title: Ultimate Explainer v0.1.0 Acceptance Matrix
description: Status of each of the plan's 22 acceptance gates for the v0.1.0 release, with the evidence for each gate kept separate by class.
---
# Ultimate Explainer v0.1.0 Acceptance Matrix

The plan’s [Testing Strategy][strategy] sets 22 acceptance gates for the skill, and the
plan tags the installed and tested commit as `v0.1.0` “once v1 acceptance passes”
([plan L904][l904]). This matrix records each gate’s criterion, its status, the evidence
for it by class, and what is still missing, with the bead that tracks each gap.

## Summary

No gate is satisfied at `d75f28c`, so v0.1.0 is not ready to tag.

| Status | Gates | Count |
| --- | --- | --- |
| satisfied | none | 0 |
| partial | 1-12, 14-20, 22 | 20 |
| absent | 13, 21 | 2 |
| deferred | none | 0 |

Gates 3 and 20 each have one clause that waits on KPress v0.4.0, marked in place.
No gate depends on that release as a whole, so none is deferred.

| # | Gate | Status | Verdict |
| --- | --- | --- | --- |
| 1 | Source fidelity | partial | TeX locators, equations, and a seeded equation defect are checked; inventory, tables, figures, citations, and PDF extraction are not |
| 2 | Evidence and contracts | partial | Every named defect kind is seeded and caught, but an overstated `formally-checked` claim still passes every check |
| 3 | Glossary definitions | partial | The bold-span checker works; the reviewer half is weak, print is unchecked, and previews wait on KPress v0.4.0 |
| 4 | Repository inputs | partial | Hand-written software fixture records are checked against the code; no skill run produced them |
| 5 | Lean verification and correspondence | partial | Revision rechecks run; the default-target, axiom, and native-evaluation replays skip everywhere |
| 6 | Clarification and release checks | partial | The leak scan is tested across formats; the ask, continue, and resume flow has never run |
| 7 | Adversarial review | partial | Unseeded model passes ran on one real section; the seeded three-failure draft does not exist |
| 8 | Portable skill package | partial | Both hosts discovered the skill, but at an unreachable commit, and kept no records |
| 9 | FAQ selection, evidence, and status | partial | Opt-out works and three of four states appear in the pilot; no FAQ-only run or recheck |
| 10 | Reader and author tasks | partial | Model newcomer and expert reads ran with mixed results; no author has acted |
| 11 | Final citation and cross-reference audit | partial | Stale targets are caught; an import-only proof dependency passes the checker |
| 12 | Parallel citation validation | partial | Per-target verdicts exist; coverage, batching, and per-record rechecks do not |
| 13 | Transfer from the Squares cases | absent | No clause is built or exercised |
| 14 | First visit and return navigation | partial | Anchors and no-script deep links are checked; no first-visit read |
| 15 | Paired newcomer and expert reads | partial | Unseeded paired model reads trace to the same claims; the seeded pair does not exist |
| 16 | Recipe selection | partial | Only glossary-only was requested, and it kept no records |
| 17 | Revision | partial | Invalidation and failed-rebuild safety are tested; no real revision run |
| 18 | Structure and reasoning | partial | The rung rule is enforced; no outline review or seeded flat outline |
| 19 | Visual judgment and intake | partial | Layout, themes, and no-script reading are checked; figure judgment is not |
| 20 | Publishing | partial | Tabs, deep links, downloads, and full PDFs are checked; return links and overflow are not, and preview dismissal waits on KPress v0.4.0 |
| 21 | Optional feature cost | absent | No feature-cost check exists |
| 22 | Repeatability | partial | Failed reruns keep the last edition; no rebuild from a tool-written manifest |

### Release-Blocking Gaps

The plan prepares the tagged release “after its gates pass” ([plan L1026][l1026]), so
every gate short of satisfied blocks the tag.
In priority order:

1. **No seeded editorial fixture, and increment 3 has no owner (ue-nikl, ue-rvzz).**
   This one gap keeps gates 7, 10, 15, and 18 partial and leaves gate 11 without an
   uncited claim to find.
   Companion views are not yet produced by the skill itself.
2. **Neither plan pilot is complete (ue-9tru, ue-3dtu).** The live pilot is one section
   of Paper 1, and Pilot 2, the PDF-first explainer that would exercise PDF extraction
   for gate 1, has no chosen source.
3. **The shipped checker accepts two named defects (ue-6gbf, ue-qz42).** Probes A and B
   below show an overstated `formally-checked` claim and an import-only proof dependency
   each pass `records.py check` at `d75f28c` (gates 2 and 11).
4. **No revision run, and the build writes no manifest (ue-yilj).** This keeps gates 17
   and 22 partial and leaves the rechecks in gates 9, 11, and 12 untested.
5. **Gate 13 is absent (ue-lny0).** Its coverage-count, rerun-label, caption-symbol, and
   figure-value checks are deterministic and can be seeded cheaply.
6. **FAQ states and request types (ue-pehf, ue-5qzh).** The in-progress FAQ state, an
   FAQ-only run, and paper-only, render-only, and full local requests have never run.
7. **Lean evidence is unchecked in CI (ue-sf9i).** Gate 5’s axiom and default-target
   evidence rests on recorded logs that no running test reads.
8. **Private-data scan follow-ups (ue-3mfo, ue-uu00, ue-fabs, ue-p2s9, ue-dev0, ue-i19t,
   ue-g5jy, ue-1t06).** Each is a known way private text can pass the scan (gate 6).
9. **Source, citation, and edition check gaps (ue-d1z0, ue-v9pr, ue-zbru).** These cover
   gates 1, 12, 19, 20, and 21.
10. **Host checks at the final commit, then release notes (ue-p8pu, ue-ckca, ue-lnox,
    ue-jbaj, ue-t0e5).** The host rerun must come last, at the exact commit to be
    tagged, with raw transcripts.
    It needs `assets/` reachable from the recipes, which requires a pinned-plan update
    (ue-jbaj), and the release notes wait on it (ue-t0e5).

### Gaps With No Bead

- Gate 3: nothing checks the glossary in print; the demo and the pilot print only
  explainer views.
- Gate 4: no skill run has read the software-only fixture or a real codebase, and no
  test asserts that a result stays `source-inspected` when execution is unavailable.
- Gate 6: the ask, continue, and resume sequence has never run; nothing checks that an
  approved note sits beside its claim; no test covers the no-public-gap clause; and no
  test seeds private text in a reply.
- Gate 10: no author has acted on a finding (ue-4j2j only holds errors to report to the
  exploration’s owner).
- Gate 11: no test exercises the `unverified` verdict for unavailable external evidence.
- Gate 12: batching by source revision has never run, and no link linter resolves
  external URLs.
- Gate 14: no first-visit reader test, and no check of descriptive labels.

## Basis

### Revisions

| Item | Revision |
| --- | --- |
| Repository assessed | `claude/ue-release` at `d75f28c`: layers 1-3 as merged to `main`, plus `pilots/` |
| Skill bundle digest | `bccdbb26379cebd4db6de0f1dc94ba32125e7226a4bac50db8e66c6d2165788a`, by the [README](../README.md#installed-revision) command on a `git archive` export of `d75f28c` |
| Acceptance criteria | jlevy/thinking `72f1747`, plan L1028-L1053 |
| Evidence classes | jlevy/thinking `31334f0`, handoff L177-L181 |
| Live pilot | Skill at `769885e` for P1-P5 and `ad9b3fc` for P6-P7 |
| Host checks | Skill at `e57871b`, bundle digest `6c59a42e0dd3fbe5b40185bf729bca79c7e71c4cc8e14fe5c5bcd4dec18223a3` |

Beads cite the same table at L1058-L1083, its position at thinking `31334f0`; the text
is identical.
Neither pilot revision is an ancestor of `d75f28c`, and `e57871b` is not in
the repository at all (ue-p8pu). Between `ad9b3fc` and `d75f28c`, `SKILL.md`, the 19
references, and `build.py` are unchanged.
`check.py`, `records.py`, `assets/README.md`, and the clarifications schema changed
(1,232 lines added and 241 removed), carrying the private-data scan’s security fixes and
the deep-link fix (ue-peg1) merged in #2 and #4. So pilot and host results describe
older code, and deterministic results describe `d75f28c`.

### Evidence Classes

The handoff ([L177-L181][handoff]) requires four classes of evidence kept separate.
Every gate below lists all four.

- **Deterministic checks:** Tests and check-script functions, cited as `file::function`.
  Each cited test’s body was read, and an entry says so when a test checks less than its
  clause. A full local run at `d75f28c` gave 326 passed and 2 skipped, with Python
  3.13.18, Chrome for Testing 158.0.8127.36, pdftotext 24.02.0, KPress 0.3.13, and
  softschema 0.11.0. The 2 skips are the Lean replay tests, which need elan.
  CI installs no Lean, so they skip there too.
- **Model runs:** The [live Paper 1 pilot](../pilots/paper1-live/README.md): one
  explainer section run through the skill by Claude, with reviews by Claude in fresh
  sub-agent contexts. It is a slice, not the complete Paper 1 rebuild.
- **Host discovery:** The [host checks](../pilots/host-checks/README.md) in clean Claude
  Code and Codex projects.
- **Human review:** None.
  No human reader, specialist, or author has reviewed any output for any gate.

Two probes ran for this assessment against `records.py` at `d75f28c`, on a scratch copy
of `tests/fixtures/lean-only/work`. They are not committed tests.

- **Probe A:** A claim marked `formally-checked` whose only evidence is a `check` item
  noted “Upstream CI only; this run built nothing”, the pilot’s
  [p3-probe](../pilots/paper1-live/transcripts/p3-probe.txt) case.
  `records.py check` reports 0 errors.
- **Probe B:** A `proof-depends-on` link from `Extra.le_square_succ` to
  `Demo.five_lt_pow` whose basis is the module import alone, the pilot’s probe c in
  [p5-probes](../pilots/paper1-live/transcripts/p5-probes.txt).
  `records.py check` reports 0 errors.

### Status Values

- **satisfied:** Every clause of the criterion is demonstrated by evidence of a class
  that can establish it.
- **partial:** At least one clause is demonstrated, and at least one is not.
- **absent:** No clause is demonstrated.
  A clause that only assigns ownership, such as the last sentence of gate 21, does not
  count.
- **deferred:** The remaining work depends on unreleased KPress v0.4.0, which the
  handoff keeps out of the first release ([L187-L188][deferral]).

## Gates

### Gate 1: Source Fidelity

> Inventory accounts for all supplied items.
> Check representative and all central equations, tables, figures, citations, and
> locators against the pinned source.
> A seeded OCR or equation defect is surfaced with its locator.
> 
> [Plan L1032][l1032]

**Status:** partial

- **Deterministic checks:** On the Paper 1 TeX slice,
  `tests/test_fixtures.py::test_paper1_line_locators_resolve` and
  `tests/test_fixtures.py::test_paper1_labeled_locators_contain_their_labels` resolve
  every claim, citation-check, glossary, and source locator against the fixture’s copy
  of the source. `tests/test_fixtures.py::test_paper1_normalized_math_matches_source`
  compares the normalized excerpt’s formulas with the TeX, and
  `tests/test_fixtures.py::test_seeded_ocr_equation_defect_is_located` seeds `h=h_x(6)`
  and gets the defect back at `02-harmonic-cochain-problem.tex#L31`.
  `tests/test_fixtures.py::test_out_of_range_locator_is_reported`,
  `tests/test_fixtures.py::test_shifted_label_locator_is_reported`, and
  `tests/test_fixtures.py::test_math_fidelity_reports_an_out_of_range_locator` keep the
  checks from passing vacuously.
  The checks are `tests/tools/source_checks.py::math_fidelity` and
  `tests/tools/source_checks.py::resolve_locator`, maintainer tools that the bundle does
  not ship.
- **Model runs:** Pilot P2 located the slice’s PDF claims by `pdftotext -layout` page
  search of the 37-page upstream PDF at `eac922d4`
  ([p2-sources](../pilots/paper1-live/transcripts/p2-sources.txt)), and its
  `p1fs-chk-pdf-locators` check passed.
  Its TeX-against-PDF comparison also passed, but that transcript is not committed
  because it prints third-party text.
- **Host discovery:** None.
- **Human review:** None.
- **Missing:** An inventory-completeness check, table, figure, and citation checks, and
  PDF extraction, since the fixture is TeX only (ue-d1z0). Skill users have no locator
  check, because it does not ship (ue-r66i).

### Gate 2: Evidence and Contracts

> Payload checks ran and passed.
> A bad URL target ID, duplicate ID, missing definition citation, or unsupported
> claim-to-evidence jump is detected by the appropriate structural, cross-record, or
> reviewer check.
> 
> [Plan L1033][l1033]

**Status:** partial

- **Deterministic checks:** Payload checks run and pass on every template and fixture
  record: `tests/test_records.py::test_structural_validation_completes` (softschema) and
  `tests/test_records.py::test_cross_record_checks_pass` (`records.py`). Seeded defects
  are caught: a duplicate ID across record files
  (`tests/test_records.py::test_duplicate_id_across_files`) and a repeated id in a built
  page (`tests/test_editions.py::test_repeated_id_is_reported`); a link to a missing
  anchor (`tests/test_editions.py::test_broken_anchor_is_reported`); a glossary term
  with no sources
  (`tests/test_records.py::test_missing_definition_citation_is_structural`); and three
  claim-to-evidence jumps, an implication without a warrant
  (`tests/test_records.py::test_unsupported_rung_jump`), a resolver recording support
  (`tests/test_records.py::test_resolver_cannot_establish_support`), and a `reproduced`
  claim without a check
  (`tests/test_records.py::test_reproduced_claim_needs_a_recorded_check`). Despite its
  name, `tests/test_records.py::test_bad_url_target_id_in_citation_check` seeds an
  unknown claim ID, a reference error; the URL-target case is the broken-anchor test.
  `tests/test_records.py::test_reference_to_a_missing_index_file_fails` keeps reference
  checks from passing when an index file is absent.
  Probe A shows one unsupported jump that passes.
- **Model runs:** In pilot P7, softschema reported all eight record files valid and
  `records.py check` reported 0 errors on the real slice records, after one manifest
  error was found and fixed
  ([p7-manifest](../pilots/paper1-live/transcripts/p7-manifest.txt)). Pilot P3 found
  probe A’s case passing at `769885e`
  ([p3-probe](../pilots/paper1-live/transcripts/p3-probe.txt)).
- **Host discovery:** None.
- **Human review:** None.
- **Missing:** The contract cannot say a check was inspected rather than run, so an
  overstated `formally-checked` or `reproduced` claim passes every deterministic check
  (ue-6gbf). No reviewer check of a seeded unsupported jump is recorded (ue-nikl).

### Gate 3: Glossary Definitions

> The checker rejects missing or extra bold spans and misformatted displayed alternates.
> The reviewer reads the sentence without the heading, confirms the cited sense and
> scope, checks for circularity, and records any deliberate exception.
> Full entries, print, and previews preserve the same sentence and emphasis.
> 
> [Plan L1034][l1034]

**Status:** partial

- **Deterministic checks:** `tests/test_records.py::test_glossary_emphasis` seeds a
  definition with no bold span, one missing its synonym, an extra span, an alternate
  without “or”, and `__` bold, and each is rejected.
  `tests/test_records.py::test_glossary_abbreviation_and_synonym_display` fixes the
  display form.
  `tests/test_editions.py::test_same_definition_in_glossary_markdown_and_records` and
  `tests/test_editions.py::test_generated_glossary_and_faq_keep_stable_anchors` check
  that the built glossary Markdown and HTML carry the record’s sentence and bold span.
  A recorded `exception` makes
  `skills/ultimate-explainer/assets/scripts/records.py::check_definition` return no
  problems at all, and no test covers exceptions.
- **Model runs:** Pilot P6’s newcomer review read six definitions without their headings
  and judged clarity and circularity: five passed and `fresh-sign-profile` failed
  ([newcomer-p1fs.md](../pilots/paper1-live/model-reviews/newcomer-p1fs.md), Part B).
  The reviewer notes that hiding the heading hides nothing, because each definition
  bolds its own term, and it did not check each cited sense against its source.
  Pilot P4 passed the bold check on 93 converted terms only with 6 temporary exceptions,
  and its probe showed an exception silencing an unrelated seeded defect
  ([p4-convert](../pilots/paper1-live/transcripts/p4-convert.txt),
  [p4-probe](../pilots/paper1-live/transcripts/p4-probe.txt)).
- **Host discovery:** None that bears on the criterion; the gate 8 glossary outputs were
  not checked against it.
- **Human review:** None.
- **Missing:** A reviewer protocol that hides the term and checks cited sense (ue-ug8s),
  exceptions that keep other style checks on (ue-216d), and any print check (no bead).
  Deferred: previews depend on KPress v0.4.0 (ue-g389).

### Gate 4: Repository Inputs

> A software-only fixture traces a public entry point to a caller-visible result.
> The source map distinguishes two same-named symbols, detects an out-of-date guide, and
> scopes test evidence to the case exercised.
> If execution is unavailable, the result remains source-inspected.
> 
> [Plan L1035][l1035]

**Status:** partial

- **Deterministic checks:** The software-only fixture’s records were written by hand as
  expected outputs, and tests check them against the code.
  `tests/test_fixtures.py::test_recorded_run_reproduces` reruns `runs/sort-ties.py`
  through the public `demo_sort.sort_records` and matches the recorded `[4, 2, 1, 3]`.
  `tests/test_fixtures.py::test_source_map_distinguishes_same_named_symbols` checks that
  the source map gives `demo_sort.api.sort_records` and `demo_sort.legacy.sort_records`
  distinct locators and that the crosswalk targets only the first.
  `tests/test_fixtures.py::test_observed_behavior_contradicts_the_guide` checks that the
  observed order contradicts the guide’s “ignoring case” and that the finding is located
  at `guide.md#L5-L6`.
  `tests/test_fixtures.py::test_test_evidence_is_scoped_to_its_case` checks that the
  project test’s link has coverage `missing` with a scope difference and an
  `unsupported` citation check.
  `tests/test_records.py::test_code_locator_needs_path_and_line_or_symbol` rejects a
  bare symbol as a code locator.
- **Model runs:** None on a codebase.
  Pilot P2 wrote a source map for three Lean declarations without a Lean toolchain, and
  all 13 crosswalk links with a Lean end are `source-inspected`
  ([source-map-p1fs.md](../pilots/paper1-live/records/source-map-p1fs.md),
  [crosswalk.yaml](../pilots/paper1-live/records/crosswalk.yaml)).
- **Host discovery:** None.
- **Human review:** None.
- **Missing:** No skill run has produced the fixture’s records, and no test asserts the
  `source-inspected` fallback (no bead for either).

### Gate 5: Lean Verification and Correspondence

> A Lean-only fixture locates a theorem outside the default target, records a transitive
> `sorryAx` and a custom axiom, and shows that a checked statement can be weaker than
> the proposed explanation.
> A separate native-evaluation case names the additional reliance on compiled
> evaluation. A revision changes a declaration and an assumption and triggers dependent
> rechecks.
> 
> [Plan L1036][l1036]

**Status:** partial

- **Deterministic checks:**
  `tests/test_fixtures.py::test_default_target_hides_the_sorry` (the default
  `lake build` shows no `sorry`, and building `Extra` does) and
  `tests/test_fixtures.py::test_axiom_report_matches_record` (the replayed axiom report
  equals `runs/axioms.txt`, with `Demo.pow_bound`, a `native_decide` axiom, and
  `sorryAx`) skip without elan.
  They skipped in this run and skip in CI. Their recorded Lean 4.36.0 logs are in
  `tests/fixtures/lean-only/runs/`, and no running test compares them with the records.
  `tests/test_fixtures.py::test_lean_revision_triggers_dependent_rechecks` changes an
  assumption in `Demo/Basic.lean` and a declaration in `Extra/Hidden.lean` and checks
  the stale set, and
  `tests/test_fixtures.py::test_lean_manifest_fingerprints_match_sources` checks the
  input fingerprints. The fixture’s records name the custom axiom, the `native_decide`
  reliance, and a `partially-formalizes` link whose scope difference says the checked
  conclusion is weaker and depends on `sorryAx`;
  `tests/test_records.py::test_cross_record_checks_pass` validates them structurally
  only.
- **Model runs:** The pilot had no Lean toolchain, so `p1fs-chk-lean-build` did not run,
  no claim is `formally-checked`, and axiom use is unknown
  ([README](../pilots/paper1-live/README.md#limits)). The upstream CI success was
  inspected, not rerun ([p2-ci](../pilots/paper1-live/transcripts/p2-ci.txt)).
- **Host discovery:** None.
- **Human review:** None.
- **Missing:** Nothing that runs in CI checks the default-target, axiom, or
  native-evaluation evidence (ue-sf9i).

### Gate 6: Clarification and Release Checks

> Ask one targeted question for a blocking item, continue work on an optional review
> item, and resume without repeating the pending question.
> Record the answer and rechecks before retiring the note.
> Seed private text in the question and reply.
> Check HTML, PDF, Markdown, search data, and downloadable records for leaks, and verify
> the approved note beside the affected claim.
> A run with no public gap adds no assets or requests.
> 
> [Plan L1037][l1037]

**Status:** partial

- **Deterministic checks:** Leak tests seed the register’s question, its other fields,
  and a sentinel into HTML, Markdown, PDF, search data, and data downloads:
  `tests/test_records.py::test_private_sentinel_in_output_is_caught`,
  `tests/test_records.py::test_private_id_and_register_file_are_caught` (a private ID in
  `search.json`), `tests/test_records.py::test_rendered_leaks_are_caught`,
  `tests/test_records.py::test_private_text_in_any_text_file_is_caught` (eight file
  types under `data/`), `tests/test_records.py::test_private_text_in_a_pdf_is_caught`,
  and, through `check.py --promote`,
  `tests/test_editions.py::test_register_leak_blocks_promotion`.
  `tests/test_editions.py::test_private_register_cannot_be_published` refuses the
  register as a download.
  `tests/test_records.py::test_approved_reader_note_may_be_published` and
  `tests/test_records.py::test_unapproved_reader_note_is_private` cover note approval,
  and `tests/test_records.py::test_resolved_clarification_needs_resolution` requires an
  answer before an item is resolved.
  The scan treats a resolution as private, but no test seeds text in a reply.
- **Model runs:** Pilot P7 planted a synthetic sentinel in the private register.
  The promoted edition had no hit by grep, pdftotext, an independent 23-needle script,
  or `records.py scan-private`
  ([p7-leak-clean](../pilots/paper1-live/transcripts/p7-leak-clean.txt)). Rebuilds that
  planted the sentinel or a register question into the explainer were each refused with
  three errors (`.html`, `.md`, `.pdf`), and the prior edition was kept
  ([p7-leak-planted](../pilots/paper1-live/transcripts/p7-leak-planted.txt)). This ran
  on the scan at `ad9b3fc`, before the security rounds rebuilt it.
  The register gained items in P6, but no ask, continue, and resume sequence was
  recorded.
- **Host discovery:** None.
- **Human review:** None.
- **Missing:** The ask, continue, and resume flow, note placement, the no-public-gap
  clause, and a seeded reply have no evidence (no bead).
  Known ways past the scan remain open (ue-3mfo, ue-uu00, ue-fabs, ue-p2s9, ue-dev0,
  ue-i19t, ue-g5jy, ue-1t06).

### Gate 7: Adversarial Review

> Seed three independent failures in one draft: an undefined term needed to follow the
> example, an incorrect computed result, and an unrelated section nested under
> speculation. Each pass records its finding at first use or evidence.
> Fix all three, run a comparable new case, and verify that a nearby correct claim
> holds. Include one optional background reference, with a locator and an explanation of
> its relevance at the point of use.
> A review-only run preserves the draft.
> 
> [Plan L1038][l1038]

**Status:** partial

- **Deterministic checks:** Only the record rule that a fixed finding needs a passing
  retest (`tests/test_records.py::test_fixed_finding_needs_passing_retest`). No seeded
  draft exists.
- **Model runs:** Pilot P6 ran the recipe’s newcomer and correctness passes on one real,
  unseeded section
  ([newcomer-p1fs.md](../pilots/paper1-live/model-reviews/newcomer-p1fs.md),
  [correctness-p1fs.md](../pilots/paper1-live/model-reviews/correctness-p1fs.md)). The
  passes produced 26 of the 27 findings, each with a locator, most of them explainer
  line ranges ([findings.yaml](../pilots/paper1-live/records/findings.yaml),
  [p6-tallies](../pilots/paper1-live/transcripts/p6-tallies.txt)). Both passes were
  review-only: the newcomer review records the section’s file at sha256 `07fe8df7…`, and
  the file still had that hash when P7 made its one deliberate edit
  ([p7-anchor](../pilots/paper1-live/transcripts/p7-anchor.txt)). No finding was fixed
  or retested: 26 are `sent-to-author` and 1 is an `accepted-limit`.
- **Host discovery:** None.
- **Human review:** None.
- **Missing:** The seeded three-failure draft, the fixes and retests, the comparable new
  case, the nearby-claim check, and the optional background reference (ue-nikl).

### Gate 8: Portable Skill Package

> Install the exact tag or commit into clean Codex and Claude Code project locations
> without the source checkout.
> From each, discover the skill, follow all relative recipe links, and exercise a
> selected recipe without installing KPress.
> Missing edition tools leave the editorial recipe usable.
> 
> [Plan L1039][l1039]

**Status:** partial

- **Deterministic checks:**
  `tests/test_bundle.py::test_fresh_copy_outside_checkout_passes` and
  `tests/test_bundle.py::test_cli_reports_success_for_installed_copy` check a copy under
  `.claude/skills/` outside the checkout.
  `tests/test_bundle.py::test_repository_references_are_reachable_from_skill` checks
  that every reference is reachable from `SKILL.md` by relative links, and
  `tests/test_bundle.py::test_cli_fails_for_partial_bundle` rejects a copy missing one.
  `tests/test_records.py::test_cli_runs_with_uv_inline_dependencies` runs the packaged
  `records.py` from an installed copy with only uv.
  These copy the bundle; none invokes a host.
- **Model runs:** None.
- **Host discovery:** At `e57871b`, both hosts listed the skill
  ([Claude Code](../pilots/host-checks/claude-code/discover.txt),
  [Codex](../pilots/host-checks/codex/discover.txt)), and a glossary-only request
  without KPress used it.
  Claude Code read `build-a-glossary.md`, `evidence-and-run-records.md`, and the record
  templates; Codex read `SKILL.md` and `build-a-glossary.md`. Both wrote `glossary.md`,
  and neither kept records: Claude Code wrote its records to a scratchpad that is gone
  and was not permitted to run the checker, and Codex wrote none and never opened
  `assets/` ([Claude Code log](../pilots/host-checks/claude-code/glossary.txt),
  [Codex log](../pilots/host-checks/codex/glossary.txt)). `e57871b` is unreachable, its
  digest differs from `d75f28c`’s, and no log records the model, although the host
  checks’ README says the logs do.
- **Human review:** None.
- **Missing:** A rerun of both hosts at the final pre-tag commit, with raw transcripts
  (ue-p8pu, ue-ckca), and `assets/` linked from the recipes so that records follow
  (ue-jbaj, which needs a pinned-plan update).

### Gate 9: FAQ Selection, Evidence, and Status

> A full request includes FAQ, an opt-out omits its route and downloads, and an FAQ-only
> request uses an existing draft.
> Seed a basic meaning question and a technical confusion.
> Verify a supported answer, a visible incomplete answer, an active check in progress,
> and a clarification gap in HTML and Markdown, and in PDF if selected.
> Private clarification text and IDs never reach any public output.
> Recheck an item after a source change and keep its anchor while correcting the answer
> or status.
> 
> [Plan L1040][l1040]

**Status:** partial

- **Deterministic checks:** The demo edition builds a FAQ view
  (`tests/test_editions.py::test_build_produces_every_view_and_format`), and its HTML
  shows the template’s one entry as “Incomplete” under a stable anchor
  (`tests/test_editions.py::test_generated_glossary_and_faq_keep_stable_anchors`).
  `tests/test_editions.py::test_faq_opt_out_build_has_no_faq` checks that an opt-out
  build has no `faq.html`, no `faq.md`, and no glossary link to them, and
  `tests/test_editions.py::test_links_to_a_disabled_faq_are_refused` refuses a link to a
  disabled FAQ.
  `tests/test_records.py::test_schema_requires_outstanding_point_for_open_faq` and
  `tests/test_records.py::test_faq_id_must_not_reuse_private_id` cover the record rules,
  and gate 6’s tests cover private text.
- **Model runs:** Pilot P6 wrote four FAQ entries: two `answered`, one `incomplete`, and
  one `needs-clarification` ([faq.yaml](../pilots/paper1-live/records/faq.yaml)). P7’s
  generated FAQ labels the incomplete and needs-clarification answers, and each
  question’s HTML anchor is its record ID
  ([p7-inspect](../pilots/paper1-live/transcripts/p7-inspect.txt)). Only the agent that
  wrote the answers checked them.
- **Host discovery:** None.
- **Human review:** None.
- **Missing:** The in-progress state, an FAQ-only request, a seeded meaning question and
  technical confusion, and a source-change recheck that keeps the anchor (ue-pehf,
  ue-yilj).

### Gate 10: Reader and Author Tasks

> A newcomer can explain the worked example and distinguish the result from its
> assumptions. An expert can jump straight to the exact result, verify an essential step,
> and find its evidence and scope.
> The author can act on a located substantive finding.
> 
> [Plan L1041][l1041]

**Status:** partial

- **Deterministic checks:** None; the criterion concerns readers.
- **Model runs:** Pilot P6’s newcomer review explained two of the worked example’s three
  parts, only after reading back to earlier sections, and could separate the result from
  its assumptions only partly
  ([newcomer-p1fs.md](../pilots/paper1-live/model-reviews/newcomer-p1fs.md), Paired-Read
  Questions). The correctness review checked every equation and number in the section
  against the TeX, the Lean statements, and its own enumeration, and audited each claim
  record’s evidence status, finding no incorrect statement
  ([correctness-p1fs.md](../pilots/paper1-live/model-reviews/correctness-p1fs.md)).
  Neither started from the opening, and no author has received the 26 findings marked
  `sent-to-author`.
- **Host discovery:** None.
- **Human review:** None.
  Every reader observation is a model observation.
- **Missing:** Seeded reader tasks with a test case chosen by someone other than the
  reader (ue-nikl, ue-ug8s), and an author acting on a located finding (no bead; ue-4j2j
  holds only errors to report to the exploration’s owner).

### Gate 11: Final Citation and Cross-Reference Audit

> Given a corrected draft, detect a material uncited claim, a resolving citation that
> supports only a weaker statement, a stale internal target, and a link that wrongly
> treats a Lean import as a proof dependency.
> Include a software or data counterpart that exercises only part of the claimed
> behavior. Retain an accurately labeled partial match and mark unavailable external
> evidence. Recheck the selected HTML, Markdown, and PDF targets after editorial changes.
> 
> [Plan L1042][l1042]

**Status:** partial

- **Deterministic checks:** A stale internal target in a built view is caught
  (`tests/test_editions.py::test_broken_anchor_is_reported`).
  `tests/test_records.py::test_import_is_not_a_proof_dependency` and
  `tests/test_records.py::test_proof_dependency_needs_declarations` check a link’s
  relation against its end kinds only, and probe B shows a declaration-level proof
  dependency justified by an import alone passes.
  The software fixture records a test that exercises part of the claimed behavior
  (`tests/test_fixtures.py::test_test_evidence_is_scoped_to_its_case`), and
  `tests/test_records.py::test_full_coverage_with_scope_difference` rejects a scope
  difference labeled full coverage.
  No test covers an uncited claim or a citation that supports only a weaker statement.
- **Model runs:** In pilot P5 the agent found by `grep -w` that no proof in
  `NativeSignPrivacy.lean` names `ciphertextDistribution_eq`, although the module
  imports its file, and recorded an `imports` link instead of a proof dependency
  ([p5-imports](../pilots/paper1-live/transcripts/p5-imports.txt)). Pilot P3 kept 5
  `partial` verdicts among 25 evidence checks
  ([final-tallies](../pilots/paper1-live/transcripts/final-tallies.txt)). These were the
  writer’s own checks during drafting, not an audit of a corrected draft.
- **Host discovery:** None.
- **Human review:** None.
- **Missing:** A seeded corrected draft to audit (ue-nikl), a rule that a proof
  dependency cites its use site (ue-qz42), and a recheck of built targets after edits
  (ue-yilj).

### Gate 12: Parallel Citation Validation

> Batch a small set of records by pinned source revision.
> A validator can issue a located result per claim or navigation target without reading
> the whole draft. A link linter accepts a resolving URL, and a semantic reviewer still
> rejects the claim that its passage does not support.
> When one locator or revision changes, recheck only the affected records and preserve
> the rest.
> 
> [Plan L1043][l1043]

**Status:** partial

- **Deterministic checks:** A citation check holds one located verdict per claim or
  navigation target, with an optional `batch` label and `source_revision`.
  `tests/test_records.py::test_resolver_cannot_establish_support` stops a resolver check
  from recording support, and the software fixture’s evidence check records
  `unsupported` (`tests/test_fixtures.py::test_test_evidence_is_scoped_to_its_case`).
  Invalidation selects artifacts and checks from the manifest graph
  (`tests/test_records.py::test_invalidate_compares_previous_manifest`), not individual
  citation records. No link linter resolves external URLs;
  `skills/ultimate-explainer/assets/editions/check.py::check_static` skips them.
- **Model runs:** Pilot P3 recorded 25 evidence checks and 6 navigation checks, each
  with its own target locator, and the 25 evidence checks name a source revision
  ([citation-checks.yaml](../pilots/paper1-live/records/citation-checks.yaml),
  [p3-coverage](../pilots/paper1-live/transcripts/p3-coverage.txt),
  [p3-nav](../pilots/paper1-live/transcripts/p3-nav.txt)). A pilot tool outside this
  repository confirmed one check per evidence item.
  The claims’ author wrote every check, unbatched.
- **Host discovery:** None.
- **Human review:** None.
- **Missing:** Coverage is unenforced, because evidence items have no IDs (ue-v9pr).
  Batching, independent validators, and per-record rechecks never ran (no bead for
  batching; rechecks with ue-yilj).

### Gate 13: Transfer from the Squares Cases

> On first landing, a reader can state the scoped result and reach clearly named broader
> context in the main paper.
> Moving substantial background to a supplement requires the operator’s approval unless
> the brief already authorizes it.
> In a multipart fixture, a reader entering a later part can find a local recap and the
> full derivation. A caption that uses an unexplained symbol and a repeated figure value
> that drifts from its evidence are detected.
> A retained-output join cannot be reported as a fresh rerun.
> A finite check with the expected count but a missing case and a duplicate fails the
> coverage check.
> 
> [Plan L1044][l1044]

**Status:** absent

- **Deterministic checks:** None.
  No caption, recap, multipart, figure-value, or finite-coverage check exists in
  `tests/` or the bundle’s assets.
  `skills/ultimate-explainer/assets/scripts/records.py::check_manifest` requires a note
  on a reused check, which does not stop a retained output being reported as a fresh
  rerun, and no test covers that rule.
- **Model runs:** None that demonstrates a clause.
  The pilot’s correctness review found that the upstream replay asserts only totals and
  never evaluates the printed predictor
  ([correctness-p1fs.md](../pilots/paper1-live/model-reviews/correctness-p1fs.md)), and
  the pilot’s predictor check evaluates all 27 cases
  ([p3-predictor](../pilots/paper1-live/transcripts/p3-predictor.txt)). Neither seeds a
  missing case and a duplicate, and no coverage check exists to fail.
- **Host discovery:** None.
- **Human review:** None.
- **Missing:** Every clause; four of them are deterministic checks that can be seeded
  cheaply (ue-lny0).

### Gate 14: First Visit and Return Navigation

> From the opening, a first-time reader finds the teaching path and an expert finds the
> exact statement directly.
> From contents or a saved deep link, a returning reader recovers the intended
> definition, result, example, or check in context.
> Verify stable targets, descriptive labels, and the outline in the selected editions.
> 
> [Plan L1045][l1045]

**Status:** partial

- **Deterministic checks:** Generated glossary and FAQ headings carry their record IDs
  and reach the contents
  (`tests/test_editions.py::test_generated_glossary_and_faq_keep_stable_anchors`,
  `tests/test_editions.py::test_generated_views_have_unique_ids`), and a missing anchor
  or repeated id is reported (`tests/test_editions.py::test_broken_anchor_is_reported`,
  `tests/test_editions.py::test_repeated_id_is_reported`).
  `skills/ultimate-explainer/assets/editions/check.py::check_browser` opens each view’s
  last heading as a deep link without scripts at 360 and 1280 px
  (`tests/test_editions.py::test_browser_checks_at_project_base_path`,
  `tests/test_editions.py::test_deep_link_to_the_last_heading_of_a_long_view_lands`,
  `tests/test_editions.py::test_browser_catches_an_anchor_that_fails_without_scripts`,
  `tests/test_editions.py::test_browser_catches_a_covered_deep_link_target`).
  `skills/ultimate-explainer/assets/editions/check.py::check_pdf` requires a PDF
  outline; the demo PDF passes, and no test seeds a missing outline.
- **Model runs:** Pilot P3 resolved all six slice navigation targets in the authored
  Markdown and the built edition
  ([p3-nav](../pilots/paper1-live/transcripts/p3-nav.txt)), and P7 found no repeated id
  ([p7-dup-ids](../pilots/paper1-live/transcripts/p7-dup-ids.txt)). At `ad9b3fc` the
  browser check failed 13 no-script deep links on timing
  ([p7-check-promote3](../pilots/paper1-live/transcripts/p7-check-promote3.txt),
  [p7-deeplink-probe](../pilots/paper1-live/transcripts/p7-deeplink-probe.txt)). The fix
  is in `d75f28c`, but no committed transcript reruns the pilot edition with it.
  The new edition lacks 14 anchors and 11 files of the live one
  ([p7-url-anchor-diff](../pilots/paper1-live/transcripts/p7-url-anchor-diff.txt)).
- **Host discovery:** None.
- **Human review:** None.
- **Missing:** A first-visit read and a descriptive-label check (no bead), and URL and
  anchor preservation against a prior edition (ue-xv9c).

### Gate 15: Paired Newcomer and Expert Reads

> Seed a correct worked example and an overbroad general claim that omits a necessary
> condition. The newcomer can reach the prerequisite and explain the corrected example.
> The expert retains the example and flags the condition with a source locator or
> counterexample. Both trace the same claim to the same scoped statement and evidence.
> Reporting preserves whether a model or an independent specialist did the review.
> 
> [Plan L1046][l1046]

**Status:** partial

- **Deterministic checks:** None beyond the findings contract, which records each
  finding’s pass and method.
  No test seeds a paired read.
- **Model runs:** Pilot P6’s newcomer and correctness reviews read the same section at
  thinking `31334f0` without seeing each other, and findings from both name the same
  claims, among them `p1fs-claim-otp-reading`, `p1fs-claim-sign-law-equal`, and
  `p1fs-claim-scalar-7-9`
  ([findings.yaml](../pilots/paper1-live/records/findings.yaml)). Unseeded, the
  correctness review flagged a missing condition, the absent “ciphertext-only”
  qualifier, with TeX and Lean locators (C1 in
  [correctness-p1fs.md](../pilots/paper1-live/model-reviews/correctness-p1fs.md)). The
  findings record the method `fresh-context-model`, and both reviews say they are model
  reviews.
- **Host discovery:** None.
- **Human review:** None; no independent specialist has reviewed.
- **Missing:** The seeded example and overbroad claim, and a newcomer explaining the
  corrected example (ue-nikl).

### Gate 16: Recipe Selection

> A paper-only run needs no repository or clarification records.
> Given adequate inputs, a glossary-only request produces the cited glossary and its
> records. A render-only request reuses the supplied prose.
> A full local run completes without creating an external release.
> 
> [Plan L1047][l1047]

**Status:** partial

- **Deterministic checks:** The Paper 1 slice fixture has no repository or clarification
  records and passes the cross-record checks
  (`tests/test_records.py::test_cross_record_checks_pass`), and the edition builder
  renders supplied Markdown
  (`tests/test_editions.py::test_build_produces_every_view_and_format`). Neither is a
  request routed through the skill.
- **Model runs:** The pilot ran locally and pushed nothing
  ([p7-final-status](../pilots/paper1-live/transcripts/p7-final-status.txt)), but it
  covered one section, not a full run.
- **Host discovery:** Glossary-only is the only request type run (gate 8). It produced a
  cited glossary on both hosts and kept no records.
- **Human review:** None.
- **Missing:** Paper-only, render-only, and full local requests never ran, and the
  glossary-only run kept no records (ue-5qzh, ue-lnox).

### Gate 17: Revision

> New guidance at the same source revision updates only affected outputs and checks.
> In a new source revision, a moved citation, changed assumption, renamed term, and
> removed claim trigger the appropriate dependent rechecks.
> Publishable views have no stale support, and a failed rebuild leaves the prior bundle
> usable.
> 
> [Plan L1048][l1048]

**Status:** partial

- **Deterministic checks:** On the template manifest’s graph,
  `tests/test_records.py::test_guidance_change_invalidates_only_its_consumers`,
  `tests/test_records.py::test_source_change_invalidates_transitively`, and
  `tests/test_records.py::test_invalidate_compares_previous_manifest` select the
  affected artifacts and checks, and
  `tests/test_fixtures.py::test_lean_revision_triggers_dependent_rechecks` covers a
  changed assumption and declaration.
  A failed rebuild keeps the prior edition:
  `tests/test_records.py::test_failed_rebuild_keeps_last_edition`,
  `tests/test_records.py::test_failed_swap_restores_the_last_complete_edition`,
  `tests/test_records.py::test_interrupted_swap_is_recovered`, and
  `tests/test_editions.py::test_promote_runs_checks_instead_of_trusting_the_manifest`.
  `skills/ultimate-explainer/assets/editions/build.py::build` never writes the run
  manifest that invalidation reads.
- **Model runs:** `records.py invalidate` on the pilot’s hand-written manifest listed 16
  stale artifacts and 15 stale checks for a changed TeX source, and 4 and 6 for a
  changed explainer
  ([p7-invalidate](../pilots/paper1-live/transcripts/p7-invalidate.txt)). Every refused
  pilot build kept the last complete edition
  ([p7-check-promote](../pilots/paper1-live/transcripts/p7-check-promote.txt),
  [p7-leak-planted](../pilots/paper1-live/transcripts/p7-leak-planted.txt)). No new
  source revision was run.
- **Host discovery:** None.
- **Human review:** None.
- **Missing:** A v1-to-v2 run with a moved citation, renamed term, and removed claim, a
  check that publishable views carry no stale support, and a manifest written by the
  build (ue-yilj).

### Gate 18: Structure and Reasoning

> A reviewer reading the outline alone distinguishes factual context, construction,
> checks, and speculative implications.
> A seeded flat outline and an observation-to-implication leap each produce a located
> finding. Central claims have ordered rungs and specific support or stated assumptions.
> 
> [Plan L1049][l1049]

**Status:** partial

- **Deterministic checks:** `tests/test_records.py::test_unsupported_rung_jump` rejects
  an implication without a warrant;
  `skills/ultimate-explainer/assets/scripts/records.py::check_records` applies the rule
  to every judgment, interpretation, and implication claim.
- **Model runs:** Pilot P3’s 11 claims carry rungs (9 observation, 1 interpretation, 1
  implication) and evidence, and pass `records.py check`
  ([claims.yaml](../pilots/paper1-live/records/claims.yaml),
  [p7-manifest](../pilots/paper1-live/transcripts/p7-manifest.txt)). The structure
  review recipe did not run, and no outline-only read was recorded.
- **Host discovery:** None.
- **Human review:** None.
- **Missing:** The outline-only review, and the seeded flat outline and leap (ue-nikl).

### Gate 19: Visual Judgment and Intake

> Select and order candidate figures by the inference they help readers make.
> Follow delegated, guided, or sign-off preferences.
> Pose the same reader question to the web, print, and offline or no-script figure and
> recover the same answer.
> Verify small-phone layout and web themes, non-color cues, caption page breaks, and PDF
> source links.
> 
> [Plan L1050][l1050]

**Status:** partial

- **Deterministic checks:**
  `skills/ultimate-explainer/assets/editions/check.py::check_browser` loads every view
  at 360 and 1280 px, in light and dark themes, with and without scripts, and reports
  horizontal overflow, hidden tabs, unreadable text, and console errors
  (`tests/test_editions.py::test_browser_checks_at_project_base_path`,
  `tests/test_editions.py::test_browser_catches_request_outside_base_path`).
  `skills/ultimate-explainer/assets/editions/check.py::check_pdf` requires a clickable
  annotation for each external Markdown link
  (`tests/test_editions.py::test_pdf_has_clickable_external_links_and_no_private_origin`,
  `tests/test_editions.py::test_pdf_missing_annotation_is_reported`).
- **Model runs:** The pilot’s newcomer review posed one figure question, reading Figure
  1 from its SVG source because the image did not render for it
  ([newcomer-p1fs.md](../pilots/paper1-live/model-reviews/newcomer-p1fs.md), N12). P7
  found that the new explainer pages have no `<figcaption>`
  ([p7-inspect](../pilots/paper1-live/transcripts/p7-inspect.txt)). The skill selected
  no figures, and no intake preference was recorded.
- **Host discovery:** None.
- **Human review:** None.
- **Missing:** Figure selection and order, intake preferences, the same question across
  web, print, and no-script figures, non-color cues, and caption page breaks (ue-zbru,
  ue-e6u6, ue-xr9t).

### Gate 20: Publishing

> Web and PDF share the same edition and source.
> Tabs, deep links, downloads, preview dismissal, and return links work.
> Check phone and wide desktop, both themes, long terms, no-script fallback, and full
> PDF pages for overflow, legibility, and clickable links.
> 
> [Plan L1051][l1051]

**Status:** partial

- **Deterministic checks:**
  `skills/ultimate-explainer/assets/editions/check.py::check_static` checks tabs against
  the enabled views, the Markdown format link, anchors, and the `build.json` digests
  (`tests/test_editions.py::test_static_checks_pass`,
  `tests/test_editions.py::test_missing_markdown_and_tampered_file_are_reported`,
  `tests/test_editions.py::test_files_added_after_the_build_are_reported`); no test
  seeds a wrong tab or format link.
  `skills/ultimate-explainer/assets/editions/check.py::check_pdf` checks each PDF
  against its Markdown for missing sections and final text
  (`tests/test_editions.py::test_truncated_pdf_is_reported`,
  `tests/test_editions.py::test_long_document_prints_every_page`,
  `tests/test_editions.py::test_pdf_missing_its_last_pages_is_reported`). Phone and wide
  widths, both themes, no-script reading, and deep links are the gate 14 and gate 19
  browser tests. Approved data downloads are built and unapproved ones refused
  (`tests/test_editions.py::test_unapproved_data_is_refused`).
- **Model runs:** Pilot P7 built a seven-view edition with two PDFs.
  It was promoted after static checks only, a recorded deviation, because the browser
  check failed on deep-link timing at `ad9b3fc`
  ([p7-promote](../pilots/paper1-live/transcripts/p7-promote.txt)). Every page’s PDF
  link points at the Paper 1 PDF, and an approved data file carried a local path
  ([p7-inspect](../pilots/paper1-live/transcripts/p7-inspect.txt)).
- **Host discovery:** None.
- **Human review:** None.
- **Missing:** Return links, long terms, PDF overflow and legibility, and internal PDF
  links are unchecked (ue-zbru), and per-part PDF links and data paths need fixes
  (ue-xr9t, ue-3r2s). Deferred: preview dismissal depends on KPress v0.4.0 (ue-g389).

### Gate 21: Optional Feature Cost

> With a feature enabled elsewhere in the project, an unused page adds zero bytes or
> requests for it. A page that uses the feature receives its required support.
> KPress owns the minimal fixtures, and consumers check their own upgrade pins.
> 
> [Plan L1052][l1052]

**Status:** absent

- **Deterministic checks:** None for feature cost.
  `tests/test_editions.py::test_kpress_pin_matches_the_script_headers` checks that
  `build.py` and `check.py` pin the same KPress release, and the edition tests run
  against `kpress==0.3.13`. That meets only the ownership clause about upgrade pins.
- **Model runs:** None.
- **Host discovery:** None.
- **Human review:** None.
- **Missing:** A check that an unused page adds no bytes or requests for a feature
  enabled elsewhere, and that a page using it gets its support (ue-zbru).

### Gate 22: Repeatability

> Rebuild from clean pinned inputs with a manifest.
> Missing sources or failed checks are reported.
> A failed rerun leaves the last complete bundle usable.
> 
> [Plan L1053][l1053]

**Status:** partial

- **Deterministic checks:** Missing record files and missing or failed checks are
  reported (`tests/test_records.py::test_reference_to_a_missing_index_file_fails`,
  `tests/test_records.py::test_standalone_promote_needs_recorded_checks`,
  `tests/test_records.py::test_failed_rebuild_keeps_last_edition`,
  `tests/test_records.py::test_missing_public_artifact_blocks_promotion`), and a failed
  or interrupted promotion keeps the last complete edition (the gate 17 tests).
  `skills/ultimate-explainer/assets/editions/build.py::write_build_record` records file
  digests in `build.json`, and nothing writes the run manifest.
- **Model runs:** The pilot recomputed all 35 manifest input fingerprints with 0
  problems ([p4-fingerprints](../pilots/paper1-live/transcripts/p4-fingerprints.txt)),
  and each of its three refused builds kept the last complete edition
  ([p7-check-promote](../pilots/paper1-live/transcripts/p7-check-promote.txt),
  [p7-check-promote2](../pilots/paper1-live/transcripts/p7-check-promote2.txt),
  [p7-check-promote3](../pilots/paper1-live/transcripts/p7-check-promote3.txt)). No
  clean rerun from a manifest was attempted.
- **Host discovery:** None.
- **Human review:** None.
- **Missing:** A rebuild from clean pinned inputs driven by a tool-written manifest
  (ue-yilj).

## Keeping the Matrix Current

`tests/test_acceptance_matrix.py` fails when a gate is missing or out of plan order,
when a gate lacks an allowed status or one of its evidence entries, when the summary
tables disagree with the gate sections, when a cited `file::function` no longer exists,
or when a relative link is broken.
It cannot tell whether a status is still true: reassess each gate at the release
candidate commit, and after any change to the evidence a gate cites.

[strategy]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md#testing-strategy
[handoff]: https://github.com/jlevy/thinking/blob/31334f09f77b1e7ebb1e3668f180f76bb82afd28/docs/project/specs/active/handoff-2026-12-01-ultimate-explainer-skill.md?plain=1#L177-L181
[deferral]: https://github.com/jlevy/thinking/blob/31334f09f77b1e7ebb1e3668f180f76bb82afd28/docs/project/specs/active/handoff-2026-12-01-ultimate-explainer-skill.md?plain=1#L187-L188
[l904]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L904
[l1026]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1026
[l1032]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1032
[l1033]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1033
[l1034]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1034
[l1035]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1035
[l1036]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1036
[l1037]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1037
[l1038]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1038
[l1039]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1039
[l1040]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1040
[l1041]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1041
[l1042]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1042
[l1043]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1043
[l1044]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1044
[l1045]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1045
[l1046]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1046
[l1047]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1047
[l1048]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1048
[l1049]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1049
[l1050]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1050
[l1051]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1051
[l1052]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1052
[l1053]: https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md?plain=1#L1053

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
