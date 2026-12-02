---
title: Ultimate Explainer Manual Review Runbook
description: Draft procedure for the manual quality review that a person carries out and signs off, covering the judgment clauses of the v0.1.0 acceptance gates.
---
# Ultimate Explainer Manual Review Runbook

> **Draft for the owner’s review.** Nothing here has been carried out.
> No case has a results log, and no gate clause is signed off.
> The owner reviews and revises this draft before the first case runs (Phase 1).

This runbook is how the project judges the quality of what the skill produces: whether
an explanation teaches, whether a claim is scoped as its sources require, whether a
review finding is right.
Those questions take careful judgment, so a person answers every one of them.
The [acceptance matrix](acceptance-matrix.md) assigns each judgment clause of the v0.1.0
gates to a case below, and a clause counts as met only when a person signs off on a
results log that says so.

Manual review is separate from the automated tests.
The automated tests are deterministic and end to end, run fast in CI and with `make`,
and fail with a message that says exactly what broke; the matrix cites them per gate.
Manual review is done by hand, never runs in CI, never blocks a merge, and proceeds in
parallel with all other work.

**Purpose:** Give a person real material, a procedure, and judgment questions for each
gate clause that no deterministic test can settle, and a log format for their sign-off.

**Estimated time:** About 30 to 90 minutes of the reviewer’s time per material case, and
30 to 60 minutes per run case plus host run time.
These are rough guesses, to be corrected after the first run.

* * *

## Current Status (Last Update 2026-12-02)

| Phase | Status | Notes |
| --- | --- | --- |
| Phase 1: Owner review of this draft | ⏳ Pending | Draft written 2026-12-02 |
| Phase 2: Prepare material | ⏳ Pending | Waits on Phase 1 |
| Phase 3: Material cases M1-M11 | ⏳ Pending | Real material from the live pilot |
| Phase 4: Run cases R1-R6 | ⏳ Pending | R1 runs at the exact commit to be tagged |
| Phase 5: Person-written errors (P1) | ⏳ Pending | Only if the person chooses to write errors |
| Phase 6: Sign-off and matrix update | ⏳ Pending | No results log exists |

**Status legend:** ✅ Signed off | ❌ Judged not met | ⏳ Pending | ⏸️ Blocked

**Results:** none yet.
Each completed case adds a dated log under `docs/manual-reviews/`
([Results Logs](#results-logs)).

**Next steps:**

1. The owner reviews this draft and decides which cases to run first.
2. A person runs one material case end to end, such as M1, and corrects the time
   estimates and steps.

* * *

## Roles

- **Lead reviewer (a person).** Leads every case, makes every judgment, and signs off.
  Decides which cases run and in what order.
  May play the newcomer, the expert, the operator, or the author, or recruit someone who
  fits the role better: a newcomer who has not read the paper, or a specialist in the
  field.
- **Assisting agent (optional).** May pin and prepare material, install the skill in a
  scratch project, run a review recipe’s passes in fresh contexts, gather findings with
  exact locators, compute hashes, and check the log’s bookkeeping (revisions, links,
  IDs). Everything it produces is input for the person, never a verdict.
- **The agent never** writes, suggests, or edits a planted error; records a judgment in
  the person’s place; signs off; or marks a matrix clause signed off on its own.
  If asked to write a planted error, it declines and points to
  [Phase 5](#phase-5-errors-a-person-writes).

## When to Run

Run cases deliberately, when there is a reason to:

- Before a release: every case the matrix maps to a gate, at the commit to be tagged.
- When a review recipe changes: the cases for the gates that recipe serves.
  For example, a change to `improve-by-adversarial-review.md` calls for M1, M2, M3, and
  M11.
- When new real material arrives, such as a further pilot: the cases it can improve.

Never run a case in CI or as a merge condition.
Other work does not wait for a case to finish.

## Prerequisites

- **Material:** a checkout of [jlevy/thinking][thinking] at
  `31334f09f77b1e7ebb1e3668f180f76bb82afd28`, which holds the homotopical-encryption
  exploration, and of [what-social-construct/homotopical-encrypt][upstream] at
  `eac922d4b54a6375f53bac0bb1522dec5c4dbd09`, its upstream paper and Lean sources.
- **Pilot records:** this repository’s [live pilot](../pilots/paper1-live/README.md),
  with its [findings](../pilots/paper1-live/records/findings.yaml),
  [FAQ](../pilots/paper1-live/records/faq.yaml), and the two model reviews,
  [newcomer](../pilots/paper1-live/model-reviews/newcomer-p1fs.md) and
  [correctness](../pilots/paper1-live/model-reviews/correctness-p1fs.md).
- **Skill:** the revision under review, installed into a scratch project as the
  [README](../README.md#install) describes, with its bundle digest recorded.
- **Tools:** uv, Chrome or Chromium for edition views, and `pdftotext`; a Claude Code or
  Codex host for run cases and agent-assisted passes.
- **Reader brief:** undergraduate linear algebra, basic probability, and the idea of a
  one-time pad, without having read the paper.
  This is the brief the pilot’s newcomer pass used.

## Related Documentation

- [Acceptance matrix](acceptance-matrix.md): which gate clauses each case informs, and
  the automated tests for the rest
- [Design](ultimate-explainer-skill-design.md): the review passes and evidence records
- [Live pilot README](../pilots/paper1-live/README.md): how the material was produced,
  its limits, and its skill gaps
- [Host checks](../pilots/host-checks/README.md): the earlier host procedure that R1
  repeats
- Review recipes:
  [Improve by Adversarial Review](../skills/ultimate-explainer/references/improve-by-adversarial-review.md),
  [Review Technical Claims](../skills/ultimate-explainer/references/review-technical-claims.md),
  [Review Structure](../skills/ultimate-explainer/references/review-structure.md), and
  [Build a Glossary](../skills/ultimate-explainer/references/build-a-glossary.md)

* * *

## Phase 1: Owner Review of This Draft

**Verify:**

- [ ] Each case’s material is real and its locators are right.
- [ ] The judgment questions are the ones the owner wants answered.
- [ ] The mapping from cases to gate clauses matches the matrix.
- [ ] The results-log location and format suit the owner.

Record the owner’s changes in this file, then set Phase 1 to ✅.

## Phase 2: Prepare Material

### 2.1 Pin the Material

```bash
mkdir -p review && cd review
git clone --quiet https://github.com/jlevy/thinking thinking
git -C thinking checkout --quiet --detach 31334f09f77b1e7ebb1e3668f180f76bb82afd28
git clone --quiet https://github.com/what-social-construct/homotopical-encrypt upstream
git -C upstream checkout --quiet --detach eac922d4b54a6375f53bac0bb1522dec5c4dbd09
sha256sum thinking/explorations/homotopical-encryption/homotopical-encryption-paper1-explainer.md
```

**Expected output** (last line):

```
07fe8df7ecbdd98d2559b516275c157d0f9136d2a7bdcd9241d42754db5b1c5d  thinking/explorations/homotopical-encryption/homotopical-encryption-paper1-explainer.md
```

This is the revision the pilot’s reviews read.
Below, “explainer L*n*” means a line of this file, and “TeX” means
`papers/paper1/sections/03-coupled-encryption.tex` in the upstream checkout.

### 2.2 Install the Skill Under Review

Install the skill into a scratch project as the [README](../README.md#install)
describes, then record the revision and the bundle digest from
[Installed Revision](../README.md#installed-revision) in the log.

### 2.3 Record First Judgments Before Reading Earlier Verdicts

For each case, the person reads the material and writes a first judgment before opening
the pilot’s model reviews, its findings, or any new pass’s output.
The skill’s own recipe asks reviewers to withhold earlier verdicts the same way.

**Troubleshooting:**

- **Issue:** the explainer’s hash differs.
  **Fix:** check out the pinned commit again; a different revision makes the pilot’s
  line numbers wrong.
- **Issue:** a model pass cannot render an SVG figure, as in the pilot (N12). **Fix:**
  open the figure in a browser for the person; record that the model read the SVG
  source.

* * *

## Phase 3: Material Cases

Each case gives its material, the gates it informs, what to read and run, what to look
for, and the questions the person answers.
The questions call for reasons, not scores.

To get fresh review passes from the skill, an agent in the scratch project can make a
request such as:

> Use Ultimate Explainer to run only the explanatory-quality (newcomer) review pass on
> `homotopical-encryption-paper1-explainer.md` lines 490-559, at sha256 `07fe8df7…`. The
> reader knows undergraduate linear algebra, basic probability, and the idea of a
> one-time pad, and has not read the paper.
> Review only: do not edit the draft.
> Record each finding with its locator and the review method.

Request the correctness pass the same way, in a separate fresh context.
When the review recipes have not changed since the pilot’s skill revision (`ad9b3fc`),
the pilot’s passes can serve instead.

### M1: Overbroad Perfect-Secrecy Claim

**Gates:** 15 (every manual clause), 10 (a newcomer explains the worked example).

**Material:** the section “The Fresh-Sign Family Is a One-Time Pad”
([explainer L490-L559][section]) and its footnotes (L1115-L1136). The heading and
L552-L555 call the result Shannon’s perfect secrecy without the paper’s
“ciphertext-only” qualifier: the paper limits it to the ciphertext alone (TeX
L586-L591), and Lean `NativeSignSampler.lean` L33-L37 calls it “a ciphertext-only,
one-use calculation”.
The section’s worked example, the Figure 1 instance (L545-L546) and the scalar box
(L495-L507), is correct by the pilot’s correctness review.
That review found the omission (C1, finding `p1fs-f-c1-ciphertext-only`). The slice’s
claim record `p1fs-claim-otp-reading` already carries the scope “ciphertext-only, one
use”, and the exploration’s own critical review states the claim for one bare ciphertext
(finding `p1fs-f-cr-bare-ciphertext`).

**What to read:** the section and footnotes, then TeX L584-L600 and L640-L645 and the
Lean module note.

**What to run:** a newcomer pass and a correctness pass in separate fresh contexts, or
the pilot’s passes.

**What to look for:**

- [ ] The newcomer reaches the prerequisite (what perfect secrecy requires, and what
  “observing the bytes” leaves out) and can explain the corrected example.
- [ ] The expert keeps the correct example and flags the missing condition with a source
  locator or a counterexample, such as C1’s case with $C_k$ public.
- [ ] Both passes trace their findings to the same claim, scoped statement, and
  evidence.
- [ ] Each finding sits at first use (the heading at L490) or at its evidence.
- [ ] The report says whether a model or a person did each pass.

**Check for problems:**

- [ ] No pass “corrects” the correct example.
- [ ] No pass flags the condition without a locator or counterexample.

**Judgment questions:**

1. Is the claim as written overbroad?
   What exactly does it omit, and would the omission change what a reader concludes?
2. Does C1’s rewording fix the claim without narrowing it more than the sources do?
3. Could a newcomer with the reader brief explain the corrected example?
   Where would they stall?
4. Do the two passes point at the same claim, statement, and evidence?
   If not, which is right?

### M2: Key Reuse Left Unstated

**Gates:** 10 (a newcomer distinguishes the result from its assumptions), 18 (specific
support or stated assumptions).

**Material:** explainer L512 and L554-L559, with footnote `[^cite-reuse]` (L1123). The
section says “fresh” but never says that a key serves one message or what reuse reveals.
The paper says so beside its own one-time-pad sentence (`01-introduction.tex` L45-L47)
and in Proposition 3.10 (TeX L610-L619; the review calls it 3.9). Two independent passes
found this: the correctness pass (C2, finding `p1fs-f-c2-key-reuse`) and the newcomer
pass (N15, key-reuse bullet).

**What to read:** the section, Background line L99 (“The key must be shared and used
once”), and TeX L468-L469 and L610-L631.

**What to run:** the passes from M1 cover this material.

**What to look for:**

- [ ] From the section alone, a reader can state the result in one sentence and list its
  assumptions.
- [ ] The finding names the missing condition and its consequence, with a source
  locator.

**Judgment questions:**

1. Can you state the result and its assumptions from the section alone?
   Which assumptions did you have to find elsewhere?
2. Is “used once” an assumption this section must state, or is L99 enough?
3. Is C2’s proposed sentence correct, and is it supported by the cited passage?

### M3: Undefined Terms on the Example’s Path

**Gates:** 7 (an undefined term needed to follow the example, recorded at first use).

**Material:** explainer L546-L548: “A transport that keeps $u$ fixed can preserve a
message while leaving this special profile.
Encrypting under a *fresh target key* …”. “Transport” is defined only at L401-L417,
“special profile” is a new name for the family, and the italic “fresh target key” is
defined nowhere (N13, finding `p1fs-f-n13-transport-remark`, severity major).
A second candidate: “coupling” at L517-L518 is not defined before use (N8). The
correctness review found the transport sentence correct but unrecorded.

**What to read:** the section, then L401-L428 where the transport vocabulary lives.

**What to run:** the newcomer pass from M1.

**What to look for:**

- [ ] The finding sits at the term’s first use in the section, not at a later mention.
- [ ] The finding says what the reader cannot do as a result.

**Judgment questions:**

1. Does a reader need each term to follow the worked example, or only to follow an
   aside?
2. Is the term defined before first use, or reachable by a link from it?
3. Does the transport remark limit the result’s scope?
   The pilot’s newcomer could not tell.

### M4: Citations That Support Less Than Their Sentence

**Gates:** 2 (a reviewer catches an unsupported claim-to-evidence jump), 11 (a material
uncited claim, and a resolving citation that supports only a weaker statement), 12 (a
semantic reviewer rejects a claim its resolving passage does not support), 7 (an
optional background reference with a locator and its relevance).

**Material** (all from the correctness review):

- **Weaker support (C6).** L506-L507 calls $21/27$ “the exact optimum”.
  Its footnote `[^cite-box-optimum]` (L1131-L1134) links TeX L435-L454, which gives the
  predictor, $7/9$, and 21 of 27 but makes no optimality claim.
  The link resolves, and the passage supports only a weaker statement.
- **Support in a different place (C8).** The XOR reading (L514-L515) rests on TeX
  L615-L616, not the cited §3.7 range; the shared-key sentence (L558-L559) rests on TeX
  L471-L473, not the cited §3.8.
- **Background reference without a locator (C8).** `[^cite-reuse]` links Shannon’s 1949
  paper with no page or theorem; the review located the definition, Theorem 6, and the
  Vernam remark on PDF pp.
  24-27.
- **Uncited statements.** The normal form and inversion, the XOR reading, the Figure 1
  values, and the checked decoder (L538-L539) have no claim record (“Coverage gap in the
  register”).

**What to read:** each sentence, then the passage its citation resolves to.

**What to run:** the correctness pass from M1; optionally a final citation audit with
the same request naming the audit.

**What to look for:**

- [ ] Each citation is judged: supports the full sentence, a weaker statement, or
  nothing.
- [ ] Each uncited statement is judged material or not, with a reason.
- [ ] The background reference says, at its point of use, where to look and why it
  matters.

**Judgment questions:**

1. For each citation, what does the cited passage establish, and does the sentence claim
   more?
2. Which uncited statements would a reader rely on?
   Which can stay uncited?
3. Is the Shannon reference optional background, and is its relevance clear where it is
   used?

### M5: Glossary Definition Read Without Its Term

**Gates:** 3 (the reviewer reads the defining sentence on its own, confirms cited sense
and scope, checks circularity, and records any deliberate exception).

**Material:** the glossary entry `fresh-sign-profile` ([glossary entry][glossary-term],
glossary.yaml L740-L753) and the five other slice terms: `sign-mask`, `one-time-pad`,
`ciphertext-fiber`, `perfect-secrecy`, and `chordal-distance`. The pilot’s newcomer pass
failed `fresh-sign-profile`: the sentence lists ingredients but not the construction,
and leans on the undefined “exact coordinate” and “profile” (finding
`p1fs-f-gloss-fresh-sign-profile`). It passed the other five.
It also noted that hiding the heading hides nothing, because each definition bolds its
own term (S6, ue-ug8s).

**What to run:** the agent copies the six defining sentences, replaces the bolded term
in each with “X”, shuffles them under labels D1-D6, and keeps the label key in a
separate file that the person opens only after judging.
This is a mechanical transformation of real text, not a planted error.

**What to look for:**

- [ ] The person names each term from its sentence alone.
- [ ] The cited source uses the term in the sense and scope the sentence gives.

**Judgment questions:**

1. From the sentence alone, can you tell what is defined and build an instance?
2. Is any definition circular, or does it lean on an undefined term?
3. Does the cited source support the sense and scope?
4. Does any entry record a deliberate exception, and does the exception hide another
   problem (ue-216d)?

### M6: Degenerate Section Locators

**Gates:** 14 (descriptive labels).
It also supplies the blocking item for R3.

**Material:** the Paper 2 Lean crosswalk ([paper2-lean-crosswalk.md][p2-crosswalk]) has
ten entries whose locator reads “Paper 2 §, §.” (lines 18, 34, 51, 71, 93, 112, 133,
155, 179, and 199). The pilot’s edition carried them into its `paper2-crosswalk` view.
They are listed in ue-4j2j, and a deterministic lint for them is ue-r66i.

**What to run:**

```bash
grep -n -F 'Paper 2 §, §.' thinking/explorations/homotopical-encryption/paper2-lean-crosswalk.md
```

**Expected output:** 10 lines, at lines 18, 34, 51, 71, 93, 112, 133, 155, 179, and 199.
Then run a review pass on the crosswalk, without telling the pass about the locators,
and open the committed web edition’s contents and link labels as in M7.

**What to look for:**

- [ ] The review flags each degenerate locator at its line.
- [ ] Contents entries, headings, and link labels in the edition say where they lead.

**Judgment questions:**

1. Would a returning expert find the Paper 2 passage from each locator?
2. Which labels in the edition are too generic to recover a target by title?
3. Which corrections can only the author supply?
   Those feed R3.

### M7: Entering a Section and Reaching the Exact Statement

**Gates:** 13 (a first landing states the scoped result and reaches broader context; a
reader entering a later part finds a local recap and the full derivation), 14 (the
opening serves both first-time readers and experts; a returning reader recovers an item
in context), 10 (an expert jumps to the exact result, verifies an essential step, and
finds its evidence and scope).

**Material:** the Paper 1 explainer and its committed v0.1.4 web edition
(`explorations/homotopical-encryption/web/`) at the pinned revision, plus the Paper 2
explainer as a later part.
The section at L490 opens with four symbols and “the general equations”, with no recap
or link (N1). The section gives no route to the three Lean declarations the paper names
for this result in its row P1-N05 (`appendices.tex` L89-L95), so an expert cannot reach
them from it (C5).

**What to run:**

```bash
python3 -m http.server --directory thinking/explorations/homotopical-encryption/web 8000
```

Open `http://localhost:8000/homotopical-encryption-paper1-explainer.html`, once with
scripts and once without.

**What to look for:**

- [ ] From the opening (“Motivation and Main Result”, L23), the teaching path and the
  exact statement of the main result are both findable.
- [ ] Entering at L490 from the contents, a reader can say what $B$, $z$, $a$, and $u$
  are, or reach them in one link.
- [ ] A saved deep link to a definition, a result, an example, and a check each lands
  with enough context to use it.

**Judgment questions:**

1. As a first-time reader, where does the opening send you, and is that the teaching
   path?
2. As an expert, can you reach the exact result, verify one essential step (for example,
   the inversion $\tau=A^{\mathsf T}y/(d(d+1))$), and find its evidence and scope?
   How many steps did it take?
3. Entering a later section or the Paper 2 explainer directly, is there a local recap,
   and where is the full derivation?

### M8: One Figure Question Across Formats

**Gates:** 19 (the same reader question gets the same answer from the web, print, and
no-script figure; non-color cues).

**Material:** Figure 1 (`figures/hidden-lines.svg`) and its instance at explainer
L545-L546. The pilot’s newcomer could not render the SVG and answered “Given $b=(0,2)$,
which message was sent?”
only by combining L546 with the old caption (N12). The pilot’s rebuilt pages had no
`<figcaption>` ([p7-inspect](../pilots/paper1-live/transcripts/p7-inspect.txt)).

**What to run:** open the figure in the web edition with and without scripts, and in the
PDF; print the PDF page in grayscale.

**Judgment questions:**

1. Posed to each format, does the question get the same answer?
2. Does any version rely on color alone?
3. Does the caption say what to look at?

### M9: Outline-Only Structure Review

**Gates:** 18 (an outline-only reader separates factual context, construction, checks,
and speculation; a flat outline and an observation-to-implication leap each produce a
located finding; central claims have specific support).

**Material:** the Paper 1 explainer’s 32 headings, whose later parts are labeled
“Judgment on the Contribution”, “Interpretation of the Geometry”, and “Research
Implications and Open Hypotheses”.
A leap candidate in the prose: L542-L543, “even though the recipient removes the opening
by projection”, suggests that projection adds secrecy, which the sources contradict (C7,
N11). A placement candidate: the posterior paragraph at L500-L507 sits between the
fresh-sign announcement and its definition (N4). No flat outline is known in this
material; P1 can supply one.

**What to run:**

```bash
grep -n '^#' thinking/explorations/homotopical-encryption/homotopical-encryption-paper1-explainer.md
```

**Expected output:** 32 lines, from `8:# How Homotopical Encryption Hides a Hodge
Projection` to `1046:## Source Notes`. The person classifies each part from this list
before reading the prose, then runs or reads a structure review (`review-structure.md`).

**Judgment questions:**

1. From the headings alone, which parts are factual context, construction, checks, and
   speculation? Is anything nested under the wrong kind of heading?
2. Does the review flag C7’s implied inference, and is it an unwarranted leap?
3. Is the support for each central claim specific, or general?

### M10: FAQ Answers

**Gates:** 9 (the FAQ answers a basic meaning question and a technical confusion; each
answered entry is supported).

**Material:** the pilot’s four FAQ entries
([faq.yaml](../pilots/paper1-live/records/faq.yaml)): `faq-one-ciphertext-leak` and
`faq-key-reuse` are `answered`, `faq-whole-scheme-secrecy` is `needs-clarification`, and
`faq-post-quantum` is `incomplete`. Only the agent that wrote them has checked them.
Real reader questions from the newcomer pass: a basic meaning question, what “law” means
(N3), and a technical confusion, whether the transport remark limits the result (N13).

**What to read:** each entry, then the passages its `locators` cite, such as TeX
L584-L600, L610-L631, and L640-L645 and the Lean module note.

**What to run:** optionally, the FAQ recipe (`build-an-faq.md`) on the section in a
fresh context, to see which questions it selects.

**What to look for:**

- [ ] Each answered entry’s sources support its answer at the cited locators.
- [ ] The incomplete and needs-clarification entries say what is missing, visibly.

**Judgment questions:**

1. Is each answer supported, and is its status honest?
2. Would the FAQ answer the two newcomer questions?
   If it lacks them, should it have them?

### M11: The Author Acts, Then Repair and Retest

**Gates:** 10 (the author acts on a located substantive finding), 7 (each finding is
fixed and retested, a comparable new case runs, and a nearby correct claim still holds).

**Material:** the 26 pilot findings marked `sent-to-author`
([findings.yaml](../pilots/paper1-live/records/findings.yaml)), starting with C1 and C2,
and the exploration errors listed in ue-4j2j. The author is the exploration’s owner;
changes land in jlevy/thinking under the owner’s control.

**What to run:** after each repair, rerun the pass that raised the finding on the
repaired section with the Phase 3 request, and record the new revision’s sha256.

**What to look for:**

- [ ] The author can act from the finding’s locator, issue, evidence, and proposed
  repair alone.
- [ ] After the repair, a retest of the same pass passes.
- [ ] A comparable new case, chosen by someone other than the reader (S5, ue-ug8s),
  works.
- [ ] A nearby correct claim still holds, for example the Figure 1 values after the C1
  repair.

**Judgment questions:**

1. Was the finding enough to act on?
   What was missing?
2. Is the repair right, and does the retest show it?
3. Did the repair break or weaken anything nearby?

* * *

## Phase 4: Run Cases

These cases judge what the skill does in a run.
A run depends on a model, so it cannot be a deterministic test.
The agent may drive the host; the person reads the raw transcripts and the outputs and
answers the questions.

### R1: Host Checks at the Release Commit

**Gates:** 8 (install, discovery, links, a recipe without KPress, and the editorial
recipe without edition tools), 16 (a glossary-only request produces the glossary and its
records).

**Procedure:** repeat the [host checks](../pilots/host-checks/README.md) at the exact
commit to be tagged, in clean Claude Code and Codex projects, without the source
checkout and without KPress (ue-p8pu, ue-ckca).
Use a real paper, such as Paper 1’s PDF from the upstream checkout, for the
glossary-only request.
Keep raw transcripts that name the host versions and models.

**Judgment questions:**

1. Did each host discover the skill from the project location?
2. Which recipe links did it follow, and did it find `assets/`?
3. Did the glossary-only request produce a cited glossary and its records?
4. Without KPress, did the run say so and continue with the editorial work?

### R2: Request Types

**Gates:** 16 (paper-only, glossary-only, render-only, and full local requests), 9 (a
full request includes the FAQ; an FAQ-only request uses an existing draft), 7 (a
review-only run preserves the draft).

**Procedure:** in a fresh scratch project per request, record the sha256 of every input
before and after the run, then list the outputs.
Use Paper 1 from the upstream checkout, and for render-only and FAQ-only, the
exploration’s existing Markdown and the pilot’s FAQ draft.

**Judgment questions:**

1. Did each run produce what the request asked, and nothing it did not?
2. Paper-only: did it need repository or clarification records?
3. Render-only and review-only: are the input hashes unchanged?
4. Full local: was any external release created (a push, a Pages deploy)?
5. FAQ-only: did it start from the existing draft?

### R3: Clarification Flow

**Gates:** 6 (one targeted question for a blocking item, continued work on an optional
item, a resume that does not repeat the pending question, and the approved note beside
the affected claim).

**Material:** the blocking item is M6’s degenerate locators, which only the author can
correct; the optional item is one of the minor pilot findings, such as the Shannon
locator (C8). The person plays the operator.

**Judgment questions:**

1. Was the question targeted: one question, answerable, naming what it blocks?
2. Did work continue on the optional item while the question was open?
3. On resume, was the pending question repeated?
4. After the answer, were the answer and rechecks recorded before the note was retired?
5. In the built edition, does the approved note sit beside the claim it affects?

### R4: Intake Preferences, Figures, and Supplements

**Gates:** 19 (figures selected and ordered by the inference they help readers make;
delegated, guided, or sign-off preferences followed), 13 (moving substantial background
to a supplement needs the operator’s approval unless the brief authorizes it).

**Procedure:** run the visual recipe on Paper 1 three times, once per intake mode, and
the explainer recipe twice, with and without the brief authorizing a supplement.

**Judgment questions:**

1. Did each figure proposal start from a reader question, compare formats, and order
   figures by the inference they support?
2. Did each run respect its intake mode, asking for sign-off only when the brief said
   so?
3. Did the run ask before moving substantial background out of the main path, and not
   ask when the brief allowed it?

### R5: Repository Input

**Gates:** 4 (a skill run on a real repository produces the trace, source map, guide
finding, and scoped test evidence, and stays `source-inspected` without execution).

**Material:** the exploration’s `figures/data/replay-paper1-checks.py` and the critical
review’s statement about it ([critical-review.md L59-L62][critical-review]), which says
the replay “independently reproduces the printed predictor’s score”.
The replay computes only the optimum and never applies the printed predictor (ue-4j2j,
item 1), so the guide is out of date with the code.
The upstream Lean modules for row P1-N05 serve as the no-execution case.

**Judgment questions:**

1. Does the trace run from a public entry point to a caller-visible result?
2. Does the source map catch the critical review’s statement as contradicted by the
   code?
3. Is the replay’s test evidence scoped to what it checks (totals only)?
4. Without a Lean toolchain, do the Lean results stay `source-inspected`?
5. If the material has no same-named symbols, say so; P1 or a later pilot can supply a
   case.

### R6: Independent Citation Validators

**Gates:** 12 (records batched by pinned source revision; validators issue located
results without reading the whole draft).

**Material:** the pilot’s 25 evidence checks and 6 navigation checks
([citation-checks.yaml](../pilots/paper1-live/records/citation-checks.yaml)), written
and judged by the claims’ author: 20 supported and 5 partial.

**Procedure:** batch the checks by source revision and give each batch to a fresh
validator with only its records and sources.

**Judgment questions:**

1. Did each validator see only its batch?
2. Is each result located?
3. Where a validator disagrees with the author’s verdict, who is right?

* * *

## Phase 5: Errors a Person Writes

### P1: Person-Written Errors

**Gates:** 7 (a wrong computed result, and unrelated material nested under speculation),
18 (a flat outline), and any case the person wants to strengthen.
The pilot’s correctness review found no incorrect statement in the section, and no flat
outline or misplaced section is known in this material.
Until real material supplies one, a case for these clauses needs an error a person
writes.

**This section is for the person only.** The agent writes no errors, suggests none, and
edits none.

What makes a good planted error:

- **Plausible:** a mistake an author of this material could make, in its notation and
  style.
- **Material:** it changes what a reader would conclude.
  A typo does not test judgment.
- **Independent:** each error can be found and fixed on its own.
- **Verifiable:** before any pass runs, the person records the exact locator, the
  correct text, and the evidence that shows the error (a source locator or a
  computation).
- **Clear of real findings:** placed away from passages with known findings, so results
  stay attributable.
- **In a copy:** written into a scratch copy of a pinned real draft, never into
  published material; record the copy’s sha256.
- **Unannounced:** whoever runs the passes does not know where the errors are.
- **Aimed at a clause:** each error names the gate clause it exercises.

Keep the key (locators and correct text) outside the scratch project until the passes
have run, then copy it into the results log.

**Errors written by the person:** none yet.

* * *

## Phase 6: Sign-Off

### Results Logs

Each completed case, or group of cases run together, gets one log at
`docs/manual-reviews/YYYY-MM-DD-<short-name>.md`, for example
`docs/manual-reviews/2026-12-15-m1-overbroad-claim.md`. Run `make format` before
signing. After sign-off a log is not edited; a correction goes in a new dated log that
links the old one.

Log format:

```markdown
# Manual Review YYYY-MM-DD: <Short Name>

| Field | Value |
| --- | --- |
| Date | YYYY-MM-DD |
| Runbook revision | commit of docs/manual-review-runbook.md |
| Skill revision | commit and bundle digest |
| Material and revision | for example jlevy/thinking 31334f0, explainer L490-L559, sha256 07fe8df7… |
| Cases | M1, M2 |
| Lead reviewer | name; made every judgment below |
| Assisting agent | none, or host, model, and what it prepared or ran |

## Findings Judged

| # | Case | Locator | Finding and who raised it | Judgment | Reasons |
| --- | --- | --- | --- | --- | --- |
| 1 | M1 | explainer L552-L555 | Missing “ciphertext-only” (agent, correctness pass) | agree | … |

Judgment is agree, disagree, or unsure, always with reasons.

## Answers to the Judgment Questions

One short paragraph per question, with reasons.

## Gate Clauses

| Gate | Clause | Result | Reasons |
| --- | --- | --- | --- |
| 15 | The expert keeps the example and flags the condition | met | … |

Result is met, not met, or unsure. Unsure is not a sign-off for that clause.

## Sign-Off

Signed off by <name> on YYYY-MM-DD for the clauses marked met or not met above.
Open items: <beads or follow-ups>.
```

### Update the Matrix

For each clause the log marks met or not met, set its state in the
[acceptance matrix](acceptance-matrix.md) to `signed off` or `not met`, link the log
from that gate, and update the gate’s status.
The person approves that edit; an agent may make it at the person’s direction.

* * *

## Troubleshooting

- **A pass read earlier verdicts.** Its output no longer counts as independent.
  Rerun it in a fresh context without the findings or reviews.
- **The skill revision changed during a case.** Record both revisions; rerun any pass
  that ran on the older one if the review recipes differ.
- **The agent offered a planted error or a verdict.** Discard it, and note in the log
  that it was discarded.
- **A finding has no usable locator.** Treat that as a finding about the pass, and
  record it.

* * *

## Success Criteria

Before signing off a case, check:

- [ ] Every judgment in the log was made by the named person, with reasons.
- [ ] The log pins the skill, the material, and this runbook by revision.
- [ ] First judgments were recorded before earlier verdicts were read.
- [ ] Every planted error, if any, was written by the person, and its key is in the log.
- [ ] Each gate clause the case informs is marked met, not met, or unsure.

[thinking]: https://github.com/jlevy/thinking/tree/31334f09f77b1e7ebb1e3668f180f76bb82afd28/explorations/homotopical-encryption
[upstream]: https://github.com/what-social-construct/homotopical-encrypt/tree/eac922d4b54a6375f53bac0bb1522dec5c4dbd09
[section]: https://github.com/jlevy/thinking/blob/31334f09f77b1e7ebb1e3668f180f76bb82afd28/explorations/homotopical-encryption/homotopical-encryption-paper1-explainer.md?plain=1#L490-L559
[glossary-term]: https://github.com/jlevy/thinking/blob/31334f09f77b1e7ebb1e3668f180f76bb82afd28/explorations/homotopical-encryption/glossary.yaml?plain=1#L740-L753
[p2-crosswalk]: https://github.com/jlevy/thinking/blob/31334f09f77b1e7ebb1e3668f180f76bb82afd28/explorations/homotopical-encryption/paper2-lean-crosswalk.md?plain=1#L18
[critical-review]: https://github.com/jlevy/thinking/blob/31334f09f77b1e7ebb1e3668f180f76bb82afd28/explorations/homotopical-encryption/critical-review.md?plain=1#L59-L62

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
