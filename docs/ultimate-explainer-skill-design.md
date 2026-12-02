---
title: Ultimate Explainer Skill Design
description: Architecture, data flow, evidence contracts, rendering, packaging, and ownership boundaries of the ultimate-explainer agent skill.
---
# Ultimate Explainer Skill Design

## Purpose and Boundaries

`ultimate-explainer` helps an agent turn a difficult technical work into material a
reader can learn from and check.
Given a paper, a software codebase, a Lean project, or a bundle of sources, a full run
produces a first-principles explainer, an independent critical review, a cited glossary,
an FAQ, crosswalks from claims to their evidence, and local web, Markdown, and PDF
editions.

The skill serves two readers with the same edition.
A **newcomer** is intelligent but new to the subject.
They need the motivating problem, a worked example, and each indispensable prerequisite
in time, or a usable route to learn it.
An **expert** needs a direct path to the exact statements, assumptions, derivations, and
evidence. Both read the same definitions and claim boundaries at different depths.
The original author is a third reader: the review gives them located findings and
proposed fixes.

The skill makes these commitments:

- **The original stays distinct.** The skill edits its own explainer and derivative
  views. Changes to the original author’s files go to the author as findings unless the
  user puts that source in scope.
- **Claims carry their scope.** Each claim the explainer makes is attributed to the
  original or to the explainer, with the evidence status and limits that apply.
  A Lean theorem, a passing CI run, and an informal claim answer different questions,
  and the skill keeps them apart.
- **Checks establish only what they check.** A resolving URL proves reachability, not
  support. A schema check proves structure, not meaning.
  A copied directory passing a link check does not prove a host can invoke the skill.
- **Local by default.** Editions are built locally.
  Publishing anywhere requires the user’s authorization for the destination and files.

Supported inputs are common technical formats: Markdown, HTML, TeX, PDF (layout-aware
extraction, or OCR for scans), software repositories, and Lean developments.
The skill reports access limits and unsupported modalities rather than guessing.
Journal-specific production, independent domain certification, and chat-client
attachment behavior are out of scope.

## Recipe Routing and Data Flow

[`SKILL.md`](../skills/ultimate-explainer/SKILL.md) is a short routing map.
It names the recipes, the default order for a full explainer, and the rules for partial
requests. Each recipe is a separate reference with a trigger, inputs, steps, output, and
check, loaded only when the run needs it.
This keeps the entry point small enough to route a run and lets a user select a single
recipe, such as a glossary or a technical review, without loading the rest.

| Order | Recipe | Main output |
| --- | --- | --- |
| 1 | [Prepare Sources](../skills/ultimate-explainer/references/prepare-sources.md) | Accessible sources, inventory, extraction report |
| 2 | [Research Context and Evidence](../skills/ultimate-explainer/references/research-context-and-evidence.md) | Prior-work account, source register, claim records |
| 3 | [Write the Explainer](../skills/ultimate-explainer/references/write-the-explainer.md) | First-principles Markdown draft |
| 4a–4d | [Glossary](../skills/ultimate-explainer/references/build-a-glossary.md), [Crosswalk](../skills/ultimate-explainer/references/build-a-crosswalk.md), [Visuals](../skills/ultimate-explainer/references/explain-visually.md), [FAQ](../skills/ultimate-explainer/references/build-an-faq.md) | Companion views and their records |
| 5a–5d | [Technical](../skills/ultimate-explainer/references/review-technical-claims.md), [Structure](../skills/ultimate-explainer/references/review-structure.md), [Adversarial](../skills/ultimate-explainer/references/improve-by-adversarial-review.md), [Edit](../skills/ultimate-explainer/references/edit-and-evaluate.md) | Findings, repairs, and retests |
| 6 | [Build Local Editions](../skills/ultimate-explainer/references/build-local-editions.md) | KPress web bundle, Markdown, PDF, data downloads |
| Optional | [Publish to GitHub Pages](../skills/ultimate-explainer/references/publish-to-github-pages.md) | Staged preview or authorized deployment |
| Return | [Revise an Explainer](../skills/ultimate-explainer/references/revise-an-explainer.md) | Revision report and updated views |

Two supporting references apply across recipes.
[Read a Repository](../skills/ultimate-explainer/references/read-a-repository.md) is the
source-preparation profile for codebases and Lean projects.
[Track Clarifications](../skills/ultimate-explainer/references/track-clarifications.md)
handles questions whose answers could change the explanation.

```mermaid
flowchart LR
  S[Originals and revisions] --> P[1 Prepare Sources]
  P --> R[2 Research and Evidence]
  R --> W[3 Write]
  W --> C[4 Glossary, Crosswalk, Visuals, FAQ]
  W --> V[5 Structure and Adversarial Review]
  C --> V
  V -->|repairs reopen| W
  V --> E[6 Local Editions]
  E -.authorized.-> G[GitHub Pages]
  E --> M[(Run manifest)]
  M -.new source or guidance.-> X[Revise an Explainer]
  X -->|reopens affected recipes| P
```

**Intake.** The run identifies the intended reader and their background, the source
revision, and the requested outputs.
It retains originals or stable pointers with revision, date, and checksum, and records
access failures in the inventory rather than dropping them.

**Default sequence.** A full new explainer runs recipes 1–6 locally and includes the FAQ
unless the user opts out.
Companion views run in parallel once their inputs are stable.
A technical review of the original can run alongside drafting.
Adversarial review runs on the first coherent draft and before editions are built.

**Partial requests.** A selected recipe keeps its requested scope.
The skill states which existing inputs meet the recipe’s prerequisites, what it will
produce, and which limits follow from missing evidence.
A glossary straight from a paper, a review with no rewrite, an FAQ on its own, and
editions from existing Markdown are all first-class runs.
A user-supplied artifact can enter at any handoff once its version, scope, and fitness
have been checked.

**Revision.** A later run starts with Revise an Explainer.
Its change inventory decides which earlier recipes run again; see
[Revisions and Failure Behavior](#revisions-and-failure-behavior).

## Exposition and Review

**Opening and order.** For an advanced work the explainer opens with the immediate
problem and a scoped statement of the result, then steps back to the broader question,
foundations, and history in sections named for the subject, then returns to the
mechanism with the tools in place.
The order adapts when a reader needs a minimal prerequisite before the result makes
sense. Needed background stays in the main paper by default.
Moving substantial background to an appendix or companion requires the operator’s
approval unless the brief already authorizes it, because a self-contained main path is
what lets a newcomer finish without leaving.

**Two depths, one argument.** A worked example comes before the general case.
Analogies say where they stop.
Experts get named statements and direct links to exact assumptions, derivations, and
evidence. Headings are specific and anchors are stable so a returning reader can find a
definition, result, example, or check by title or deep link.

**Strict inference ladder.** Each central inference moves through observation, judgment,
interpretation, and implication (Practical Prose R1), with a warrant or named assumption
for each step. The structural review tags rungs in its working notes.
The published prose keeps the distinctions through headings, wording, and evidence
links. Speculation and proposed applications get labeled homes.

**Paired reader and correctness reviews.** Adversarial review gives a newcomer reviewer
and a correctness reviewer the same snapshot.
The newcomer reads in order with only the background in the reader brief and records
where they cannot proceed.
The correctness reviewer applies a leading expert’s standard to the exact statements and
evidence. Both trace findings to the same scoped claim.
The newcomer must be able to acquire the prerequisites and apply the argument to an
unfamiliar case; the expert must reach the exact statement and its evidence.
A presentation reviewer checks the publication profile, and a separate reviewer runs the
final citation and cross-reference audit on the repaired draft.
Each pass records its actual method, distinguishing self-review, fresh-context model
review, and human specialist review.
A central missing premise or correctness defect remains a release issue; an accurately
qualified open research question may remain.

**Visual choices follow reader tasks.** Each candidate figure starts from the question a
reader can answer with it.
The skill compares at least two formats per central idea and proposes the smallest set
that covers the tasks, which may be zero.
Static reasoning comes first.
Interactives and animations earn their cost by letting readers vary inputs or follow
essential state changes, and each keeps a static equivalent that supports the same
inference in print and without scripts.
The user chooses at intake how involved to be: delegated, guided by preferences, or
sign-off on a shortlist.

## Evidence and Records

Structured values live in YAML and reader-facing reasoning in Markdown, following the
[Softschema](https://github.com/jlevy/softschema) conventions.
[Evidence and Run Records](../skills/ultimate-explainer/references/evidence-and-run-records.md)
lists the fields each record keeps.
The bundle ships them as nine compiled contracts (`ultimate_explainer:*/v1`) with a
working-directory template in
[`assets/work/`](../skills/ultimate-explainer/assets/work/) and a guide in
[`assets/README.md`](../skills/ultimate-explainer/assets/README.md).
Compiled schemas need no executable model, so structural validation runs nothing from
the project under explanation.

| Record | Purpose |
| --- | --- |
| Source | Identity, revision or access date, locators, access and reading status, relevance |
| Claim | Exact statement and scope, assumptions, evidence with locators, evidence status |
| Citation or link check | One reviewable check per claim-to-evidence link or navigation target |
| Glossary term | Stable ID, label, emphasized defining sentence, cited locators |
| Crosswalk link and review finding | Two pinned ends, relation, direction, coverage, basis, and status; findings add severity, repair, and retest |
| Clarification | Working-register item with kind, state, snapshot, question, consequence, and blocks |
| FAQ entry | Stable question ID, public question, one of four statuses, supported answer, locators |
| Run and edition manifest | Selected recipes, inputs and versions, artifacts, dependencies, checks, edition and build identity |

**Stable IDs and locators.** Records refer to each other by ID, and every material
correspondence has a locator at a pinned revision: a page, section, theorem, table, or
data field; a commit permalink with a line range for code; a fully qualified
declaration, module, and revision for Lean.
Views are generated from records, so a glossary page or crosswalk table cannot drift
from the records behind it.

**Two independent axes.** The **evidence status** records how a claim was established:
source-reported, derived, reproduced under stated inputs, formally checked in a stated
scope, or unresolved.
The **inference rung** records the move the writer is making.
Keeping them separate prevents a strong formal result from silently licensing a broader
interpretation.

**Three kinds of checking.** Structural validation (`softschema validate --require
structural`) checks payload shape.
Separate cross-record checks, in the packaged
[`records.py`](../skills/ultimate-explainer/assets/scripts/records.py), cover ID
uniqueness across files, reference integrity, glossary emphasis grammar, status rules,
code and Lean locator shape, the import-versus-proof-dependency distinction, and
private-data leaks.
The script declares its pinned dependencies inline, so `uv run` works
from an installed copy.
Judgment, by a model or a human, decides whether a located passage supports the claim at
its stated strength.
Citation checks can be batched by source revision for efficiency, but verdicts are
recorded per check (`supported`, `partial`, `unsupported`, or `unverified`), and
consequential cases go to a strong reviewer.

**Repository evidence.** For code, the skill distinguishes intended behavior (the
specification), implemented behavior (the code), and observed behavior (a recorded run
with stated inputs).
For Lean, it separates module imports, evidenced proof dependencies, and the explainer’s
proposed correspondences, and records hypotheses, axiom reports, `sorryAx`, and
native-evaluation reliance by declaration.
Repository code runs only in an authorized, isolated environment.
When it cannot run, the result is labeled source-inspected.

**Private working records.** The clarifications register, author exchanges, private IDs,
and reviewer notes stay in working files.
Only separately approved reader notes reach a public view, and the edition checks scan
HTML, Markdown, PDF, search data, and downloads for leaks.

## Rendering, Revisions, and Failure Behavior

### Local Editions

Build Local Editions renders the selected Markdown views with a pinned
[KPress](https://github.com/jlevy/kpress) release into a tabbed web bundle (Explainer,
Review, Glossary, and any FAQ or Crosswalk view), Markdown, a linked PDF, and approved
data downloads, all from the same inputs.
Tabs are ordinary links with the current view marked, and the Markdown and PDF downloads
sit in a separate format row.
The
[Squares publication profile](../skills/ultimate-explainer/references/publication-profile.md)
is one option for technical papers; a host project can use its own design system.

The packaged
[`editions/build.py`](../skills/ultimate-explainer/assets/editions/build.py) implements
this with KPress 0.3.13’s typed `render_page` API, keeping generated markup in Jinja
templates and styling in one stylesheet of public `--kpress-*` tokens.
It generates the Glossary and FAQ views from their records with stable `<a id>` anchors.
Before printing, it rewrites links to other views to the published edition, or unwraps
them when none is configured, so a PDF never carries a private origin or local path.

[`editions/check.py`](../skills/ultimate-explainer/assets/editions/check.py) covers deep
links, root-absolute URLs that would break a project base path, PDF outline and link
annotations, build digests, and the absence of private data.
With `--browser` it serves the bundle under the configured base path and checks phone
and wide layouts, both themes, and script-free reading.
When the FAQ is disabled, its tab, Markdown output, and public records are omitted.
Each optional renderer feature must add zero bytes and zero requests to pages that do
not use it.

### Revisions and Failure Behavior

Every output and check is tracked by the source, record, guidance, and build inputs it
used, recorded as `depends_on` edges in the run manifest.
`records.py invalidate` compares input fingerprints with a prior manifest and lists the
artifacts and checks that are stale, following edges transitively.
On revision, changed dependencies and their consumers are invalidated transitively.
A new source revision puts every prior check under reconciliation, and a prior result
carries forward only when its inputs are equivalent at the necessary scope, its locators
still resolve, and the reason for reuse is recorded.
Without a trustworthy prior manifest, the affected source and all dependent outputs are
rechecked, and if the affected set cannot be bounded, the whole revised source is
reread.

Replacement is safe: the last complete edition is preserved until a full rebuild passes
its checks. `records.py promote` replaces the edition only when every recorded check
passed, every public artifact exists, and the private-data scan is clean, and it keeps
the replaced edition beside the new one.
A failed rebuild leaves the prior bundle usable.
Source revision, edition version, and build revision are separate fields, so a layout or
metadata change can rebuild without implying a new edition.

### Publication

GitHub Pages publication is a separate opt-in recipe.
It stages only the approved artifact set under the final base path, checks it, and
deploys only with the user’s authorization, recording the deployed revision and the last
known good artifact for rollback.
If deployment fails or the live check disagrees with the staged files, the previous site
stays in place and the local edition remains the deliverable.
An unlisted edition is marked `noindex` and kept out of indexes, but it is still public.

## Packaging, Acceptance, and Ownership

### One Bundle, Two Hosts

The repository ships one installable directory,
[`skills/ultimate-explainer/`](../skills/ultimate-explainer/), following the
[Agent Skills specification](https://agentskills.io/specification).
The same directory installs into `.agents/skills/ultimate-explainer/` for Codex or
`.claude/skills/ultimate-explainer/` for Claude Code.
It needs no package manager, runtime, or sibling checkout to be discovered and read.
Optional tools (KPress, Softschema, Practical Prose, browsers) are prerequisites only
for the recipes and checks that use them, and recipes report a missing capability and
continue with the remaining work.
The bundled `LICENSE` carries the MIT and CC BY 4.0 terms with the installed copy.

`SKILL.md` and the 19 recipe references are byte-identical to the reviewed copy in the
pinned
[Thinking plan](https://github.com/jlevy/thinking/blob/72f174710f53b79d5505b7a32a261c66ca357631/docs/project/specs/active/plan-2026-12-01-ultimate-explainer-skill.md#implementation-ready-skill-copy).
Recipe prose changes are made and reviewed in the plan first, then carried here by
updating the pin.
Maintainer tooling (validators, fixtures, build acceptance) stays under
`tests/` and never enters the bundle.

### Acceptance

Deterministic checks run in CI and locally with `make`. The
[fixtures](../tests/fixtures/) are a Paper 1 slice (MIT-licensed source excerpts with
their notice), a software-only package with two same-named functions and an out-of-date
guide, and a Lean-only Lake project whose recorded `#print axioms` output came from Lean
4.36.0. Lean replay tests skip when no Lean toolchain is installed.

| Check | Where |
| --- | --- |
| Frontmatter, expected file set, boundaries, links and anchors, reachability, bundled license | [tests/check_bundle.py](../tests/check_bundle.py) |
| Byte parity with the pinned reviewed copy | [tests/tools/reviewed_copy.py](../tests/tools/reviewed_copy.py) |
| Checker behavior, including rejection of a partial bundle with a missing reference | [tests/test_bundle.py](../tests/test_bundle.py) |
| Contracts and cross-record rules on every template and fixture, with one seeded defect per rule, transitive invalidation, failed-rebuild recovery, and private-data sentinels | [tests/test_records.py](../tests/test_records.py) |
| Paper 1 locators, labels, and equation fidelity; software intended, implemented, and observed behavior; Lean replay and revision | [tests/test_fixtures.py](../tests/test_fixtures.py) |
| Edition build, tabs, anchors, FAQ opt-out, refused private or unapproved data, PDF annotations, and staging at a project base path | [tests/test_editions.py](../tests/test_editions.py) |
| Python lint, types, spelling, and Markdown format | `make lint-check` |

Release evidence comes in two tracks.
**Automated tests**, the checks above, are deterministic and end to end, run fast, and
fail with a message that says exactly what broke.
**Manual review** covers what only judgment can settle, such as whether an explanation
teaches or whether a review finding is right.
A person carries it out on real material following the
[manual review runbook](manual-review-runbook.md), makes every judgment, and signs off
on a dated results log.
An agent may prepare material and run review passes, but its output is input for that
person. Manual review runs in parallel with other work and never gates a merge.
Pilot runs and host checks are recorded as observations that can feed a manual review;
on their own they settle no gate.
The [acceptance matrix](acceptance-matrix.md) assigns each clause of the plan’s 22 gates
to one track and records its state.

### Ownership

| Owner | Keeps |
| --- | --- |
| Ultimate Explainer | Stage handoffs, recipes, evidence vocabulary, explainer-specific contracts and templates, cross-view wiring, integration checks, test fixtures, pilot records, and the manual review runbook |
| [KPress](https://github.com/jlevy/kpress) | Shared renderer and reader contracts, integration interfaces, and self-contained regression fixtures |
| [Softschema](https://github.com/jlevy/softschema) | General validation, migration, and diagnostics |
| [Practical Prose](https://github.com/jlevy/practical-prose) | Editorial principles, guidelines, rubric, and assessment |
| Adopting projects | Their deployment, publication style, content, and KPress upgrade checks |

A generic gap found in a pilot is reproduced against the pinned dependency and sent to
its owner with a regression case.
A minimal local workaround stays here until the fixed release passes this repository’s
checks. The first release does not depend on unshipped shared features.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
